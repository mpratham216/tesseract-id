package com.tesseractid.platform.verification;

import static org.assertj.core.api.Assertions.assertThat;

import com.tesseractid.platform.TesseractPlatformApplication;
import java.io.IOException;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Import;
import org.springframework.context.annotation.Primary;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.postgresql.PostgreSQLContainer;

/**
 * M1-S1 plan section 6, test N1 (seam S6): the inbound Host allow-list. Raw sockets, because
 * java.net.http refuses to set Host. Lives in this package to stub the package-private
 * EngineClient.
 */
@SpringBootTest(
    classes = TesseractPlatformApplication.class,
    webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@Testcontainers
@Import(HostAllowListIT.StubConfig.class)
@ExtendWith(OutputCaptureExtension.class)
class HostAllowListIT {

  @Container @ServiceConnection
  static PostgreSQLContainer postgres = new PostgreSQLContainer("postgres:17-alpine");

  @TestConfiguration
  static class StubConfig {
    @Bean
    @Primary
    StubEngineClient stubEngineClient() {
      return new StubEngineClient();
    }
  }

  private static final Path GOLDEN = Path.of("..", "contracts", "ir", "v0", "golden");

  @Value("${local.server.port}")
  int port;

  @Autowired StubEngineClient engine;

  @BeforeEach
  void resetStub() throws IOException {
    engine.reset();
    engine.reply = Files.readAllBytes(GOLDEN.resolve("echo-minimal.json"));
  }

  private record Reply(int status, String body) {}

  /** Sends one request with exactly these header lines; {port} in a line is the server's port. */
  private Reply send(String requestLine, String body, String... headers) throws IOException {
    var head = new StringBuilder(requestLine).append("\r\n");
    for (String header : headers) {
      head.append(header.replace("{port}", Integer.toString(port))).append("\r\n");
    }
    byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
    if (bytes.length > 0) {
      head.append("Content-Type: application/json\r\nContent-Length: ")
          .append(bytes.length)
          .append("\r\n");
    }
    head.append("Connection: close\r\n\r\n");
    try (var socket = new Socket("127.0.0.1", port)) {
      socket.setSoTimeout(10_000);
      socket.getOutputStream().write(head.toString().getBytes(StandardCharsets.US_ASCII));
      socket.getOutputStream().write(bytes);
      String reply = new String(socket.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
      return new Reply(
          Integer.parseInt(reply.split(" ", 3)[1]), reply.substring(reply.indexOf("\r\n\r\n") + 4));
    }
  }

  private Reply health(String... headers) throws IOException {
    return send("GET /actuator/health HTTP/1.1", "", headers);
  }

  private Reply verify(String... headers) throws IOException {
    String snapshot = Files.readString(GOLDEN.resolve("snapshot-minimal.json"));
    return send("POST /api/verifications HTTP/1.1", snapshot, headers);
  }

  private static void assertMisdirected(Reply reply) {
    assertThat(reply.status()).isEqualTo(421);
    assertThat(reply.body()).isEmpty();
  }

  @ParameterizedTest
  @ValueSource(strings = {"localhost:{port}", "127.0.0.1:{port}", "LOCALHOST"})
  void anAllowedHostReachesTheEndpointWhileAForeignOneDoesNot(String host) throws Exception {
    // control: without it, "passes the filter" would hold with no filter at all
    assertMisdirected(verify("Host: evil.example"));
    assertThat(engine.received).isEmpty();

    Reply health = health("Host: " + host);
    assertThat(health.status()).isEqualTo(200);
    assertThat(health.body()).contains("UP");
    assertThat(verify("Host: " + host).status()).isEqualTo(200);
    assertThat(engine.received).hasSize(1);
  }

  /** Each value is the request's header lines, separated by '|'. */
  @ParameterizedTest
  @ValueSource(
      strings = {
        "Host: evil.example",
        "Host: evil.example:{port}",
        "Host: localhost.evil.example",
        "Host: 127.0.0.1.nip.io",
        "Host: [::1]:{port}",
        "Host:",
        "Host: evil.example|X-Forwarded-Host: localhost",
      })
  void anyOtherHostIsMisdirected(String headerLines, CapturedOutput output) throws Exception {
    String[] headers = headerLines.split("\\|");

    assertMisdirected(health(headers));
    assertMisdirected(verify(headers));
    assertThat(engine.received).isEmpty();
    assertThat(output.getAll()).doesNotContain("evil.example");
  }

  /** Tomcat answers 400 to these before any filter runs, so either status and any body will do. */
  @ParameterizedTest
  @ValueSource(
      strings = {
        "Host: localhost:abc",
        "Host: localhost|Host: localhost",
        "Host: localhost|Host: evil.example",
      })
  void aMalformedOrRepeatedHostGoesNoFurther(String headerLines, CapturedOutput output)
      throws Exception {
    String[] headers = headerLines.split("\\|");

    assertThat(health(headers).status()).isIn(400, 421);
    assertThat(verify(headers).status()).isIn(400, 421);
    assertThat(engine.received).isEmpty();
    assertThat(output.getAll()).doesNotContain("evil.example");
  }

  @Test
  void aRequestWithoutHostGoesNoFurther() throws Exception {
    String snapshot = Files.readString(GOLDEN.resolve("snapshot-minimal.json"));

    // HTTP/1.1: Tomcat may answer 400 before any filter runs
    for (Reply reply : List.of(health(), verify())) {
      assertThat(reply.status()).isIn(400, 421);
    }
    assertMisdirected(send("GET /actuator/health HTTP/1.0", ""));
    assertMisdirected(send("POST /api/verifications HTTP/1.0", snapshot));
    assertThat(engine.received).isEmpty();
  }
}
