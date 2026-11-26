package com.tesseractid.archfixtures.mod.egress;

import java.io.IOException;
import java.net.Socket;
import java.net.URL;
import java.net.http.HttpClient;
import org.springframework.http.HttpRequest;
import org.springframework.http.client.ClientHttpRequestExecution;
import org.springframework.http.client.ClientHttpRequestInterceptor;
import org.springframework.http.client.ClientHttpResponse;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.web.client.RestClient;

/** Allowed: all HTTP machinery lives in egress. */
class GoodTransport implements ClientHttpRequestExecution {
  Object build(URL url) throws IOException {
    url.openConnection();
    new Socket().close();
    var factory = new JdkClientHttpRequestFactory(HttpClient.newHttpClient());
    return RestClient.builder().requestFactory(factory).build();
  }

  Object run(ClientHttpRequestInterceptor interceptor, HttpRequest request) throws IOException {
    return interceptor.intercept(request, new byte[0], this);
  }

  @Override
  public ClientHttpResponse execute(HttpRequest request, byte[] body) {
    return null;
  }
}
