package com.tesseractid.platform.verification;

import static org.assertj.core.api.Assertions.assertThat;

import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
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

/** What really goes on the wire with Boot's builder and application.yml; no mock transport. */
@SpringBootTest(classes = HttpEngineClient.class)
@ImportAutoConfiguration({
  HttpClientAutoConfiguration.class,
  ImperativeHttpClientAutoConfiguration.class,
  RestClientAutoConfiguration.class
})
class HttpEngineClientWireTest {

  private static final List<String> HEADERS = new ArrayList<>();
  private static final HttpServer ENGINE = start();

  private static HttpServer start() {
    try {
      HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
      server.createContext(
          "/verify",
          exchange -> {
            exchange
                .getRequestHeaders()
                .keySet()
                .forEach(name -> HEADERS.add(name.toLowerCase(Locale.ROOT)));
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
  void sendsTheBodyOverPlainHttp11WithNoExtraHeaders() {
    byte[] snapshot = {'{', '}'};

    assertThat(client.verify(snapshot)).isEqualTo(snapshot);
    // host, user-agent and connection are added by the JDK transport itself
    assertThat(HEADERS)
        .isSubsetOf("content-type", "accept", "content-length", "host", "user-agent", "connection");
  }
}
