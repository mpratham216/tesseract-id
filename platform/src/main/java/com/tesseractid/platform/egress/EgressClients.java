package com.tesseractid.platform.egress;

import static com.tesseractid.platform.egress.EgressException.Category.BINDING_REJECTED;
import static com.tesseractid.platform.egress.EgressException.Category.IO_ERROR;
import static com.tesseractid.platform.egress.EgressException.Category.TIMEOUT;

import com.tesseractid.platform.egress.Exchange.Sends;
import java.io.IOException;
import java.net.InetAddress;
import java.net.URI;
import java.net.URLEncoder;
import java.net.UnknownHostException;
import java.net.http.HttpClient;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.function.BiConsumer;
import java.util.function.Function;
import java.util.stream.Collectors;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.boot.context.properties.bind.DefaultValue;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.MediaType;
import org.springframework.http.client.ClientHttpRequestFactory;
import org.springframework.http.client.ClientHttpRequestInterceptor;
import org.springframework.http.client.ClientHttpResponse;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

/**
 * Guarded HTTP clients (ADR-0008). Every request is checked in the request factory, below any
 * interceptor, so the checks see what is really about to be sent. Redirects and proxies are off.
 */
@Component
@EnableConfigurationProperties({EgressClients.Settings.class, EgressClients.VaultSettings.class})
public final class EgressClients {

  public interface VendorGet {
    EgressResponse get(URI uri);
  }

  public interface TokenPost {
    EgressResponse post(Map<String, String> form);
  }

  public interface VaultGet {
    EgressResponse get(String path, String token);
  }

  public interface VaultPost {
    EgressResponse post(String path, String token, byte[] json);
  }

  /** {@code allowedHosts} are exact {@code host:port} pairs, any case. Empty allows nothing. */
  @ConfigurationProperties("tesseract.egress")
  record Settings(
      @DefaultValue List<String> allowedHosts, @DefaultValue("30s") Duration exchangeTimeout) {}

  @ConfigurationProperties("tesseract.vault")
  record VaultSettings(URI address) {}

  private final Settings settings;
  private final VaultSettings vaultSettings;
  private final HostResolver resolver;
  private final JdkClientHttpRequestFactory transport;

