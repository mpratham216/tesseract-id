package com.tesseractid.platform.verification;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockHttpServletResponse;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@WebMvcTest(VerificationController.class)
@ExtendWith(OutputCaptureExtension.class)
class EngineFailureTest {

  @Autowired MockMvc mvc;
  @MockitoBean EngineClient engine;

  @Test
  void anEngineFailureIsA502WithNoBodyAndNoLog(CapturedOutput output) throws Exception {
    when(engine.verify(any())).thenThrow(new EngineException("engine call failed"));
    byte[] snapshot =
        Files.readAllBytes(Path.of("..", "contracts", "ir", "v0", "golden/snapshot-minimal.json"));

    MockHttpServletResponse response =
        mvc.perform(
                post("/api/verifications")
                    .contentType(MediaType.APPLICATION_JSON)
                    .content(snapshot))
            .andReturn()
            .getResponse();

    assertThat(response.getStatus()).isEqualTo(502);
    assertThat(response.getContentAsByteArray()).isEmpty();
    assertThat(output).doesNotContain("EngineException", "engine call failed");
  }
}
