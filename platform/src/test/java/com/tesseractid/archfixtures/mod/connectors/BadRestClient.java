package com.tesseractid.archfixtures.mod.connectors;

public class BadRestClient {
  Object use() throws Exception {
    return org.springframework.web.client.RestClient.builder();
  }
}
