package com.tesseractid.platform.verification;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.method;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.atomic.AtomicReference;
import java.util.stream.Collectors;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.Bean;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.mock.http.client.MockClientHttpRequest;
import org.springframework.test.context.TestPropertySource;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

/**
 * VS-A1 plan section 6, tests 9 and 10 (seam S4), ADR-0010 points 3 and 5.
 *
 * <p>Assumed shape, from plan section 4: {@code HttpEngineClient} is a Spring bean that gets a
 * {@link RestClient.Builder} and the property {@code tesseract.engine.url} injected, and only adds
 * the base URL. The platform classpath has no auto-configured {@code RestClient.Builder} yet (no
 * restclient starter), so this test supplies a plain builder bean and binds {@link
 * MockRestServiceServer} to it. UNVERIFIED here: Boot's auto-configured builder (customizers) and
 * {@code @RestClientTest}, whose module is not on the classpath.
 */
@SpringBootTest(classes = {HttpEngineClient.class, HttpEngineClientTest.BuilderConfig.class})
@TestPropertySource(properties = "tesseract.engine.url=http://engine.test")
class HttpEngineClientTest {

  private static final int CAP = 64 * 1024;

  /** Marker the fake engine puts into rejected responses; it must never reach an exception. */
  private static final String ENGINE_TEXT = "synthetic-engine-body-text";

  @TestConfiguration
  static class BuilderConfig {
    private final AtomicReference<MockRestServiceServer> bound = new AtomicReference<>();

    /** Bound before anyone can call build(), so the client under test talks to the mock. */
    @Bean
    RestClient.Builder restClientBuilder() {
      RestClient.Builder builder = RestClient.builder();
      bound.set(MockRestServiceServer.bindTo(builder).build());
      return builder;
    }

    @Bean
    MockRestServiceServer engineServer(RestClient.Builder builder) {
      return bound.get();
    }
  }

  @Autowired EngineClient client;
  @Autowired MockRestServiceServer server;

  @BeforeEach
  void reset() {
    server.reset();
  }

  private static byte[] bytes(int length, char fill) {
    byte[] data = new byte[length];
    Arrays.fill(data, (byte) fill);
    return data;
  }

  // --- test 9 ---------------------------------------------------------------------------

  @Test
  void postsTheBytesUnchangedWithExactlyTheAllowedHeaders() {
    byte[] snapshot = "{\"synthetic\":\"request \\u00e9 bytes\"}".getBytes(StandardCharsets.UTF_8);
    byte[] echo = "{\"echo\":true}".getBytes(StandardCharsets.UTF_8);
    List<String> problems = new ArrayList<>();
    server
        .expect(requestTo("http://engine.test/verify"))
        .andExpect(method(HttpMethod.POST))
        .andExpect(request -> {
          HttpHeaders headers = request.getHeaders();
          Set<String> names =
              headers.headerNames().stream()
                  .map(name -> name.toLowerCase(Locale.ROOT))
                  .collect(Collectors.toSet());
          if (!Set.of("content-type", "accept", "content-length").containsAll(names)) {
            problems.add("headers: " + names);
          }
          if (headers.getContentType() == null
              || !headers.getContentType().equalsTypeAndSubtype(MediaType.APPLICATION_JSON)) {
            problems.add("content-type: " + headers.getContentType());
          }
          if (!List.of(MediaType.APPLICATION_JSON).equals(headers.getAccept())) {
            problems.add("accept: " + headers.getAccept());
          }
          if (!Arrays.equals(((MockClientHttpRequest) request).getBodyAsBytes(), snapshot)) {
            problems.add("body bytes changed");
          }
        })
        .andRespond(withSuccess(echo, MediaType.APPLICATION_JSON));

    byte[] result = client.verify(snapshot);

    assertThat(problems).isEmpty();
    assertThat(result).isEqualTo(echo);
    server.verify();
  }

  // --- test 10 --------------------------------------------------------------------------

  @Test
  void returnsAResponseOfExactlyTheCap() {
    byte[] echo = bytes(CAP, ' ');
    server
        .expect(requestTo("http://engine.test/verify"))
        .andRespond(withSuccess(echo, MediaType.APPLICATION_JSON));

    assertThat(client.verify(new byte[] {'{', '}'})).isEqualTo(echo);
  }

  @Test
  void rejectsAResponseOverTheCap() {
    byte[] huge = (ENGINE_TEXT + " ").concat(" ".repeat(CAP)).getBytes(StandardCharsets.UTF_8);
    server
        .expect(requestTo("http://engine.test/verify"))
        .andRespond(withSuccess(huge, MediaType.APPLICATION_JSON));

    assertRejectedWithoutBodyText();
  }

  @Test
  void rejectsANon200Response() {
    server
        .expect(requestTo("http://engine.test/verify"))
        .andRespond(
            withStatus(HttpStatus.BAD_REQUEST)
                .body(ENGINE_TEXT)
                .contentType(MediaType.APPLICATION_JSON));

    assertRejectedWithoutBodyText();
  }

  @Test
  void rejectsAResponseThatIsNotJson() {
    server
        .expect(requestTo("http://engine.test/verify"))
        .andRespond(withSuccess(ENGINE_TEXT, MediaType.TEXT_PLAIN));

    assertRejectedWithoutBodyText();
  }

  private void assertRejectedWithoutBodyText() {
    assertThatThrownBy(() -> client.verify(new byte[] {'{', '}'}))
        .isInstanceOf(RuntimeException.class)
        // the adapter's own exception, not Spring's
        .isNotInstanceOf(org.springframework.web.client.RestClientException.class)
        .satisfies(thrown -> {
          for (Throwable t = thrown; t != null; t = t.getCause()) {
            assertThat(String.valueOf(t.getMessage())).doesNotContain(ENGINE_TEXT);
          }
        });
    server.verify(); // the request really went out, so the rejection was a decision on the reply
  }
}
