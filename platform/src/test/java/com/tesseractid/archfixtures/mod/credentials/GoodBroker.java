package com.tesseractid.archfixtures.mod.credentials;

import com.tesseractid.archfixtures.mod.egress.EgressClients;
import java.net.URI;
import org.springframework.http.HttpRequest;
import org.springframework.http.client.ClientHttpRequestExecution;
import org.springframework.http.client.ClientHttpRequestInterceptor;
import org.springframework.http.client.ClientHttpResponse;

/** Allowed: credentials calls tokenEndpoint and vault, and implements the SPI types. */
public class GoodBroker {
  public VendorAuthorizer authorizer(EgressClients clients) {
    clients.tokenEndpoint();
    clients.vault();
    clients.vaultWrite();
    ClientHttpRequestInterceptor spi = (request, body, next) -> next.execute(request, body);
    return new Authorizer(spi.getClass().getName());
  }

  static final class Authorizer implements VendorAuthorizer {
    private final String name;

    Authorizer(String name) {
      this.name = name;
    }

    @Override
    public ClientHttpResponse intercept(
        HttpRequest request, byte[] body, ClientHttpRequestExecution execution) {
      return null;
    }

    @Override
    public URI origin() {
      return URI.create(name);
    }
  }
}
