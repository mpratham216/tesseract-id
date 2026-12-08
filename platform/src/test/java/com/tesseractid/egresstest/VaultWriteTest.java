package com.tesseractid.egresstest;

import static org.assertj.core.api.Assertions.assertThat;

import com.tesseractid.platform.egress.EgressClients;
import com.tesseractid.platform.egress.EgressException;
import com.tesseractid.platform.egress.EgressResponse;
import java.util.ArrayList;
import java.util.Base64;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

/** M1-S1-0 tests E1 to E4: {@code vaultWrite().post} (ADR-0011 point 2). All values are fake. */
class VaultWriteTest extends EchoTestSupport {

  private static final String PATH =
      "/v1/secret/data/tesseract/connections/pingone/00000000-0000-4000-8000-000000000000";
  private static final String SECRET = "fake-client-secret-0001";

  // spacing, a trailing newline and non-ASCII: any re-serialising would change the bytes
  private static final String JSON =
      "{ \"data\" : {\"clientSecret\":\"" + SECRET + "\",\"note\":\"é€😀 \\u0041\"} }\n";

  private static EgressClients writingTo(EchoTestSupport test, String address) {
    return test.egress(resolvingTo(PUBLIC), "tesseract.vault.address=" + address);
  }

  // --- E1: exactly one POST, as given ----------------------------------------

  @ParameterizedTest
  @ValueSource(strings = {"", "/"})
  void postsTheGivenBytesOnceToTheVaultAddressPlusPath(String trailingSlash) throws Exception {
    Stubs.Server vault = httpStub();
    List<List<String>> tokens = new ArrayList<>();
    List<List<String>> types = new ArrayList<>();
    vault.handle(exchange -> {
      tokens.add(exchange.getRequestHeaders().get("X-Vault-Token"));
      types.add(exchange.getRequestHeaders().get("Content-Type"));
      Stubs.reply(exchange, 200, "{}");
    });

    writingTo(this, "http://localhost:" + vault.port() + trailingSlash)
        .vaultWrite()
        .post(PATH, SENT, utf8(JSON));

    assertThat(vault.received)
        .singleElement()
        .satisfies(request -> {
          assertThat(request.method()).isEqualTo("POST");
          assertThat(request.rawUri()).isEqualTo(PATH);
          assertThat(request.body()).isEqualTo(JSON);
          assertThat(request.authorization()).isNull();
        });
    assertThat(tokens).containsExactly(List.of(SENT));
    assertThat(types).containsExactly(List.of("application/json"));
  }

  @Test
  void aRedirectIsNotFollowedSoTheBodyGoesNowhereElse() throws Exception {
    Stubs.Server vault = httpStub();
    Stubs.Tripwire elsewhere = tripwire();
    vault.handle(exchange ->
        respond(exchange, 307, Map.of("Location", "http://localhost:" + elsewhere.port() + PATH)));

    EgressResponse response =
        writingTo(this, "http://localhost:" + vault.port())
            .vaultWrite()
            .post(PATH, SENT, utf8(JSON));

    assertThat(response.status()).isEqualTo(307);
    assertThat(vault.received).hasSize(1);
    assertThat(elsewhere.settledConnections()).isZero();
  }

  // --- E2: only the status comes back ----------------------------------------

  @ParameterizedTest
  @ValueSource(ints = {200, 204, 403, 500})
  void theResponseCarriesTheStatusAndNothingElse(int status) throws Exception {
    Stubs.Server vault = httpStub();
    byte[] reply = status == 204 ? new byte[0] : utf8("{\"data\":{\"v\":\"" + SECRET + "\"}}");
    vault.handle(exchange ->
        respond(
            exchange,
            status,
            Map.of("Retry-After", "7", REQUEST_ID, "synthetic-request-1"),
            reply));

    EgressResponse response =
        writingTo(this, "http://localhost:" + vault.port())
            .vaultWrite()
            .post(PATH, SENT, utf8(JSON));

    assertThat(response.status()).isEqualTo(status);
    assertThat(response.body()).isEmpty();
    assertThat(response.retryAfter()).isEmpty();
    assertThat(response.vendorRequestId()).isEmpty();
  }

  // --- E3: refused before anything is sent -----------------------------------

  @ParameterizedTest
  @ValueSource(
      strings = {
        "path without leading slash",
        "protocol-relative path",
        "token missing",
        "token empty",
        "token not token68",
        "token with a space",
        "token with a line break",
        "body null"
      })
  void nothingIsSentFor(String fault) throws Exception {
    Stubs.Server vault = httpStub();
    Stubs.Tripwire other = tripwire();
    EgressClients clients = writingTo(this, "http://localhost:" + vault.port());
    String path =
        switch (fault) {
          case "path without leading slash" -> PATH.substring(1);
          case "protocol-relative path" -> "//localhost:" + other.port() + PATH;
          default -> PATH;
        };
    String token =
        switch (fault) {
          case "token missing" -> null;
          case "token empty" -> "";
          case "token not token68" -> "my!root";
          case "token with a space" -> "fake token";
          case "token with a line break" -> "fake\r\ntoken";
          default -> SENT;
        };
    byte[] body = fault.equals("body null") ? null : utf8(JSON);

    assertRejected(() -> clients.vaultWrite().post(path, token, body), SECRET, SENT, "my!root");

    assertThat(vault.received).isEmpty();
    assertThat(other.settledConnections()).isZero();
  }

  // --- E4: Vault echoing the token -------------------------------------------

  @ParameterizedTest(name = "{1} echo on a {0}")
  @CsvSource({
    "200, verbatim",
    "200, JSON-escaped slash",
    "200, JSON unicode escapes",
    "200, base64",
    "200, request-id header",
    "204, request-id header",
    "403, verbatim",
    "403, JSON-escaped slash",
    "403, base64",
    "500, request-id header"
  })
  void anEchoedVaultTokenIsRefusedAlone(int status, String form) throws Exception {
    Stubs.Server vault = httpStub();
    EgressClients clients = writingTo(this, "http://localhost:" + vault.port());
    StringBuilder unicode = new StringBuilder();
    SENT.chars().forEach(c -> unicode.append(String.format("\\u%04x", c)));
    String echo =
        switch (form) {
          case "JSON-escaped slash" -> SENT.replace("/", "\\/");
          case "JSON unicode escapes" -> unicode.toString();
          case "base64" -> Base64.getEncoder().encodeToString(utf8(SENT));
          default -> SENT;
        };
    boolean inHeader = form.equals("request-id header");
    Map<String, String> headers = inHeader ? Map.of(REQUEST_ID, echo) : Map.of();
    byte[] reply = inHeader ? new byte[0] : utf8("{\"errors\":[\"" + echo + "\"]}");
    vault.handle(exchange -> respond(exchange, status, headers, reply));

    assertAlone(
        new Target("vault", vault, clients),
        EgressException.Category.CREDENTIAL_ECHO,
        () -> clients.vaultWrite().post(PATH, SENT, utf8(JSON)),
        SENT,
        echo,
        SECRET);
  }
}
