package spike;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpMethod;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.web.client.ResourceAccessException;
import org.springframework.web.client.RestClient;

class HttpTest {
  static HttpServer srv;
  static String base;
  static final AtomicInteger page2Hits = new AtomicInteger();
  static final List<String> methods = new CopyOnWriteArrayList<>();

  @BeforeAll
  static void start() throws IOException {
    srv = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
    base = "http://127.0.0.1:" + srv.getAddress().getPort();
    srv.createContext(
        "/users",
        x -> {
          methods.add(x.getRequestMethod());
          if (x.getRequestURI().getQuery() == null) {
            send(
                x,
                200,
                "{\"value\":[{\"id\":\"1\"},{\"id\":\"2\"}],\"@odata.nextLink\":\""
                    + base
                    + "/users?page=2\"}");
          } else if (page2Hits.getAndIncrement() == 0) { // first hit on page 2 is throttled
            x.getResponseHeaders().add("Retry-After", "1");
            send(x, 429, "");
          } else {
            send(x, 200, "{\"value\":[{\"id\":\"3\"}]}");
          }
        });
    srv.createContext(
        "/slow",
        x -> {
          try {
            Thread.sleep(2000);
          } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
          }
          send(x, 200, "{}");
        });
    srv.start();
  }

  static void send(HttpExchange x, int code, String b) throws IOException {
    byte[] bytes = b.getBytes(StandardCharsets.UTF_8);
    x.getResponseHeaders().add("Content-Type", "application/json");
    x.sendResponseHeaders(code, bytes.length == 0 ? -1 : bytes.length);
    if (bytes.length > 0) x.getResponseBody().write(bytes);
    x.close();
  }

  @AfterAll
  static void stop() {
    srv.stop(0);
  }

  static RestClient client(Duration readTimeout) {
    var hc =
        HttpClient.newBuilder()
            .connectTimeout(Duration.ofMillis(500))
            .followRedirects(HttpClient.Redirect.NEVER)
            .build();
    var f = new JdkClientHttpRequestFactory(hc);
    f.setReadTimeout(readTimeout);
    return RestClient.builder()
        .requestFactory(f)
        .baseUrl(base)
        .requestInterceptor(
            (req, body, ex) -> {
              if (req.getMethod() != HttpMethod.GET)
                throw new IllegalStateException("read-only: " + req.getMethod() + " blocked");
              return ex.execute(req, body);
            })
        .build();
  }

  @SuppressWarnings("unchecked")
  static Map<String, Object> get(RestClient rc, String url) throws InterruptedException {
    for (int i = 0; i < 3; i++) {
      Map<String, Object> r =
          rc.get()
              .uri(URI.create(url))
              .exchange(
                  (req, res) ->
                      res.getStatusCode().value() == 429
                          ? Map.<String, Object>of("retry", res.getHeaders().getFirst("Retry-After"))
                          : res.bodyTo(Map.class));
      if (!r.containsKey("retry")) return r;
      Thread.sleep(Long.parseLong((String) r.get("retry")) * 1000);
    }
    throw new IllegalStateException("throttled");
  }

  @Test
  @SuppressWarnings("unchecked")
  void pagesWithNextLinkAndHonoursRetryAfter() throws Exception {
    var rc = client(Duration.ofSeconds(5));
    var ids = new ArrayList<String>();
    String url = base + "/users";
    long t0 = System.nanoTime();
    while (url != null) {
      // nextLink must stay on the vendor host
      assertThat(URI.create(url).getAuthority()).isEqualTo(URI.create(base).getAuthority());
      var page = get(rc, url);
      ((List<Map<String, String>>) page.get("value")).forEach(u -> ids.add(u.get("id")));
      url = (String) page.get("@odata.nextLink");
    }
    long ms = (System.nanoTime() - t0) / 1_000_000;
    System.out.println("PAGING ids=" + ids + " elapsedMs=" + ms + " page2Hits=" + page2Hits.get());
    assertThat(ids).containsExactly("1", "2", "3");
    assertThat(ms).isGreaterThanOrEqualTo(1000);
  }

  @Test
  void readTimeoutFires() {
    assertThatThrownBy(
            () -> client(Duration.ofMillis(300)).get().uri("/slow").retrieve().body(String.class))
        .isInstanceOf(ResourceAccessException.class)
        .satisfies(e -> System.out.println("TIMEOUT " + e.getMessage()));
  }

  @Test
  void nonGetBlocked() {
    var rc = client(Duration.ofSeconds(1));
    for (String m : List.of("POST", "PUT", "PATCH", "DELETE")) {
      assertThatThrownBy(
              () -> rc.method(HttpMethod.valueOf(m)).uri("/users").retrieve().toBodilessEntity())
          .hasMessageContaining("blocked");
    }
    assertThat(methods).doesNotContain("POST", "PUT", "PATCH", "DELETE");
  }
}
