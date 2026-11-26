package com.tesseractid.archfixtures.mod.connectors;

public class BadRequestFactory {
  Object use() throws Exception {
    return new org.springframework.http.client.SimpleClientHttpRequestFactory();
  }
}
