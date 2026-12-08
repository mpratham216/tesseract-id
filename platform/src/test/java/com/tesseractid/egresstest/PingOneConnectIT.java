package com.tesseractid.egresstest;

import static java.nio.charset.StandardCharsets.UTF_8;
import static org.assertj.core.api.Assertions.assertThat;

import com.tesseractid.platform.TesseractPlatformApplication;
import com.tesseractid.platform.egress.HostResolver;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.lang.reflect.Proxy;
import java.net.Socket;
import java.net.URI;
import java.net.URLDecoder;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpRequest.BodyPublisher;
import java.net.http.HttpRequest.BodyPublishers;
import java.net.http.HttpResponse;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.Arrays;
import java.util.Base64;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import java.util.regex.Pattern;
import java.util.stream.Collectors;
import java.util.stream.Stream;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Named;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.beans.factory.support.BeanDefinitionRegistryPostProcessor;
import org.springframework.beans.factory.support.RootBeanDefinition;
import org.springframework.boot.logging.LogLevel;
import org.springframework.boot.logging.LoggingSystem;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.context.ApplicationContext;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Import;
import org.springframework.context.annotation.Primary;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.DockerClientFactory;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;
import tools.jackson.databind.json.JsonMapper;

/**
 * M1-S1a plan section 6, tests 1-7, 9 and 15 (seam S1): real platform, egress and Vault, fake
 * PingOne. Lives here to reuse {@link Stubs}. The new package-private classes are looked up by name
 * ({@code PingOneHosts} must be an interface). All values are synthetic.
 */
