package com.tesseractid.egresstest;

import static org.assertj.core.api.Assertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import com.sun.net.httpserver.HttpExchange;
import com.tesseractid.platform.egress.EgressClients;
import com.tesseractid.platform.egress.EgressException;
import com.tesseractid.platform.egress.EgressResponse;
import java.io.IOException;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.Arrays;
import java.util.Map;
import java.util.function.Function;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;

/** S2 criterion 4: one deadline for the whole exchange, and a 32 MB body cap. */
class LimitsTest extends EgressTestSupport {

  private static final String TIMEOUT = "tesseract.egress.exchange-timeout=1s";
  private static final int CAP = 32 * 1024 * 1024;

  private static void pause(long millis) {
    try {
      Thread.sleep(millis);
    } catch (InterruptedException e) {
      Thread.currentThread().interrupt();
    }
  }

  /** Writes {@code count} bytes, one every {@code gapMillis}, after the headers. */
  private static void drip(HttpExchange exchange, int count, long gapMillis) throws IOException {
    exchange.sendResponseHeaders(200, 0);
    try (OutputStream out = exchange.getResponseBody()) {
      for (int i = 0; i < count; i++) {
        pause(gapMillis);
        out.write('a');
        out.flush();
      }
    }
  }

  /** One exchange of the given kind against the stub, with a 1 s exchange timeout. */
  private Function<String, EgressResponse> client(String kind, Stubs.Server stub) {
    EgressClients clients = clientsFor(stub, TIMEOUT);
    return path -> call(clients, kind, stub, path);
  }

  private EgressClients clientsFor(Stubs.Server stub, String... extra) {
    String[] properties = Arrays.copyOf(extra, extra.length + 2);
    properties[extra.length] = allow("localhost:" + stub.port());
    properties[extra.length + 1] = "tesseract.vault.address=http://localhost:" + stub.port();
    return egress(resolvingTo(PUBLIC), properties);
  }

  private static EgressResponse call(
      EgressClients clients, String kind, Stubs.Server stub, String path) {
    return switch (kind) {
      case "vendor" ->
          clients.vendor(https(stub.port(), ""), bearer()).get(https(stub.port(), path));
      case "token" -> clients.tokenEndpoint(https(stub.port(), path)).post(Map.of("a", "b"));
      default -> clients.vault().get(path, "synthetic-vault-token");
    };
  }

  private Stubs.Server stubFor(String kind) throws Exception {
    return kind.equals("vault") ? httpStub() : httpsStub();
  }

  @ParameterizedTest
  @CsvSource({
    "vendor,slow-headers",
    "vendor,slow-drip",
    "token,slow-headers",
    "token,slow-drip",
    "vault,slow-headers",
    "vault,slow-drip"
  })
  void aSlowExchangeEndsAtTheDeadline(String kind, String mode) throws Exception {
    var stub = stubFor(kind);
    stub.handle(exchange -> {
      if (mode.equals("slow-headers")) {
        pause(15_000);
        Stubs.reply(exchange, 200, "late");
      } else {
        // each gap is far below the deadline: only a whole-exchange deadline can end this
        drip(exchange, 150, 100);
      }
    });
    var exchange = client(kind, stub);
    long start = System.nanoTime();

    var thrown =
        assertTimeoutPreemptively(
            Duration.ofSeconds(12), () -> assertEgressFailure(() -> exchange.apply("/slow")));

    Duration elapsed = Duration.ofNanos(System.nanoTime() - start);
    assertThat(thrown.category()).isEqualTo(EgressException.Category.TIMEOUT);
    assertThat(elapsed).isBetween(Duration.ofMillis(900), Duration.ofSeconds(5));
    assertThat(stub.received).hasSize(1);
  }

  @ParameterizedTest
  @ValueSource(strings = {"vendor", "token", "vault"})
  void theDeadlineAppliesToEachExchangeOnItsOwn(String kind) throws Exception {
    var stub = stubFor(kind);
    stub.handle(exchange -> drip(exchange, 3, 200));
    var exchange = client(kind, stub);

    // three exchanges of 0.6 s each: together they outlast the 1 s timeout
    for (int i = 0; i < 3; i++) {
      assertThat(exchange.apply("/ok").body()).asString().isEqualTo("aaa");
    }
  }

  private static void send(HttpExchange exchange, int size, boolean chunked) throws IOException {
    byte[] block = new byte[64 * 1024];
    Arrays.fill(block, (byte) 'a');
    exchange.sendResponseHeaders(200, chunked ? 0 : size);
    try (OutputStream out = exchange.getResponseBody()) {
      for (int left = size; left > 0; left -= block.length) {
        out.write(block, 0, Math.min(left, block.length));
      }
    }
  }

  @ParameterizedTest
  @CsvSource({"vendor,true", "vendor,false", "token,true", "vault,true"})
  void aBodyOfThirtyTwoMegabytesPlusOneByteFails(String kind, boolean chunked) throws Exception {
    var stub = stubFor(kind);
    stub.handle(exchange -> send(exchange, CAP + 1, chunked));
    // the default timeout, so that only the size can fail this exchange
    EgressClients clients = clientsFor(stub);

    var thrown = assertEgressFailure(() -> call(clients, kind, stub, "/big"), "aaaaaaaa");

    assertThat(thrown.category()).isEqualTo(EgressException.Category.BODY_TOO_LARGE);
  }

  @Test
  void aBodyOfExactlyThirtyTwoMegabytesIsReturnedWhole() throws Exception {
    var stub = httpsStub();
    stub.handle(exchange -> send(exchange, CAP, true));
    EgressClients clients = clientsFor(stub);

    byte[] body = call(clients, "vendor", stub, "/big").body();

    assertThat(body).hasSize(CAP);
    assertThat(new String(body, CAP - 8, 8, StandardCharsets.US_ASCII)).isEqualTo("aaaaaaaa");
  }
}
