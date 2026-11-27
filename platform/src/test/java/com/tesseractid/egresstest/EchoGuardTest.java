package com.tesseractid.egresstest;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.catchThrowable;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;

/** S2b, ADR-0008 rule 9: a response that echoes the sent token verbatim is refused. */
class EchoGuardTest extends EchoTestSupport {

  private static final String OTHER = "other-token/XyZE789";

  @ParameterizedTest
  @CsvSource({
    "vendor,200", "vendor,302", "vendor,401", "vendor,404", "vendor,429", "vendor,503",
    "vault,200", "vault,302", "vault,401", "vault,404", "vault,429", "vault,503"
  })
  void anEchoInTheBodyIsRefused(String kind, int status) throws Exception {
    var target = target(kind);
    Map<String, List<String>> bodies = new LinkedHashMap<>();
    bodies.put("start", List.of(SENT + " trailing text"));
    bodies.put("middle", List.of("{\"a\":\"" + SENT + "\",\"b\":1}"));
    bodies.put("end", List.of("leading text " + SENT));
    bodies.put("whole body", List.of(SENT));
    bodies.put("inside a longer word", List.of("abc" + SENT + "def"));
    bodies.put("after a large prefix", List.of("x".repeat(100_000) + SENT));
    bodies.put("two chunks", List.of("a " + SENT.substring(0, 7), SENT.substring(7) + " z"));
    bodies.put(
        "three chunks", List.of(SENT.substring(0, 1), SENT.substring(1, 17), SENT.substring(17)));

    for (var body : bodies.entrySet()) {
      byte[][] parts = body.getValue().stream().map(EchoTestSupport::utf8).toArray(byte[][]::new);
      target.stub().handle(exchange -> respond(exchange, status, Map.of(), parts));

      assertThat(catchThrowable(() -> target.send(SENT))).as(body.getKey()).isNotNull();
      assertEcho(target, SENT);
    }
  }

  /** The raw value is scanned before it is sanitised, so a droppable value still refuses. */
  @ParameterizedTest
  @CsvSource({
    "vendor,200", "vendor,302", "vendor,401", "vendor,404", "vendor,429", "vendor,503",
    "vault,200", "vault,302", "vault,401", "vault,404", "vault,429", "vault,503"
  })
  void anEchoInASurvivingHeaderIsRefused(String kind, int status) throws Exception {
    var target = target(kind);
    List<Map<String, String>> headers =
        List.of(
            Map.of("Retry-After", SENT),
            Map.of("Retry-After", "17 " + SENT),
            Map.of(REQUEST_ID, SENT),
            Map.of("Request-Id", "id-" + SENT + "; junk"),
            Map.of(REQUEST_ID, "a".repeat(80) + SENT));

    for (var header : headers) {
      target.stub().handle(exchange -> respond(exchange, status, header, utf8("{}")));

      assertThat(catchThrowable(() -> target.send(SENT))).as("%s", header).isNotNull();
      assertEcho(target, SENT);
    }
  }

  /** A token made only of request-id characters would survive sanitising. */
  @ParameterizedTest
  @MethodSource("kinds")
  void aTokenThatLooksLikeARequestIdIsStillRefused(String kind) throws Exception {
    var target = target(kind);
    String token = "fake-token-AbC123";
    target.stub().handle(exchange -> respond(exchange, 200, Map.of(REQUEST_ID, token), utf8("{}")));

    assertEcho(target, token);
  }

  @ParameterizedTest
  @MethodSource("kinds")
  void anEchoInASecondValueOfASurvivingHeaderIsRefused(String kind) throws Exception {
    var target = target(kind);
    for (String name : List.of(REQUEST_ID, "Retry-After")) {
      target
          .stub()
          .handle(exchange -> {
            exchange.getResponseHeaders().add(name, "17");
            respond(exchange, 429, Map.of(name, SENT), utf8("slow down"));
          });

      assertEcho(target, SENT);
    }
  }