@SpringBootTest(
    classes = TesseractPlatformApplication.class,
    webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@Testcontainers
@Import(PingOneConnectIT.Seams.class)
@ExtendWith(OutputCaptureExtension.class)
class PingOneConnectIT extends EgressTestSupport {

  private static final String ROOT_TOKEN = "synthetic-root-token";
  private static final String PLATFORM_TOKEN = "synthetic-platform-token";
  private static final String CLIENT_ID = "synthetic-client.S1a";
  // characters that JSON, form and URL encoding each change
  private static final String SENTINEL = "sentinel-S1a-not-a-secret-+&=%\"\\<x>";
  private static final String ACCESS_TOKEN = "fake-access-token-S1a";
  private static final URI API = URI.create("https://api.pingone.invalid");
  private static final String KV = "/tesseract/connections/pingone";
  private static final JsonMapper JSON = JsonMapper.builder().build();
  private static final HttpClient CLIENT =
      HttpClient.newBuilder().version(HttpClient.Version.HTTP_1_1).build();

  @Container @ServiceConnection
  static PostgreSQLContainer postgres = new PostgreSQLContainer("postgres:17-alpine");

  @Container
  static GenericContainer<?> vault =
      new GenericContainer<>(vaultImage())
          .withEnv("VAULT_DEV_ROOT_TOKEN_ID", ROOT_TOKEN)
          .withEnv("VAULT_DEV_LISTEN_ADDRESS", "0.0.0.0:8200")
          .withEnv("SKIP_SETCAP", "true")
          .withCommand("server", "-dev")
          .withExposedPorts(8200)
          .waitingFor(Wait.forHttp("/v1/sys/health"));

  static Stubs.Server pingOne;
  static volatile URI auth;

  /** The digest compose pins. */
  private static DockerImageName vaultImage() {
    try {
      var pinned =
          Pattern.compile("hashicorp/vault:[\\w.]+@(sha256:[0-9a-f]{64})")
              .matcher(Files.readString(Path.of("../deploy/local/docker-compose.yml")));
      assertThat(pinned.find()).isTrue();
      return DockerImageName.parse("hashicorp/vault@" + pinned.group(1));
    } catch (IOException e) {
      throw new AssertionError(e);
    }
  }

  private static Class<?> type(String name) {
    try {
      return Class.forName("com.tesseractid.platform.credentials." + name);
    } catch (ClassNotFoundException e) {
      throw new AssertionError("missing class " + e.getMessage(), e);
    }
  }

  @TestConfiguration
  static class Seams {
    @Bean
    @Primary
    HostResolver publicAnswer() {
      return resolvingTo(PUBLIC);
    }

    @SuppressWarnings("unchecked")
    @Bean
    static BeanDefinitionRegistryPostProcessor pingOneHostsRegistrar() {
      return registry -> {
        Class<Object> hosts = (Class<Object>) type("PingOneHosts");
        var definition =
            new RootBeanDefinition(
                hosts,
                () ->
                    Proxy.newProxyInstance(
                        hosts.getClassLoader(),
                        new Class<?>[] {hosts},
                        (proxy, method, args) ->
                            switch (method.getName()) {
                              case "auth" -> auth;
                              case "api" -> API;
                              case "equals" -> proxy == args[0];
                              case "hashCode" -> 1;
                              default -> "fakePingOneHosts";
                            }));
        definition.setPrimary(true);
        registry.registerBeanDefinition("fakePingOneHosts", definition);
      };
    }
  }

  @DynamicPropertySource
  static void properties(DynamicPropertyRegistry registry) {
    registry.add("tesseract.vault.address", PingOneConnectIT::vaultAddress);
    registry.add("tesseract.vault.token", () -> PLATFORM_TOKEN);
    // port 1: allowed but nothing listens there
    registry.add(
        "tesseract.egress.allowed-hosts", () -> "localhost:" + pingOne.port() + ",localhost:1");
    registry.add("tesseract.egress.exchange-timeout", () -> "2s");
  }

  @BeforeAll
  static void startFakePingOneAndPlatformToken() throws Exception {
    pingOne = Stubs.Server.https(Stubs.serverTls(localhostKey));
    policy(true, true);
    var token = Map.of("id", PLATFORM_TOKEN, "policies", List.of("s1a"));
    assertThat(vaultCall("POST", "/v1/auth/token/create", token).statusCode()).isEqualTo(200);
  }

  @AfterAll
  static void stopFakePingOne() {
    pingOne.close();
  }

  @BeforeEach
  void pingOneIssuesATokenAndVaultAllowsWrites() throws Exception {
    auth = URI.create("https://localhost:" + pingOne.port());
    pingOne.received.clear();
    fakeReplies(200, "{\"access_token\":\"" + ACCESS_TOKEN + "\"}");
    policy(true, true);
  }

  @Value("${local.server.port}")
  int port;

  @Autowired ApplicationContext context;

  // --- Vault, read and steered with the root token --------------------------------------

  private static String vaultAddress() {
    return "http://" + vault.getHost() + ":" + vault.getMappedPort(8200);
  }

  private static HttpResponse<String> vaultCall(String method, String path, Object json)
      throws Exception {
    return send(
        method,
        vaultAddress() + path,
        json == null
            ? BodyPublishers.noBody()
            : BodyPublishers.ofString(JSON.writeValueAsString(json)),
        "X-Vault-Token",
        ROOT_TOKEN);
  }

  /** What the platform's token may do under data/ and metadata/. */
  private static void policy(boolean data, boolean metadata) throws Exception {
    String rule = "path \"secret/%s/*\" { capabilities = [%s] }\n";
    String allow = "\"create\", \"update\", \"read\", \"list\"";
    String hcl =
        rule.formatted("data", data ? allow : "\"deny\"")
            + rule.formatted("metadata", metadata ? allow : "\"deny\"");
    assertThat(vaultCall("PUT", "/v1/sys/policies/acl/s1a", Map.of("policy", hcl)).statusCode())
        .isEqualTo(204);
  }

  /** The reply's "data" object, or null when Vault holds nothing there. */
  private static Map<?, ?> vaultRead(String path) throws Exception {
    var reply = vaultCall("GET", "/v1/secret/" + path, null);
    if (reply.statusCode() == 404) {
      return null;
    }
    assertThat(reply.statusCode()).isEqualTo(200);
    return (Map<?, ?>) json(reply.body()).get("data");
  }

  private static Map<?, ?> data(String env) throws Exception {
    Map<?, ?> read = vaultRead("data" + KV + "/" + env);
    return read == null ? null : (Map<?, ?>) read.get("data");
  }

  private static Map<?, ?> metadata(String env) throws Exception {
    return vaultRead("metadata" + KV + "/" + env);
  }

  private static Object keys() throws Exception {
    Map<?, ?> list = vaultRead("metadata" + KV + "?list=true");
    return list == null ? List.of() : list.get("keys");
  }

  // --- the platform and the fake --------------------------------------------------------

  private static HttpResponse<String> send(
      String method, String url, BodyPublisher body, String... headers) throws Exception {
    var request = HttpRequest.newBuilder(URI.create(url)).method(method, body);
    if (headers.length > 0) {
      request.headers(headers);
    }
    return CLIENT.send(request.build(), HttpResponse.BodyHandlers.ofString());
  }

  private String url(String env) {
    return "http://localhost:" + port + "/api/connections/pingone/" + env;
  }

  private HttpResponse<String> put(String env, byte[] body) throws Exception {
    return send(
        "PUT", url(env), BodyPublishers.ofByteArray(body), "Content-Type", "application/json");
  }

  private static byte[] input(String clientId, String secret) {
    return bytes(fields("NA", clientId, secret));
  }

  private static Map<String, Object> fields(Object region, Object clientId, Object secret) {
    var fields = new LinkedHashMap<String, Object>();
    fields.put("region", region);
    fields.put("clientId", clientId);
    fields.put("clientSecret", secret);
    return fields;
  }

  private static byte[] bytes(Object json) {
    return JSON.writeValueAsString(json).getBytes(UTF_8);
  }

  private static Map<?, ?> json(String body) {
    return JSON.readValue(body, Map.class);
  }

  private static String uuid() {
    return UUID.randomUUID().toString();
  }

  private static void fakeReplies(int status, String body) {
    pingOne.handle(exchange -> Stubs.reply(exchange, status, body));
  }

  // --- test 1: the tracer ---------------------------------------------------------------

  @Test
  void connectStoresTheCheckedSecretOnlyInVaultAndReplacingLeavesNoOldVersion() throws Exception {
    String env = "abcdef00-" + uuid().substring(9);
    Instant before = Instant.now();

    var reply = put(env.toUpperCase(Locale.ROOT), input(CLIENT_ID, SENTINEL));

    assertThat(reply.statusCode()).isEqualTo(200);
    assertThat(reply.body()).doesNotContain("S1a-not-a-secret", ACCESS_TOKEN);
    Map<?, ?> connection = json(reply.body());
    assertThat(connection.keySet().stream().map(String::valueOf))
        .containsExactlyInAnyOrder(
            "vendor", "environmentId", "region", "clientId", "secretSetAt", "lastCheck");
    assertThat(
            List.of("vendor", "environmentId", "region", "clientId").stream()
                .map(connection::get)
                .map(String::valueOf))
        .containsExactly("PINGONE", env, "NA", CLIENT_ID);
    Map<?, ?> check = (Map<?, ?>) connection.get("lastCheck");
    assertThat(check.size()).isEqualTo(2);
    assertThat(String.valueOf(check.get("outcome"))).isEqualTo("TOKEN_ISSUED");
    for (Object time : List.of(connection.get("secretSetAt"), check.get("checkedAt"))) {
      assertThat(Instant.parse((String) time)).isBetween(before.minusSeconds(1), Instant.now());
    }

    assertThat(pingOne.received)
        .singleElement()
        .satisfies(request -> {
          assertThat(request.method()).isEqualTo("POST");
          assertThat(request.rawUri()).isEqualTo("/" + env + "/as/token");
          assertThat(request.authorization()).isNull();
          assertThat(request.contentType()).startsWith("application/x-www-form-urlencoded");
          // toMap throws on a repeated field
          assertThat(
                  Arrays.stream(request.body().split("&"))
                      .map(field -> field.split("=", 2))
                      .collect(
                          Collectors.toMap(
                              f -> URLDecoder.decode(f[0], UTF_8),
                              f -> URLDecoder.decode(f[1], UTF_8))))
              .isEqualTo(
                  Map.of(
                      "grant_type", "client_credentials",
                      "client_id", CLIENT_ID,
                      "client_secret", SENTINEL));
        });

    assertThat(new HashMap<Object, Object>(data(env)))
        .isEqualTo(
            Map.of(
                "clientId",
                CLIENT_ID,
                "clientSecret",
                SENTINEL,
                "tokenUrl",
                auth + "/" + env + "/as/token",
                "apiOrigin",
                API.toString(),
                "scope",
                ""));
    Map<?, ?> metadata = metadata(env);
    assertThat(metadata.get("max_versions")).isEqualTo(1);
    Map<?, ?> custom = (Map<?, ?>) metadata.get("custom_metadata");
    assertThat(custom.keySet().stream().map(String::valueOf))
        .containsExactlyInAnyOrder("vendor", "region", "clientId", "checkedAt", "checkOutcome");
    assertThat(String.valueOf(custom.get("vendor"))).isEqualToIgnoringCase("pingone");
    assertThat(String.valueOf(custom.get("region"))).isEqualTo("NA");
    assertThat(String.valueOf(custom.get("clientId"))).isEqualTo(CLIENT_ID);
    assertThat(String.valueOf(custom.get("checkOutcome"))).isEqualTo("TOKEN_ISSUED");
    Instant.parse((String) custom.get("checkedAt"));

    fakeReplies(200, "not json: the body is dropped unread");
    assertThat(put(env, input(CLIENT_ID, SENTINEL + "-2")).statusCode()).isEqualTo(200);

    assertThat(String.valueOf(data(env).get("clientSecret"))).isEqualTo(SENTINEL + "-2");
    assertThat(((Map<?, ?>) metadata(env).get("versions")).keySet().stream().map(String::valueOf))
        .containsExactly("2");
    assertThat(vaultRead("data" + KV + "/" + env + "?version=1")).isNull();
  }

  // --- test 2: check outcomes -----------------------------------------------------------

  @ParameterizedTest
  @CsvSource({
    "400, CREDENTIAL_REJECTED",
    "401, CREDENTIAL_REJECTED",
    "403, CREDENTIAL_REJECTED",
    "404, CREDENTIAL_REJECTED",
    "429, PINGONE_UNAVAILABLE",
    "500, PINGONE_UNAVAILABLE",
    "503, PINGONE_UNAVAILABLE",
    "refused, PINGONE_UNAVAILABLE",
    "timeout, PINGONE_UNAVAILABLE",
    "not-allowed, HOST_NOT_ALLOWED",
    "302, UNEXPECTED_RESPONSE",
  })
  void aFailedCheckStoresAndChangesNothing(String fake, String outcome) throws Exception {
    String stored = uuid();
    assertThat(put(stored, input(CLIENT_ID, SENTINEL)).statusCode()).isEqualTo(200);
    Map<?, ?> dataBefore = data(stored);
    Map<?, ?> metadataBefore = metadata(stored);
    Stubs.Tripwire elsewhere = tripwire();
    switch (fake) {
      case "refused" -> auth = URI.create("https://localhost:1");
      case "not-allowed" -> auth = URI.create("https://localhost:" + elsewhere.port());
      case "timeout" ->
          pingOne.handle(exchange -> {
            try {
              Thread.sleep(4000);
            } catch (InterruptedException e) {
              Thread.currentThread().interrupt();
            }
            Stubs.reply(exchange, 200, "late");
          });
      default ->
          pingOne.handle(exchange -> {
            exchange
                .getResponseHeaders()
                .add("Location", "https://localhost:" + elsewhere.port() + "/");
            Stubs.reply(exchange, Integer.parseInt(fake), "{\"error\":\"synthetic\"}");
          });
    }

    String fresh = uuid();
    for (String env : List.of(fresh, stored)) {
      pingOne.received.clear();
      var reply = put(env, input("another-client", SENTINEL + "-2"));

      assertThat(reply.statusCode()).isEqualTo(422);
      assertThat(new HashMap<Object, Object>(json(reply.body())))
          .isEqualTo(Map.of("outcome", outcome));
      assertThat(pingOne.received).hasSizeLessThanOrEqualTo(1);
    }

    assertThat(elsewhere.settledConnections()).isZero();
    assertThat(data(fresh)).isNull();
    assertThat(metadata(fresh)).isNull();
    assertThat(data(stored)).isEqualTo(dataBefore);
    assertThat(metadata(stored)).isEqualTo(metadataBefore);
  }

  // --- test 3: input --------------------------------------------------------------------

  static Stream<Arguments> badInput() {
    String ok = new String(input(CLIENT_ID, SENTINEL), UTF_8);
    byte[] badUtf8 = input("a~b", "x"); // '~' is a legal client ID character
    for (int i = 0; i < badUtf8.length; i++) {
      badUtf8[i] = badUtf8[i] == '~' ? (byte) 0xFF : badUtf8[i];
    }
    var bodies = new LinkedHashMap<String, byte[]>();
    bodies.put("malformed", "{\"region\":".getBytes(UTF_8));
    bodies.put("trailing text", (ok + " x").getBytes(UTF_8));
    bodies.put("BOM", ("﻿" + ok).getBytes(UTF_8));
    bodies.put("invalid UTF-8", badUtf8);
    bodies.put("root not an object", ("[" + ok + "]").getBytes(UTF_8));
    bodies.put("duplicate key", ("{\"region\":\"NA\"," + ok.substring(1)).getBytes(UTF_8));
    bodies.put("extra property", ("{\"extra\":1," + ok.substring(1)).getBytes(UTF_8));
    for (String field : List.of("region", "clientId", "clientSecret")) {
      var fields = fields("NA", CLIENT_ID, SENTINEL);
      fields.put(field, null);
      bodies.put("null " + field, bytes(fields));
      fields.remove(field);
      bodies.put("missing " + field, bytes(fields));
    }
    bodies.put("region na", bytes(fields("na", CLIENT_ID, SENTINEL)));
    bodies.put("unknown region", bytes(fields("XX", CLIENT_ID, SENTINEL)));
    bodies.put("numeric client ID", bytes(fields("NA", 5, SENTINEL)));
    for (String clientId : List.of("a/b", "a b", "c".repeat(129))) {
      bodies.put("client ID " + clientId, input(clientId, SENTINEL));
    }
    for (String secret : List.of("", "s".repeat(257), "a b", "a\u0001b", "aéb")) {
      bodies.put("secret " + secret, input(CLIENT_ID, secret));
    }
    byte[] valid = input(CLIENT_ID, SENTINEL);
    return Stream.concat(
        bodies.entrySet().stream()
            .map(e -> Arguments.of(Named.of(e.getKey(), uuid()), e.getValue())),
        Stream.of("..%2Fx", "1-1-1-1-1", uuid().substring(1))
            .map(env -> Arguments.of(Named.of("env " + env, env), valid)));
  }

  @ParameterizedTest(name = "{0}")
  @MethodSource("badInput")
  void invalidInputIsRejectedBeforeAnythingIsSent(String env, byte[] body) throws Exception {
    Object before = keys();

    var reply = put(env, body);

    assertThat(reply.statusCode()).isEqualTo(400);
    if (!env.contains("%2F")) { // Tomcat refuses an encoded slash itself, with its own page
      assertThat(reply.body()).isEmpty();
    }
    assertThat(pingOne.received).isEmpty();
    assertThat(keys()).isEqualTo(before);
  }

  // --- test 4: size, type and method ----------------------------------------------------

  @Test
  void anOversizedBodyAWrongTypeOrAnotherMethodSendsNothing() throws Exception {
    String env = uuid();
    byte[] valid = input(CLIENT_ID, SENTINEL);
    byte[] tooBig = Arrays.copyOf(valid, 4097);
    Arrays.fill(tooBig, valid.length, tooBig.length, (byte) ' ');
    String type = "Content-Type";
    String json = "application/json";

    assertThat(put(env, tooBig).statusCode()).isEqualTo(413);
    // chunked: no Content-Length
    BodyPublisher streamed = BodyPublishers.ofInputStream(() -> new ByteArrayInputStream(tooBig));
    assertThat(send("PUT", url(env), streamed, type, json).statusCode()).isEqualTo(413);
    BodyPublisher body = BodyPublishers.ofByteArray(valid);
    assertThat(send("PUT", url(env), body, type, "text/plain").statusCode()).isEqualTo(415);
    assertThat(send("PUT", url(env), body).statusCode()).isEqualTo(415);
    for (String method : List.of("POST", "GET", "DELETE")) {
      assertThat(send(method, url(env), body, type, json).statusCode()).as(method).isEqualTo(405);
    }
    assertThat(pingOne.received).isEmpty();
    assertThat(metadata(env)).isNull();

    assertThat(put(env, Arrays.copyOf(tooBig, 4096)).statusCode()).isEqualTo(200);
  }

  // --- test 5: Vault fails --------------------------------------------------------------

  @Test
  void aVaultFailureAnswers503AndKeepsTheOldSecret() throws Exception {
    String env = uuid();
    assertThat(put(env, input(CLIENT_ID, SENTINEL)).statusCode()).isEqualTo(200);
    Map<?, ?> stored = data(env);

    policy(false, false); // 403, as for a wrong token
    assertUnavailable(put(env, input("second-client", SENTINEL + "-2")));

    policy(false, true); // metadata is written first, then the data write is refused
    assertUnavailable(put(env, input("third-client", SENTINEL + "-3")));
    assertThat(String.valueOf(((Map<?, ?>) metadata(env).get("custom_metadata")).get("clientId")))
        .isEqualTo("third-client");

    policy(true, true);
    var docker = DockerClientFactory.instance().client();
    docker.pauseContainerCmd(vault.getContainerId()).exec();
    try {
      assertUnavailable(put(env, input(CLIENT_ID, SENTINEL + "-4")));
    } finally {
      docker.unpauseContainerCmd(vault.getContainerId()).exec();
    }
    assertThat(data(env)).isEqualTo(stored);
  }

  private static void assertUnavailable(HttpResponse<String> reply) {
    assertThat(reply.statusCode()).isEqualTo(503);
    assertThat(reply.body()).isEmpty();
  }

  // --- test 6: nothing echoes the secret ------------------------------------------------

  /** Which forms of a sentinel the text holds. */
  private static List<String> leaks(String text) {
    byte[] raw = SENTINEL.getBytes(UTF_8);
    String escaped = JSON.writeValueAsString(SENTINEL);
    return Stream.of(
            "S1a-not-a-secret",
            "sentinelS1aUnquoted",
            escaped.substring(1, escaped.length() - 1),
            Base64.getEncoder().withoutPadding().encodeToString(raw),
            Base64.getUrlEncoder().withoutPadding().encodeToString(raw),
            URLEncoder.encode(SENTINEL, UTF_8))
        .filter(text::contains)
        .toList();
  }

  @Test
  void theSecretIsInNoLogLineBodyOrHeaderEvenAtTrace(CapturedOutput output) throws Exception {
    var logging = LoggingSystem.get(getClass().getClassLoader());
    var replies = new StringBuilder();
    logging.setLogLevel(LoggingSystem.ROOT_LOGGER_NAME, LogLevel.TRACE);
    try {
      record(replies, 200, put(uuid(), input(CLIENT_ID, SENTINEL)));
      fakeReplies(401, "{}");
      record(replies, 422, put(uuid(), input(CLIENT_ID, SENTINEL)));
      // an identifier, so a parser message would quote all of it
      record(replies, 400, put(uuid(), "{\"clientSecret\": sentinelS1aUnquoted}".getBytes(UTF_8)));
      record(replies, 400, put(uuid(), bytes(Map.of(SENTINEL, "x"))));
      fakeReplies(200, "{}");
      policy(false, false);
      record(replies, 503, put(uuid(), input(CLIENT_ID, SENTINEL)));
    } finally {
      logging.setLogLevel(LoggingSystem.ROOT_LOGGER_NAME, LogLevel.INFO);
    }

    assertThat(leaks(replies.toString())).isEmpty();
    assertThat(leaks(output.getAll())).isEmpty();
    LoggerFactory.getLogger(getClass()).error("planted {}", URLEncoder.encode(SENTINEL, UTF_8));
    assertThat(leaks(output.getAll())).as("control: the scanner can find a leak").isNotEmpty();
  }

  private static void record(StringBuilder seen, int status, HttpResponse<String> reply) {
    assertThat(reply.statusCode()).isEqualTo(status);
    seen.append(reply.headers().map()).append(reply.body()).append('\n');
  }

  // --- test 7: actuator -----------------------------------------------------------------

  @Test
  void actuatorExposesOnlyHealthWithoutDetails() throws Exception {
    String actuator = "http://localhost:" + port + "/actuator/";

    var health = send("GET", actuator + "health", BodyPublishers.noBody());

    assertThat(health.statusCode()).isEqualTo(200);
    assertThat(health.body()).doesNotContain("components", "details");
    for (String endpoint :
        List.of(
            "env",
            "configprops",
            "heapdump",
            "threaddump",
            "httpexchanges",
            "loggers",
            "mappings",
            "beans")) {
      assertThat(send("GET", actuator + endpoint, BodyPublishers.noBody()).statusCode())
          .as(endpoint)
          .isEqualTo(404);
    }
  }

  // --- test 9: region table -------------------------------------------------------------

  @Test
  void theProductionHostsAreTheSixFixedPairs() throws Exception {
    Class<?> hosts = type("PingOneHosts");
    Class<?> region = type("PingOneRegion");
    var production =
        context.getBeansOfType(hosts).values().stream()
            .filter(bean -> !Proxy.isProxyClass(bean.getClass()))
            .toList();
    assertThat(production).hasSize(1);
    var suffixes = new LinkedHashMap<String, String>();
    suffixes.put("NA", "com");
    suffixes.put("CA", "ca");
    suffixes.put("EU", "eu");
    suffixes.put("AU", "com.au");
    suffixes.put("SG", "sg");
    suffixes.put("ASIA", "asia");
    assertThat(Arrays.stream(region.getEnumConstants()).map(c -> ((Enum<?>) c).name()))
        .containsExactlyInAnyOrderElementsOf(suffixes.keySet());

    for (Object constant : region.getEnumConstants()) {
      String suffix = suffixes.get(((Enum<?>) constant).name());
      for (String side : List.of("api", "auth")) {
        var method = hosts.getDeclaredMethod(side, region);
        method.setAccessible(true);
        assertThat(method.invoke(production.getFirst(), constant))
            .isEqualTo(URI.create("https://" + side + ".pingone." + suffix));
      }
    }
  }

  // --- test 15: the Host filter covers the new path -------------------------------------

  /** A raw socket, because java.net.http refuses to set Host. */
  private String raw(String host, String env, byte[] body) throws IOException {
    String head =
        "PUT /api/connections/pingone/%s HTTP/1.1\r\nHost: %s\r\n".formatted(env, host)
            + "Content-Type: application/json\r\nContent-Length: %d\r\n".formatted(body.length)
            + "Connection: close\r\n\r\n";
    try (var socket = new Socket("127.0.0.1", port)) {
      socket.setSoTimeout(10_000);
      socket.getOutputStream().write(head.getBytes(UTF_8));
      socket.getOutputStream().write(body);
      return new String(socket.getInputStream().readAllBytes(), UTF_8);
    }
  }

  @Test
  void aForeignHostCannotReachTheConnectEndpoint() throws Exception {
    String env = uuid();
    byte[] body = input(CLIENT_ID, SENTINEL);

    String foreign = raw("evil.example", env, body);

    assertThat(foreign).startsWith("HTTP/1.1 421").endsWith("\r\n\r\n");
    assertThat(pingOne.received).isEmpty();
    assertThat(metadata(env)).isNull();
    assertThat(raw("localhost:" + port, env, body)).startsWith("HTTP/1.1 200");
  }
}
