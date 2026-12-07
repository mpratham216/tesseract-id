package com.tesseractid.platform.verification;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.regex.Pattern;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.mock.web.MockHttpServletResponse;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

/**
 * VS-A1 plan section 6, tests 6 to 8 (seam S3): POST /api/verifications with a stub EngineClient.
 */
@WebMvcTest(VerificationController.class)
@Import(VerificationControllerTest.StubConfig.class)
class VerificationControllerTest {

  private static final Path IR = Path.of("..", "contracts", "ir", "v0");
  private static final String URL = "/api/verifications";
  private static final int FOUR_MIB = 4 * 1024 * 1024;

  @TestConfiguration
  static class StubConfig {
    @Bean
    StubEngineClient stubEngineClient() {
      return new StubEngineClient();
    }
  }

  @Autowired MockMvc mvc;
  @Autowired StubEngineClient engine;

  @BeforeEach
  void resetStub() {
    engine.reset();
  }

  private static byte[] read(String relative) throws IOException {
    return Files.readAllBytes(IR.resolve(relative));
  }

  private static byte[] spaces(int length) {
    byte[] body = new byte[length];
    Arrays.fill(body, (byte) ' ');
    return body;
  }

  /** The request reports no Content-Length at all, like a chunked upload. */
  private static RequestPostProcessor streamed() {
    return request -> {
      var chunked =
          new MockHttpServletRequest(
              request.getServletContext(), request.getMethod(), request.getRequestURI()) {
            @Override
            public int getContentLength() {
              return -1;
            }

            @Override
            public long getContentLengthLong() {
              return -1L;
            }
          };
      chunked.setContent(request.getContentAsByteArray());
      chunked.setContentType(request.getContentType());
      return chunked;
    };
  }

  /** No token of six or more characters from the input may come back in the response. */
  private static void assertNoInputText(MockHttpServletResponse response, byte[] input)
      throws Exception {
    String body = response.getContentAsString(StandardCharsets.UTF_8);
    String text = new String(input, StandardCharsets.UTF_8);
    var echoed =
        Pattern.compile("[A-Za-z0-9_/.-]{6,}")
            .matcher(text)
            .results()
            .map(m -> m.group())
            .filter(body::contains)
            .toList();
    assertThat(echoed).isEmpty();
  }

  // --- test 6 ---------------------------------------------------------------------------

  @Test
  void forwardsExactlyTheRequestBytesAndReturnsTheEngineBytesUnchanged() throws Exception {
    byte[] snapshot = read("golden/snapshot-full.json");
    byte[] echo = read("golden/echo-full.json");
    engine.reply = echo;

    MockHttpServletResponse response =
        mvc.perform(
                post(URL)
                    .contentType(MediaType.APPLICATION_JSON)
                    .content(snapshot)
                    .header("Authorization", "Bearer synthetic-test-value")
                    .header("Cookie", "session=synthetic-test-value")
                    .header("X-Vault-Token", "synthetic-test-value"))
            .andReturn()
            .getResponse();

    assertThat(response.getStatus()).isEqualTo(200);
    assertThat(MediaType.parseMediaType(response.getContentType()))
        .matches(type -> type.isCompatibleWith(MediaType.APPLICATION_JSON));
    assertThat(response.getContentAsByteArray()).isEqualTo(echo);
    assertThat(engine.received).hasSize(1);
    assertThat(engine.received.get(0)).isEqualTo(snapshot);
  }

  @Test
  void acceptsABodyOfExactlyFourMiB() throws Exception {
    byte[] minimal = read("golden/snapshot-minimal.json");
    byte[] padded = spaces(FOUR_MIB);
    System.arraycopy(minimal, 0, padded, 0, minimal.length);
    engine.reply = read("golden/echo-minimal.json");

    MockHttpServletResponse response =
        mvc.perform(post(URL).contentType(MediaType.APPLICATION_JSON).content(padded))
            .andReturn()
            .getResponse();

    assertThat(response.getStatus()).isEqualTo(200);
    assertThat(engine.received).hasSize(1);
    assertThat(engine.received.get(0)).isEqualTo(padded);
  }

  // --- test 7 ---------------------------------------------------------------------------

  @Test
  void rejectsFourMiBPlusOneWithAnHonestContentLength() throws Exception {
    MockHttpServletResponse response =
        mvc.perform(post(URL).contentType(MediaType.APPLICATION_JSON).content(spaces(FOUR_MIB + 1)))
            .andReturn()
            .getResponse();

    assertThat(response.getStatus()).isEqualTo(413);
    assertThat(engine.received).isEmpty();
  }

  @Test
  void rejectsFourMiBPlusOneStreamedWithNoContentLength() throws Exception {
    MockHttpServletResponse response =
        mvc.perform(
                post(URL)
                    .contentType(MediaType.APPLICATION_JSON)
                    .content(spaces(FOUR_MIB + 1))
                    .with(streamed()))
            .andReturn()
            .getResponse();

    assertThat(response.getStatus()).isEqualTo(413);
    assertThat(engine.received).isEmpty();
  }

  // --- test 8 ---------------------------------------------------------------------------

  @ParameterizedTest
  @ValueSource(strings = {"invalid/duplicate-key.json", "invalid/extra-property.json"})
  void rejectsAnInvalidSnapshotWithoutCallingTheEngine(String fixture) throws Exception {
    byte[] bad = read(fixture);

    MockHttpServletResponse response =
        mvc.perform(post(URL).contentType(MediaType.APPLICATION_JSON).content(bad))
            .andReturn()
            .getResponse();

    assertThat(response.getStatus()).isEqualTo(400);
    assertThat(engine.received).isEmpty();
    assertNoInputText(response, bad);
  }

  @Test
  void rejectsANonJsonContentTypeWithoutCallingTheEngine() throws Exception {
    byte[] snapshot = read("golden/snapshot-minimal.json");

    MockHttpServletResponse response =
        mvc.perform(post(URL).contentType(MediaType.TEXT_PLAIN).content(snapshot))
            .andReturn()
            .getResponse();

    assertThat(response.getStatus()).isEqualTo(415);
    assertThat(engine.received).isEmpty();
    assertNoInputText(response, snapshot);
  }
}
