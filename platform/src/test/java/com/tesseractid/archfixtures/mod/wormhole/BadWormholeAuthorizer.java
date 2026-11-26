package com.tesseractid.archfixtures.mod.wormhole;

import com.tesseractid.archfixtures.mod.credentials.VendorAuthorizer;
import java.net.URI;
import org.springframework.http.HttpRequest;
import org.springframework.http.client.ClientHttpRequestExecution;
import org.springframework.http.client.ClientHttpResponse;

public class BadWormholeAuthorizer implements VendorAuthorizer {
  @Override
  public ClientHttpResponse intercept(
      HttpRequest request, byte[] body, ClientHttpRequestExecution execution) {
    return null;
  }

  @Override
  public URI origin() {
    return null;
  }
}