  EgressClients(Settings settings, VaultSettings vaultSettings, HostResolver resolver) {
    // each makes the JDK HttpClient log request headers
    for (String property :
        List.of(
            "jdk.httpclient.HttpClient.log",
            "jdk.internal.httpclient.debug",
            "jdk.internal.httpclient.hpack.debug")) {
      if (System.getProperty(property) != null) {
        throw new IllegalStateException(
            property + " must not be set: it logs Authorization headers");
      }
    }
    this.settings = settings;
    this.vaultSettings = vaultSettings;
    this.resolver = resolver;
    this.transport =
        new JdkClientHttpRequestFactory(
            HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(5))
                .followRedirects(HttpClient.Redirect.NEVER)
                .proxy(HttpClient.Builder.NO_PROXY)
                .build());
    // covers the whole exchange, body included (LimitsTest, slow drip)
    transport.setReadTimeout(settings.exchangeTimeout());
    transport.enableCompression(false);
  }

  /** Read-only client bound to one origin. The authorizer is the only interceptor. */
  public VendorGet vendor(URI origin, ClientHttpRequestInterceptor authorizer) {
    BiConsumer<HttpMethod, URI> guard =
        (method, target) -> {
          require(method == HttpMethod.GET);
          requireAllowedHttps(target);
          require(sameOrigin(origin, target));
        };
    ClientHttpRequestInterceptor interceptor = refusalAware(authorizer);
    return uri -> {
      require(uri != null);
      return exchange(
          Sends.BEARER_TOKEN,
          guard,
          client -> client.mutate().requestInterceptor(interceptor).build().get().uri(uri));
    };
  }

  /** POSTs a form to exactly this URI and nowhere else. */
  public TokenPost tokenEndpoint(URI uri) {
    BiConsumer<HttpMethod, URI> guard =
        (method, target) -> {
          require(method == HttpMethod.POST && target.equals(uri));
          requireAllowedHttps(target);
        };
    return form -> {
      require(
          uri != null
              && form != null
              && form.entrySet().stream()
                  .allMatch(field -> field.getKey() != null && field.getValue() != null));
      byte[] body =
          form.entrySet().stream()
              .map(field -> encode(field.getKey()) + "=" + encode(field.getValue()))
              .collect(Collectors.joining("&"))
              .getBytes(StandardCharsets.US_ASCII);
      return exchange(
          Sends.CLIENT_SECRET,
          guard,
          client ->
              client.post().uri(uri).contentType(MediaType.APPLICATION_FORM_URLENCODED).body(body));
    };
  }

  /** GET from the configured Vault address only; exempt from the https and address rules. */
  public VaultGet vault() {
    return (path, token) -> {
      require(path != null && token != null);
      URI uri = vaultUri(path);
      BiConsumer<HttpMethod, URI> guard =
          (method, target) -> require(method == HttpMethod.GET && target.equals(uri));
      return exchange(
          Sends.VAULT_HEADER,
          guard,
          client -> client.get().uri(uri).header("X-Vault-Token", token));
    };
  }

  /** POST to the configured Vault address only. The reply is scanned; only its status leaves. */
  public VaultPost vaultWrite() {
    return (path, token, json) -> {
      require(path != null && token != null && json != null);
      URI uri = vaultUri(path);
      BiConsumer<HttpMethod, URI> guard =
          (method, target) -> require(method == HttpMethod.POST && target.equals(uri));
      EgressResponse reply =
          exchange(
              Sends.VAULT_HEADER,
              guard,
              client ->
                  client
                      .post()
                      .uri(uri)
                      .header("X-Vault-Token", token)
                      .contentType(MediaType.APPLICATION_JSON)
                      .body(json));
      return new EgressResponse(reply.status(), new byte[0], null, null);
    };
  }

  private URI vaultUri(String path) {
    URI address = vaultSettings.address();
    require(address != null && path.startsWith("/") && !path.startsWith("//"));
    try {
      URI uri = URI.create(address.toString().replaceFirst("/$", "") + path);
      require(
          uri.getRawAuthority() != null && uri.getRawAuthority().equals(address.getRawAuthority()));
      return uri;
    } catch (IllegalArgumentException malformed) {
      throw new EgressException(BINDING_REJECTED);
    }
  }

  private EgressResponse exchange(
      Sends sends,
      BiConsumer<HttpMethod, URI> guard,
      Function<RestClient, RestClient.RequestHeadersSpec<?>> request) {
    long start = System.nanoTime();
    ClientHttpRequestFactory guarded =
        (target, method) -> {
          guard.accept(method, target);
          return new Exchange(transport.createRequest(target, method), sends, () -> expired(start));
        };
    try {
      return request
          .apply(RestClient.builder().requestFactory(guarded).build())
          .header(HttpHeaders.ACCEPT_ENCODING, "identity")
          .exchange((sent, response) -> read(sends, response));
    } catch (RuntimeException failure) {
      // always a new exception: nothing from the HTTP client may travel with it
      EgressException.Category category =
          switch (failure) {
            case EgressException own -> own.category();
            // the JDK rejecting the URI or a header value: nothing was sent
            case IllegalArgumentException unsendable -> BINDING_REJECTED;
            default -> IO_ERROR;
          };
      throw new EgressException(category == IO_ERROR && expired(start) ? TIMEOUT : category);
    }
  }

  /** The response is already a scanned {@link CappedBody}. */
  private static EgressResponse read(Sends sends, ClientHttpResponse response) throws IOException {
    HttpHeaders headers = response.getHeaders();
    // from the token endpoint it was never scanned, so it must not reach the audit log
    String requestId = sends == Sends.CLIENT_SECRET ? null : headers.getFirst(Exchange.REQUEST_ID);
    return new EgressResponse(
        response.getStatusCode().value(),
        response.getBody().readAllBytes(),
        headers.getFirst(HttpHeaders.RETRY_AFTER),
        requestId != null && requestId.matches("[A-Za-z0-9-]{1,64}") ? requestId : null);
  }

  private boolean expired(long start) {
    return System.nanoTime() - start >= settings.exchangeTimeout().toNanos();
  }

  /** Separates the authorizer's own failures (a refusal, never retried) from transport errors. */
  private static ClientHttpRequestInterceptor refusalAware(ClientHttpRequestInterceptor inner) {
    return (request, body, execution) -> {
      try {
        return inner.intercept(
            request,
            body,
            (finalRequest, finalBody) -> {
              try {
                return execution.execute(finalRequest, finalBody);
              } catch (IOException transportFailure) {
                throw new EgressException(IO_ERROR);
              }
            });
      } catch (EgressException own) {
        throw own;
      } catch (IOException | RuntimeException refusal) {
        throw new EgressException(BINDING_REJECTED);
      }
    };
  }

  /** Checked on every request, so a next link or a changed DNS answer cannot slip through. */
  private void requireAllowedHttps(URI uri) {
    String host = uri.getHost();
    // a null host covers relative, opaque and encoded-host URIs; '@' is any userinfo, even empty
    require(
        "https".equals(uri.getScheme()) && host != null && !uri.getRawAuthority().contains("@"));
    String hostPort = host + ":" + port(uri);
    require(settings.allowedHosts().stream().anyMatch(hostPort::equalsIgnoreCase));
    List<InetAddress> addresses;
    try {
      addresses = resolver.resolve(host);
    } catch (UnknownHostException unresolved) {
      throw new EgressException(IO_ERROR);
    }
    require(!addresses.isEmpty() && addresses.stream().allMatch(PublicAddresses::isPublic));
  }

  /** The target has already passed {@link #requireAllowedHttps}. */
  private static boolean sameOrigin(URI origin, URI target) {
    return "https".equals(origin.getScheme())
        && origin.getRawAuthority() != null
        && !origin.getRawAuthority().contains("@")
        && target.getHost().equalsIgnoreCase(origin.getHost())
        && port(target) == port(origin);
  }

  private static int port(URI uri) {
    return uri.getPort() == -1 ? 443 : uri.getPort();
  }

  private static String encode(String value) {
    return URLEncoder.encode(value, StandardCharsets.UTF_8);
  }

  private static void require(boolean allowed) {
    if (!allowed) {
      throw new EgressException(BINDING_REJECTED);
    }
  }
}
