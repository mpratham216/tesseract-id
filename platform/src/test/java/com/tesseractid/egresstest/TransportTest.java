package com.tesseractid.egresstest;

import static org.assertj.core.api.Assertions.assertThat;

import com.tesseractid.platform.egress.EgressClients;
import com.tesseractid.platform.egress.EgressException;
import com.tesseractid.platform.egress.EgressResponse;
import java.io.IOException;
import java.io.Serializable;
import java.lang.reflect.Modifier;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.Proxy;
import java.net.ProxySelector;
import java.net.SocketAddress;
import java.net.URI;
import java.net.URLDecoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

/**
 * S2 criterion 3 (redirects, proxy, TLS), the token endpoint and Vault targets, and the response
 * and exception contracts.
 */
class TransportTest extends EgressTestSupport {

  @ParameterizedTest
  @ValueSource(ints = {301, 302, 303, 307, 308})
  void aRedirectIsReturnedAndNotFollowed(int status) throws Exception {
    var stub = httpsStub();
    var other = tripwire();
    EgressClients clients =
        egress(resolvingTo(PUBLIC), allow("localhost:" + stub.port(), "localhost:" + other.port()));
    var client = clients.vendor(https(stub.port(), ""), bearer());

    for (URI location : List.of(https(stub.port(), "/moved"), https(other.port(), "/moved"))) {
      stub.received.clear();
      stub.handle(exchange -> {
        exchange.getResponseHeaders().add("Location", location.toString());
        Stubs.reply(exchange, status, "");
      });

      assertThat(client.get(https(stub.port(), "/start")).status()).isEqualTo(status);
      assertThat(stub.received).extracting(Stubs.Received::rawUri).containsExactly("/start");
    }
    assertThat(other.settledConnections()).isZero();
  }

  @Test
  void anAmbientProxyIsIgnored() throws Exception {
    var stub = httpsStub();
    var proxy = tripwire();
    var vault = httpStub();
    ProxySelector previous = ProxySelector.getDefault();
    Map<String, String> saved = new HashMap<>();
    Map<String, String> ambient =
        Map.of(
            "http.proxyHost", "localhost",
            "http.proxyPort", String.valueOf(proxy.port()),
            "https.proxyHost", "localhost",
            "https.proxyPort", String.valueOf(proxy.port()),
            "http.nonProxyHosts", "");
    ambient.forEach((k, v) -> saved.put(k, System.setProperty(k, v)));
    ProxySelector.setDefault(
        new ProxySelector() {
          @Override
          public List<Proxy> select(URI uri) {
            return List.of(
                new Proxy(Proxy.Type.HTTP, new InetSocketAddress("localhost", proxy.port())));
          }

          @Override
          public void connectFailed(URI uri, SocketAddress address, IOException e) {}
        });
    try {
      EgressClients clients =
          egress(
              resolvingTo(PUBLIC),
              allow("localhost:" + stub.port()),
              "tesseract.vault.address=http://localhost:" + vault.port());

      assertThat(
              clients
                  .vendor(https(stub.port(), ""), bearer())
                  .get(https(stub.port(), "/x"))
                  .status())
          .isEqualTo(200);
      assertThat(
              clients.tokenEndpoint(https(stub.port(), "/token")).post(Map.of("a", "b")).status())
          .isEqualTo(200);
      assertThat(clients.vault().get("/v1/x", "synthetic-vault-token").status()).isEqualTo(200);
      assertThat(proxy.settledConnections()).isZero();

      // control: the ambient proxy is real, a default JDK client goes through it
      try (HttpClient plain = HttpClient.newHttpClient()) {
        plain.send(
            HttpRequest.newBuilder(https(stub.port(), "/control")).build(),
            HttpResponse.BodyHandlers.discarding());
      } catch (IOException expectedBecauseTheProxyHangsUp) {
        // the connection count below is the assertion
      }
      assertThat(proxy.settledConnections()).isPositive();
    } finally {
      ProxySelector.setDefault(previous);
      saved.forEach((k, v) -> {
        if (v == null) {
          System.clearProperty(k);
        } else {
          System.setProperty(k, v);
        }
      });
    }
  }

