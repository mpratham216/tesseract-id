package com.tesseractid.archfixtures.mod.connectors;

public class BadRestTemplate {
  Object use() throws Exception {
    return new org.springframework.web.client.RestTemplate();
  }
}
