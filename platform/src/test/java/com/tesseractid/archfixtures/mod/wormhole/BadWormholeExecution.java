package com.tesseractid.archfixtures.mod.wormhole;

import org.springframework.http.HttpRequest;
import org.springframework.http.client.ClientHttpRequestExecution;
import org.springframework.http.client.ClientHttpResponse;

public class BadWormholeExecution implements ClientHttpRequestExecution {
  @Override
  public ClientHttpResponse execute(HttpRequest request, byte[] body) {
    return null;
  }
}