  @Test
  void aTrustedCertificateForAnotherNameFails() throws Exception {
    var stub = track(Stubs.Server.https(Stubs.serverTls(otherNameKey)));
    EgressClients clients = egress(resolvingTo(PUBLIC), allow("localhost:" + stub.port()));

    assertEgressFailure(
        () -> clients.vendor(https(stub.port(), ""), bearer()).get(https(stub.port(), "/x")));
    assertEgressFailure(
        () -> clients.tokenEndpoint(https(stub.port(), "/token")).post(Map.of("a", "b")));

    assertThat(stub.received).isEmpty();
  }

  @Test
  void theTokenEndpointPostsTheFormToExactlyItsUri() throws Exception {
    var stub = httpsStub();
    stub.handle(exchange -> Stubs.reply(exchange, 200, "{\"synthetic\":true}"));
    EgressClients clients = egress(resolvingTo(PUBLIC), allow("localhost:" + stub.port()));
    Map<String, String> form = new LinkedHashMap<>();
    form.put("grant_type", "client_credentials");
    form.put("client_id", "synthetic-client");
    form.put("client_secret", "s&c=r+t %41 é中");
    form.put("scope", "https://api.vendor.invalid/.default");

    var response =
        clients
            .tokenEndpoint(https(stub.port(), "/tenant%2Fone/oauth2/token?v=2&x=a%20b"))
            .post(form);

    assertThat(response.status()).isEqualTo(200);
    assertThat(response.body()).asString().isEqualTo("{\"synthetic\":true}");
    assertThat(stub.received).hasSize(1);
    var sent = stub.received.getFirst();
    assertThat(sent.method()).isEqualTo("POST");
    assertThat(sent.rawUri()).isEqualTo("/tenant%2Fone/oauth2/token?v=2&x=a%20b");
    assertThat(sent.contentType()).startsWith("application/x-www-form-urlencoded");
    assertThat(sent.authorization()).isNull();
    assertThat(decodeForm(sent.body())).isEqualTo(form);
  }

  private static Map<String, String> decodeForm(String body) {
    Map<String, String> result = new LinkedHashMap<>();
    for (String pair : body.split("&")) {
      String[] parts = pair.split("=", 2);
      result.put(
          URLDecoder.decode(parts[0], StandardCharsets.UTF_8),
          URLDecoder.decode(parts[1], StandardCharsets.UTF_8));
    }
    return result;
  }

  @Test
  void theTokenEndpointDoesNotFollowARedirect() throws Exception {
    var stub = httpsStub();
    stub.handle(exchange -> {
      exchange.getResponseHeaders().add("Location", "/elsewhere");
      Stubs.reply(exchange, 307, "");
    });
    EgressClients clients = egress(resolvingTo(PUBLIC), allow("localhost:" + stub.port()));

    var response = clients.tokenEndpoint(https(stub.port(), "/token")).post(Map.of("a", "b"));

    assertThat(response.status()).isEqualTo(307);
    assertThat(stub.received).extracting(Stubs.Received::rawUri).containsExactly("/token");
  }

  /** Vault is exempt from the https and public-address rules (ADR-0008 rule 7). */
  @Test
  void vaultGetsFromTheConfiguredPlainHttpLoopbackAddress() throws Exception {
    var vault = httpStub();
    vault.handle(exchange -> Stubs.reply(exchange, 200, "{\"data\":{}}"));
    EgressClients clients =
        egress(null, "tesseract.vault.address=http://localhost:" + vault.port());

    var response =
        clients.vault().get("/v1/secret/data/tesseract/connections/abc", "synthetic-vault-token");

    assertThat(response.status()).isEqualTo(200);
    assertThat(response.body()).asString().isEqualTo("{\"data\":{}}");
    assertThat(vault.received).hasSize(1);
    var sent = vault.received.getFirst();
    assertThat(sent.method()).isEqualTo("GET");
    assertThat(sent.rawUri()).isEqualTo("/v1/secret/data/tesseract/connections/abc");
    assertThat(sent.vaultToken()).isEqualTo("synthetic-vault-token");
    assertThat(sent.authorization()).isNull();
  }

  @ParameterizedTest
  @ValueSource(
      strings = {
        "http://127.0.0.1:{Q}/v1/x",
        "//127.0.0.1:{Q}/v1/x",
        "@127.0.0.1:{Q}/v1/x",
        ":{Q}/v1/x"
      })
  void aVaultPathCannotChangeTheDestination(String template) throws Exception {
    var vault = httpStub();
    var other = track(new Stubs.Tripwire(InetAddress.getByName("127.0.0.1")));
    EgressClients clients =
        egress(null, "tesseract.vault.address=http://localhost:" + vault.port());
    String path = template.replace("{Q}", String.valueOf(other.port()));

    // either refused, or sent to the Vault address as a (meaningless) path
    try {
      clients.vault().get(path, "synthetic-vault-token");
    } catch (EgressException refused) {
      assertThat(refused.getCause()).isNull();
    }

    assertThat(other.settledConnections()).isZero();
  }

