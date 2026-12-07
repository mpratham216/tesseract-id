package com.tesseractid.platform.verification;

import java.io.IOException;
import java.net.Proxy;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.http.client.ClientHttpRequestFactoryBuilder;
import org.springframework.context.annotation.Bean;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.client.ClientHttpResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

/** The only class outside {@code egress} that may hold an HTTP client (ADR-0010 point 8). */
@Component
class HttpEngineClient implements EngineClient {

  private static final int RESPONSE_CAP = 64 * 1024;

  private final RestClient client;

  HttpEngineClient(RestClient.Builder builder, @Value("${tesseract.engine.url}") String url) {
    this.client = builder.baseUrl(url).build();
  }

  /**
   * The factory behind Boot's builder, which only this channel uses. Simple means HTTP/1.1 (the JDK
   * client offers an h2c upgrade and adds headers); no proxy, whatever the JVM is configured with.
   */
  @Bean
  static ClientHttpRequestFactoryBuilder<?> engineRequestFactory() {
    return ClientHttpRequestFactoryBuilder.simple()
        .withCustomizer(factory -> factory.setProxy(Proxy.NO_PROXY));
  }

  @Override
  public byte[] verify(byte[] snapshot) {
    try {
      return client
          .post()
          .uri("/verify")
          .contentType(MediaType.APPLICATION_JSON)
          .accept(MediaType.APPLICATION_JSON)
          .body(snapshot)
          .exchange((request, response) -> read(response));
    } catch (RestClientException | IllegalArgumentException failure) {
      // IllegalArgumentException: an unparsable Content-Type, quoted in its message
      throw new EngineException("engine call failed");
    }
  }

  private static byte[] read(ClientHttpResponse response) throws IOException {
    if (!response.getStatusCode().isSameCodeAs(HttpStatus.OK)
        || !MediaType.APPLICATION_JSON.equalsTypeAndSubtype(
            response.getHeaders().getContentType())) {
      throw new EngineException("engine answered with an unexpected status or type");
    }
    byte[] body = response.getBody().readNBytes(RESPONSE_CAP + 1);
    if (body.length > RESPONSE_CAP) {
      throw new EngineException("engine answer too large");
    }
    return body;
  }
}