  /** ADR-0008 rule 9: refused before the authorizer (and so any retry logic) sees a response. */
  @ParameterizedTest
  @ValueSource(ints = {200, 401, 429})
  void theAuthorizerNeverSeesAnEchoingResponse(int status) throws Exception {
    var target = target("vendor");
    var stub = target.stub();
    stub.handle(exchange -> respond(exchange, status, Map.of(), utf8("echo " + SENT)));
    AtomicReference<Object> seen = new AtomicReference<>();
    var client =
        target
            .clients()
            .vendor(
                https(stub.port(), ""),
                (request, body, execution) -> {
                  request.getHeaders().setBearerAuth(SENT);
                  var response = execution.execute(request, body);
                  seen.set(response);
                  return response;
                });

    var thrown = catchThrowable(() -> client.get(https(stub.port(), "/x")));

    assertThat(thrown).hasToString("EgressException[CREDENTIAL_ECHO]");
    assertThat(seen.get()).as("response handed to the authorizer").isNull();
  }

  @ParameterizedTest
  @MethodSource("kinds")
  void aBodyWithoutTheSentTokenPasses(String kind) throws Exception {
    var target = target(kind);
    List<String> bodies =
        List.of(
            "{\"token_type\":\"Bearer\"}",
            "Bearer",
            "Authorization: Bearer " + OTHER,
            "{\"a\":\"" + OTHER + "\"}",
            // exact, case-sensitive bytes
            SENT.toUpperCase(Locale.ROOT),
            SENT.substring(1),
            SENT.substring(0, SENT.length() - 1),
            SENT.substring(0, 5) + " " + SENT.substring(5));

    for (String body : bodies) {
      assertPassesUnchanged(target, SENT, utf8(body), body);
    }
  }

  @ParameterizedTest
  @MethodSource("kinds")
  void headersWithoutTheSentTokenKeepTheResponse(String kind) throws Exception {
    var target = target(kind);
    target
        .stub()
        .handle(exchange ->
            respond(exchange, 429, Map.of("Retry-After", "17", REQUEST_ID, "Bearer"), utf8("x")));

    var response = target.send(SENT);

    assertThat(response.status()).isEqualTo(429);
    assertThat(response.retryAfter()).contains("17");
  }

  /** S2b "keeps nothing": the guard knows only the token of this exchange, never an earlier one. */
  @ParameterizedTest
  @MethodSource("kinds")
  void anEarlierExchangesTokenIsNotRemembered(String kind) throws Exception {
    var target = target(kind);
    assertPassesUnchanged(target, SENT, utf8("{}"), "first exchange");

    assertPassesUnchanged(target, OTHER, utf8("old " + SENT), "echo of the earlier token");

    target.stub().handle(exchange -> respond(exchange, 200, Map.of(), utf8("new " + OTHER)));
    assertEcho(target, OTHER);
    assertPassesUnchanged(target, SENT, utf8("old " + OTHER), "after a refusal");
  }

  /** Two exchanges in flight on one egress: each is checked against its own token only. */
  @ParameterizedTest
  @MethodSource("kinds")
  void concurrentExchangesAreCheckedAgainstTheirOwnToken(String kind) throws Exception {
    var target = target(kind);
    var bothArrived = new CyclicBarrier(2);
    target
        .stub()
        .handle(exchange -> {
          try {
            bothArrived.await(20, TimeUnit.SECONDS);
          } catch (Exception e) {
            throw new IllegalStateException(e);
          }
          // always echoes SENT, whichever token was sent
          respond(exchange, 200, Map.of(), utf8("echo " + SENT));
        });

    try (var executor = Executors.newFixedThreadPool(2)) {
      for (int round = 0; round < 5; round++) {
        Future<Throwable> own = executor.submit(() -> catchThrowable(() -> target.send(SENT)));
        Future<Throwable> other = executor.submit(() -> catchThrowable(() -> target.send(OTHER)));

        assertThat(other.get()).as("round %d: not its token", round).isNull();
        assertThat(own.get())
            .as("round %d: its own token", round)
            .hasToString("EgressException[CREDENTIAL_ECHO]");
      }
    }
  }
}
