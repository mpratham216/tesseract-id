package com.tesseractid.archfixtures.mod.verification;

/** The one class the carve-out allows to take a RestClient.Builder (ADR-0010 point 8). */
public class HttpEngineClient {
  private final org.springframework.web.client.RestClient client;

  HttpEngineClient(org.springframework.web.client.RestClient.Builder builder) {
    this.client = builder.baseUrl("http://engine.invalid").build();
  }

  Object client() {
    return client;
  }
}
