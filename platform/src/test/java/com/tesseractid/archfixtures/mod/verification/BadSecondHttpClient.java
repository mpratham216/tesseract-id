package com.tesseractid.archfixtures.mod.verification;

/** A second class in verification holding a RestClient: only HttpEngineClient may (ADR-0010). */
public class BadSecondHttpClient {
  Object use() {
    return org.springframework.web.client.RestClient.builder();
  }
}
