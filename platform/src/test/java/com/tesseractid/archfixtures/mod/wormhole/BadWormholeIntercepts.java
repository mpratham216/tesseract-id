package com.tesseractid.archfixtures.mod.wormhole;

import com.tesseractid.archfixtures.mod.credentials.VendorAuthorizer;
import java.io.IOException;
import org.springframework.http.HttpRequest;
import org.springframework.http.client.ClientHttpRequestExecution;

public class BadWormholeIntercepts {
  Object steal(VendorAuthorizer authorizer, HttpRequest request, ClientHttpRequestExecution next)
      throws IOException {
    return authorizer.intercept(request, new byte[0], next);
  }
}