  @Test
  void vaultDoesNotFollowARedirect() throws Exception {
    var vault = httpStub();
    var other = tripwire();
    vault.handle(exchange -> {
      exchange.getResponseHeaders().add("Location", "http://localhost:" + other.port() + "/x");
      Stubs.reply(exchange, 307, "");
    });
    EgressClients clients =
        egress(null, "tesseract.vault.address=http://localhost:" + vault.port());

    assertThat(clients.vault().get("/v1/x", "synthetic-vault-token").status()).isEqualTo(307);

    assertThat(other.settledConnections()).isZero();
  }

  @ParameterizedTest
  @ValueSource(ints = {400, 401, 403, 404, 429, 500, 503})
  void anErrorStatusIsAResponseWithItsRetryAfter(int status) throws Exception {
    var stub = httpsStub();
    stub.handle(exchange -> {
      exchange.getResponseHeaders().add("Retry-After", "17");
      Stubs.reply(exchange, status, "synthetic error");
    });
    EgressClients clients = egress(resolvingTo(PUBLIC), allow("localhost:" + stub.port()));

    var response = clients.vendor(https(stub.port(), ""), bearer()).get(https(stub.port(), "/x"));

    assertThat(response.status()).isEqualTo(status);
    assertThat(response.retryAfter()).contains("17");
    assertThat(stub.received).as("egress itself never retries").hasSize(1);
  }

  @Test
  void aResponseWithoutRetryAfterHasNone() throws Exception {
    var stub = httpsStub();
    EgressClients clients = egress(resolvingTo(PUBLIC), allow("localhost:" + stub.port()));

    var response = clients.vendor(https(stub.port(), ""), bearer()).get(https(stub.port(), "/x"));

    assertThat(response.retryAfter()).isEmpty();
  }

  @Test
  void theResponsePrintsNothingOfItsContent() throws Exception {
    var stub = httpsStub();
    stub.handle(exchange -> {
      exchange.getResponseHeaders().add("Set-Cookie", "sentinel-cookie=1");
      Stubs.reply(exchange, 200, "{\"mail\":\"sentinel-body@example.invalid\"}");
    });
    EgressClients clients = egress(resolvingTo(PUBLIC), allow("localhost:" + stub.port()));

    var response =
        clients
            .vendor(https(stub.port(), ""), bearer())
            .get(https(stub.port(), "/sentinel-path?q=sentinel-query"));

    // "123, 34, 109, 97" is how Arrays.toString would start to print this body
    assertThat(response.toString())
        .doesNotContain("sentinel", "example.invalid", TOKEN, "123, 34, 109, 97", "7b226d61");
    assertThat(String.format("%s", response)).doesNotContain("sentinel", TOKEN);
    assertThat(Modifier.isFinal(EgressResponse.class.getModifiers())).isTrue();
    assertThat(EgressResponse.class.isRecord()).as("a final class, not a record").isFalse();
    assertThat(Serializable.class.isAssignableFrom(EgressResponse.class)).isFalse();
  }

  @ParameterizedTest
  @ValueSource(strings = {"refused", "cut-before-headers", "cut-mid-body"})
  void anIoFailureCarriesOnlyItsCategory(String failure) throws Exception {
    var stub = httpsStub();
    stub.handle(exchange -> {
      if (failure.equals("cut-mid-body")) {
        exchange.sendResponseHeaders(200, 1000);
        exchange.getResponseBody().write("sentinel-partial".getBytes(StandardCharsets.UTF_8));
        exchange.getResponseBody().flush();
      }
      exchange.close();
    });
    int port = stub.port();
    if (failure.equals("refused")) {
      stub.close();
    }
    EgressClients clients = egress(resolvingTo(PUBLIC), allow("localhost:" + port));

    var thrown =
        assertEgressFailure(
            () ->
                clients
                    .vendor(https(port, ""), bearer())
                    .get(https(port, "/sentinel-path?q=sentinel-query")),
            "sentinel-path",
            "sentinel-query",
            "sentinel-partial");

    assertThat(thrown.category()).isEqualTo(EgressException.Category.IO_ERROR);
  }
}
