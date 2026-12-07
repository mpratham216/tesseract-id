package com.tesseractid.platform.verification;

import static org.assertj.core.api.Assertions.assertThat;

import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.Proxy;
import java.net.ProxySelector;
import java.net.SocketAddress;
import java.net.URI;
import java.util.List;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.autoconfigure.ImportAutoConfiguration;
import org.springframework.boot.http.client.autoconfigure.HttpClientAutoConfiguration;
import org.springframework.boot.http.client.autoconfigure.imperative.ImperativeHttpClientAutoConfiguration;
import org.springframework.boot.restclient.autoconfigure.RestClientAutoConfiguration;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

/** Snapshot bytes never go through a proxy the JVM is configured with. */
@SpringBootTest(classes = HttpEngineClient.class)
@ImportAutoConfiguration({
  HttpClientAutoConfiguration.class,
  ImperativeHttpClientAutoConfiguration.class,
  RestClientAutoConfiguration.class
})
class HttpEngineClientProxyTest {

  private static final HttpServer ENGINE = start();

  private static HttpServer start() {
    try {
      HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
      server.createContext(
          "/verify",
          exchange -> {
            byte[] body = exchange.getRequestBody().readAllBytes();
            exchange.getResponseHeaders().set("Content-Type", "application/json");
            exchange.sendResponseHeaders(200, body.length);
            exchange.getResponseBody().write(body);
            exchange.close();
          });
      server.start();
      return server;
    } catch (IOException e) {
      throw new AssertionError(e);
    }
  }

  @DynamicPropertySource
  static void engineUrl(DynamicPropertyRegistry registry) {
    registry.add("tesseract.engine.url", () -> "http://127.0.0.1:" + ENGINE.getAddress().getPort());
  }

  @AfterAll
  static void stop() {
    ENGINE.stop(0);
  }

  @Autowired EngineClient client;

  @Test
  void ignoresTheJvmProxySelector() {
    ProxySelector before = ProxySelector.getDefault();
    // port 1: nothing listens, so a client that asks the selector fails
    ProxySelector.setDefault(
        new ProxySelector() {
          @Override
          public List<Proxy> select(URI uri) {
            return List.of(new Proxy(Proxy.Type.HTTP, new InetSocketAddress("127.0.0.1", 1)));
          }

          @Override
          public void connectFailed(URI uri, SocketAddress address, IOException failure) {}
        });
    try {
      byte[] snapshot = {'{', '}'};
      assertThat(client.verify(snapshot)).isEqualTo(snapshot);
    } finally {
      ProxySelector.setDefault(before);
    }
  }
}
