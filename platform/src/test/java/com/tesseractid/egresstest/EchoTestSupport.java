package com.tesseractid.egresstest;

import static org.assertj.core.api.Assertions.assertThat;

import com.sun.net.httpserver.HttpExchange;
import com.tesseractid.platform.egress.EgressClients;
import com.tesseractid.platform.egress.EgressException;
import com.tesseractid.platform.egress.EgressResponse;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import org.assertj.core.api.ThrowableAssert.ThrowingCallable;
import org.springframework.http.client.ClientHttpRequestInterceptor;

/** Shared by the S2b tests: one stub, and a vendor or Vault exchange that sends a given token. */
abstract class EchoTestSupport extends EgressTestSupport {

  /** Fake token68. It holds a slash (for the slash escape) and an A and an E (for encodings). */
  static final String SENT = "fake-token/AbCE123";

  static final String REQUEST_ID = "request-id";

  /** One egress instance and its stub; {@code kind} is "vendor" or "vault". */
  record Target(String kind, Stubs.Server stub, EgressClients clients) {
    EgressResponse send(String token) {
      return kind.equals("vendor")
          ? clients.vendor(https(stub.port(), ""), bearer(token)).get(https(stub.port(), "/x"))
          : clients.vault().get("/v1/x", token);
    }
  }

  Target target(String kind, String... extra) throws Exception {
    Stubs.Server stub = kind.equals("vault") ? httpStub() : httpsStub();
    String[] properties = Arrays.copyOf(extra, extra.length + 2);
    properties[extra.length] = allow("localhost:" + stub.port());
    properties[extra.length + 1] = "tesseract.vault.address=http://localhost:" + stub.port();
    return new Target(kind, stub, egress(resolvingTo(PUBLIC), properties));
  }

  static ClientHttpRequestInterceptor bearer(String token) {
    return (request, body, execution) -> {
      request.getHeaders().setBearerAuth(token);
      return execution.execute(request, body);
    };
  }

  /** Answers with the given headers; more than one part is sent as separate network chunks. */
  static void respond(
      HttpExchange exchange, int status, Map<String, String> headers, byte[]... parts)
      throws IOException {
    headers.forEach((name, value) -> exchange.getResponseHeaders().add(name, value));
    int length = Arrays.stream(parts).mapToInt(part -> part.length).sum();
    long declared = parts.length > 1 ? 0 : length == 0 ? -1 : length;
    exchange.sendResponseHeaders(status, declared);
    try (OutputStream out = exchange.getResponseBody()) {
      for (byte[] part : parts) {
        out.write(part);
        out.flush();
        if (parts.length > 1) {
          pause(40);
        }
      }
    }
    exchange.close();
  }

  static void pause(long millis) {
    try {
      Thread.sleep(millis);
    } catch (InterruptedException e) {
      Thread.currentThread().interrupt();
    }
  }

  static byte[] utf8(String text) {
    return text.getBytes(StandardCharsets.UTF_8);
  }

  static byte[] concat(byte[]... parts) {
    ByteArrayOutputStream out = new ByteArrayOutputStream();
    for (byte[] part : parts) {
      out.writeBytes(part);
    }
    return out.toByteArray();
  }

  /**
   * The category must be the only thing that comes out: no message, cause, status or other state,
   * and exactly one request reached the stub.
   */
  static void assertAlone(
      Target target, EgressException.Category category, ThrowingCallable call, String... secrets) {
    EgressException thrown = assertEgressFailure(call, secrets);
    assertThat(thrown.category()).isEqualTo(category);
    assertThat(thrown.getMessage()).isNull();
    assertThat(thrown.toString()).isEqualTo("EgressException[" + category + "]");
    assertThat(
            Arrays.stream(EgressException.class.getDeclaredFields())
                .filter(field -> !Modifier.isStatic(field.getModifiers()))
                .map(Field::getName))
        .containsExactly("category");
    assertThat(target.stub().received).hasSize(1);
  }

  /** Sends {@code token} once more and expects the echo refusal. */
  static void assertEcho(Target target, String token) {
    target.stub().received.clear();
    assertAlone(target, EgressException.Category.CREDENTIAL_ECHO, () -> target.send(token), token);
  }

  /** A 200 that must pass, with the body exactly as the stub sent it. */
  static void assertPassesUnchanged(Target target, String token, byte[] body, String what) {
    target.stub().handle(exchange -> respond(exchange, 200, Map.of(), body));
    EgressResponse response = target.send(token);
    assertThat(response.status()).as(what).isEqualTo(200);
    assertThat(response.body()).as(what).isEqualTo(body);
  }

  static List<String> kinds() {
    return List.of("vendor", "vault");
  }
}
