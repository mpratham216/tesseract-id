package com.tesseractid.archfixtures.mod.credentials;

import java.net.URI;
import org.springframework.http.client.ClientHttpRequestInterceptor;

public interface VendorAuthorizer extends ClientHttpRequestInterceptor {
  URI origin();
}
