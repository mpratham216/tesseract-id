package com.tesseractid.archfixtures.mod.egress;

import org.springframework.web.client.RestClient;

public class BadApiReturnsRestClient {
  public RestClient client() {
    return null;
  }
}
