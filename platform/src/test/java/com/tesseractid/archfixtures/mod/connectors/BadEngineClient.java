package com.tesseractid.archfixtures.mod.connectors;

/** A RestClient user outside the one allowed class (ADR-0010 point 8). */
public class BadEngineClient {
  Object use() {
    return org.springframework.web.client.RestClient.builder();
  }
}
