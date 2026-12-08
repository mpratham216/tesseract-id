package com.tesseractid.platform.credentials;

import com.tesseractid.platform.egress.EgressClients;
import com.tesseractid.platform.egress.EgressException;
import java.net.URI;
import java.nio.ByteBuffer;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.Map;
import java.util.regex.Pattern;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Component;
import tools.jackson.core.JacksonException;
import tools.jackson.core.StreamReadFeature;
import tools.jackson.databind.DeserializationFeature;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

/** Checks a PingOne credential and, only if PingOne issues a token, stores it in Vault. */
@Component
@EnableConfigurationProperties(VaultToken.class)
class PingOneConnect {

  // its own mapper, so no Boot property can loosen it (ADR-0008 rule 11)
  private static final JsonMapper JSON =
      JsonMapper.builder()
          .enable(StreamReadFeature.STRICT_DUPLICATE_DETECTION)
          .enable(DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
          .build();

  private static final Pattern REGION = Pattern.compile("NA|CA|EU|AU|SG|ASIA");
  private static final Pattern CLIENT_ID = Pattern.compile("[A-Za-z0-9._~-]{1,128}");
  private static final Pattern CLIENT_SECRET = Pattern.compile("[!-~]{1,256}");

  enum Outcome {
    TOKEN_ISSUED,
    CREDENTIAL_REJECTED,
    PINGONE_UNAVAILABLE,
    HOST_NOT_ALLOWED,
    UNEXPECTED_RESPONSE
  }

  record CheckFailed(Outcome outcome) {}

  record Check(Instant checkedAt, Outcome outcome) {}

  record Connection(
      String vendor,
      String environmentId,
      PingOneRegion region,
      String clientId,
      Instant secretSetAt,
      Check lastCheck) {}

  private record Input(PingOneRegion region, String clientId, Secret clientSecret) {}

  private final EgressClients egress;
  private final PingOneHosts hosts;
  private final VaultToken vault;

  PingOneConnect(EgressClients egress, PingOneHosts hosts, VaultToken vault) {
    this.egress = egress;
    this.hosts = hosts;
    this.vault = vault;
  }

  /** {@code environmentId} is a checked, lower-case UUID. */
  ResponseEntity<Object> connect(String environmentId, byte[] body) {
    Input input = parse(body);
    if (input == null) {
      return ResponseEntity.badRequest().build();
    }
    URI tokenUrl = URI.create(hosts.auth(input.region()) + "/" + environmentId + "/as/token");
    Outcome outcome = check(tokenUrl, input);
    if (outcome != Outcome.TOKEN_ISSUED) {
      return ResponseEntity.unprocessableContent().body(new CheckFailed(outcome));
    }
    Check check = new Check(Instant.now(), outcome);
    String key = "tesseract/connections/pingone/" + environmentId;
    // metadata first (ADR-0011 point 6): if the data write then fails, the old secret stays
    boolean stored =
        write(
                "/v1/secret/metadata/" + key,
                Map.of(
                    "max_versions",
                    1,
                    "custom_metadata",
                    Map.of(
                        "vendor", "PINGONE",
                        "region", input.region().name(),
                        "clientId", input.clientId(),
                        "checkedAt", check.checkedAt().toString(),
                        "checkOutcome", outcome.name())))
            && write(
                "/v1/secret/data/" + key,
                Map.of(
                    "data",
                    Map.of(
                        "clientId", input.clientId(),
                        "clientSecret", input.clientSecret().reveal(),
                        "tokenUrl", tokenUrl.toString(),
                        "apiOrigin", hosts.api(input.region()).toString(),
                        "scope", "")));
    if (!stored) {
      return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).build();
    }
    return ResponseEntity.ok(
        new Connection(
            "PINGONE", environmentId, input.region(), input.clientId(), Instant.now(), check));
  }

  /** Null for anything but exactly the contract's three strings. */
  private static Input parse(byte[] body) {
    JsonNode tree;
    try {
      // decoded here: Jackson would accept overlong UTF-8, a byte order mark and UTF-16
      tree =
          JSON.readTree(
              StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(body)).toString());
    } catch (CharacterCodingException | JacksonException invalid) {
      return null; // dropped: a Jackson message quotes the input
    }
    String region = field(tree, "region", REGION);
    String clientId = field(tree, "clientId", CLIENT_ID);
    String clientSecret = field(tree, "clientSecret", CLIENT_SECRET);
    if (tree.size() != 3 || region == null || clientId == null || clientSecret == null) {
      return null;
    }
    return new Input(PingOneRegion.valueOf(region), clientId, new Secret(clientSecret));
  }

  private static String field(JsonNode tree, String name, Pattern pattern) {
    JsonNode node = tree.path(name);
    return node.isString() && pattern.matcher(node.stringValue()).matches()
        ? node.stringValue()
        : null;
  }

  /** One try. The reply's body, a live token, is dropped unread. */
  private Outcome check(URI tokenUrl, Input input) {
    int status;
    try {
      status =
          egress
              .tokenEndpoint(tokenUrl)
              .post(
                  Map.of(
                      "grant_type", "client_credentials",
                      "client_id", input.clientId(),
                      "client_secret", input.clientSecret().reveal()))
              .status();
    } catch (EgressException failure) {
      return switch (failure.category()) {
        case BINDING_REJECTED -> Outcome.HOST_NOT_ALLOWED;
        case IO_ERROR, TIMEOUT -> Outcome.PINGONE_UNAVAILABLE;
        default -> Outcome.UNEXPECTED_RESPONSE;
      };
    }
    if (status / 100 == 2) {
      return Outcome.TOKEN_ISSUED;
    }
    if (status == 429 || status / 100 == 5) {
      return Outcome.PINGONE_UNAVAILABLE;
    }
    return status / 100 == 4 ? Outcome.CREDENTIAL_REJECTED : Outcome.UNEXPECTED_RESPONSE;
  }

  private boolean write(String path, Map<String, Object> json) {
    try {
      int status =
          egress
              .vaultWrite()
              .post(path, vault.token().reveal(), JSON.writeValueAsBytes(json))
              .status();
      return status / 100 == 2;
    } catch (EgressException failure) {
      return false;
    }
  }
}
