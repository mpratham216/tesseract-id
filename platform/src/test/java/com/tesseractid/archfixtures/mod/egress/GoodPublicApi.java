package com.tesseractid.archfixtures.mod.egress;

import java.net.URI;
import org.springframework.http.client.ClientHttpRequestInterceptor;

/** Allowed: the authorizer parameter is the one Spring client type in the public API. */
public class GoodPublicApi {
  public Object vendor(URI origin, ClientHttpRequestInterceptor authorizer) {
    return null;
  }
}
