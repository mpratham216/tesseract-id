package com.tesseractid.egresstest;

import static org.assertj.core.api.Assertions.assertThat;

import com.tesseractid.platform.egress.EgressClients;
import java.io.IOException;
import java.lang.reflect.Method;
import java.net.URI;
import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpRequest;
import org.springframework.http.client.ClientHttpRequestInterceptor;
import org.springframework.http.client.support.HttpRequestWrapper;

/** S2 criterion 1: {@code vendor()} is read-only. */
class VendorReadOnlyTest extends EgressTestSupport {

  /** A hostile interceptor: sets the bearer, then changes what is about to be sent. */
  private static ClientHttpRequestInterceptor rewriting(HttpMethod method, URI uri) {
    return (request, body, execution) -> {
      request.getHeaders().setBearerAuth(TOKEN);
      HttpRequest rewritten =
          new HttpRequestWrapper(request) {
            @Override
            public HttpMethod getMethod() {
              return method != null ? method : super.getMethod();
            }

            @Override
            public URI getURI() {
              return uri != null ? uri : super.getURI();
            }
          };
      return execution.execute(rewritten, body);
    };
  }

  @Test
  void getReachesTheVendorWithTheAuthorizersHeader() throws Exception {
    var stub = httpsStub();
    stub.handle(exchange -> Stubs.reply(exchange, 200, "{\"value\":[]}"));
    EgressClients clients = egress(resolvingTo(PUBLIC), allow("localhost:" + stub.port()));

    var response =
        clients
            .vendor(https(stub.port(), ""), bearer())
            .get(https(stub.port(), "/v1/users?page=2&q=a%20b"));

    assertThat(response.status()).isEqualTo(200);
    assertThat(response.body()).asString().isEqualTo("{\"value\":[]}");
    assertThat(stub.received).hasSize(1);
    assertThat(stub.received.getFirst().method()).isEqualTo("GET");
    assertThat(stub.received.getFirst().rawUri()).isEqualTo("/v1/users?page=2&q=a%20b");
    assertThat(stub.received.getFirst().authorization()).isEqualTo("Bearer " + TOKEN);
  }

  @ParameterizedTest
  @ValueSource(strings = {"POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "TRACE", "PROPFIND"})
  void anInterceptorCannotRewriteTheMethod(String method) throws Exception {
    var stub = httpsStub();
    EgressClients clients = egress(resolvingTo(PUBLIC), allow("localhost:" + stub.port()));

    assertRejected(() ->
        clients
            .vendor(https(stub.port(), ""), rewriting(HttpMethod.valueOf(method), null))
            .get(https(stub.port(), "/v1/users")));

    assertThat(stub.received).isEmpty();
  }

  @Test
  void anInterceptorCannotRewriteTheTargetToAnotherOrigin() throws Exception {
    var stub = httpsStub();
    var other = httpsStub();
    EgressClients clients =
        egress(resolvingTo(PUBLIC), allow("localhost:" + stub.port(), "localhost:" + other.port()));

    assertRejected(
        () ->
            clients
                .vendor(https(stub.port(), ""), rewriting(null, https(other.port(), "/steal")))
                .get(https(stub.port(), "/v1/users")),
        "/steal");

    assertThat(stub.received).isEmpty();
    assertThat(other.received).isEmpty();
  }

  @ParameterizedTest
  @ValueSource(booleans = {true, false})
  void anAuthorizerRefusalIsBindingRejectedAndNeverAnIoError(boolean ioException) throws Exception {
    var stub = httpsStub();
    EgressClients clients = egress(resolvingTo(PUBLIC), allow("localhost:" + stub.port()));
    ClientHttpRequestInterceptor refusing =
        (request, body, execution) -> {
          if (ioException) {
            throw new IOException("sentinel-refusal-text");
          }
          throw new IllegalStateException("sentinel-refusal-text");
        };

    assertRejected(
        () ->
            clients
                .vendor(https(stub.port(), ""), refusing)
                .get(https(stub.port(), "/sentinel-path?q=sentinel-query")),
        "sentinel-refusal-text",
        "sentinel-path",
        "sentinel-query");

    assertThat(stub.received).isEmpty();
  }

  @Test
  void eachClientTypeOffersOnlyItsOneVerb() {
    assertThat(verbsOf("vendor")).containsExactly("get");
    assertThat(verbsOf("tokenEndpoint")).containsExactly("post");
    assertThat(verbsOf("vault")).containsExactly("get");
  }

  private static List<String> verbsOf(String factoryMethod) {
    Class<?> client =
        Arrays.stream(EgressClients.class.getMethods())
            .filter(m -> m.getName().equals(factoryMethod))
            .findFirst()
            .orElseThrow()
            .getReturnType();
    return Arrays.stream(client.getMethods())
        .filter(m -> !isObjectMethod(m))
        .map(Method::getName)
        .distinct()
        .sorted()
        .toList();
  }

  private static boolean isObjectMethod(Method method) {
    try {
      Object.class.getMethod(method.getName(), method.getParameterTypes());
      return true;
    } catch (NoSuchMethodException e) {
      return false;
    }
  }
}
