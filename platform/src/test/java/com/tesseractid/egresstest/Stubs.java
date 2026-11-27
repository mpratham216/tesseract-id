package com.tesseractid.egresstest;

import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpHandler;
import com.sun.net.httpserver.HttpServer;
import com.sun.net.httpserver.HttpsConfigurator;
import com.sun.net.httpserver.HttpsServer;
import java.io.IOException;
import java.io.InputStream;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.KeyStore;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import javax.net.ssl.KeyManagerFactory;
import javax.net.ssl.SSLContext;
import javax.net.ssl.TrustManagerFactory;

/** Local stub servers. TLS keys are generated per run with the JDK's keytool, never committed. */
final class Stubs {

  private Stubs() {}

  private static final char[] PASS = "synthetic-test-only".toCharArray();

  record Received(
      String method,
      String rawUri,
      String authorization,
      String vaultToken,
      String contentType,
      String body) {}

  /** A recording HTTP(S) server bound to whatever "localhost" resolves to first. */
  static final class Server implements AutoCloseable {
    final List<Received> received = new CopyOnWriteArrayList<>();
    private final HttpServer server;
    private final ExecutorService executor = Executors.newCachedThreadPool();
    private volatile HttpHandler handler = exchange -> reply(exchange, 200, "ok");

    private Server(HttpServer server) {
      this.server = server;
      server.setExecutor(executor);
      server.createContext(
          "/",
          exchange -> {
            var headers = exchange.getRequestHeaders();
            received.add(
                new Received(
                    exchange.getRequestMethod(),
                    exchange.getRequestURI().toString(),
                    headers.getFirst("Authorization"),
                    headers.getFirst("X-Vault-Token"),
                    headers.getFirst("Content-Type"),
                    new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8)));
            handler.handle(exchange);
          });
      server.start();
    }

    static Server http() throws IOException {
      return new Server(HttpServer.create(loopback(), 0));
    }

    static Server https(SSLContext tls) throws IOException {
      HttpsServer https = HttpsServer.create(loopback(), 0);
      https.setHttpsConfigurator(new HttpsConfigurator(tls));
      return new Server(https);
    }

    void handle(HttpHandler h) {
      handler = h;
    }

    int port() {
      return server.getAddress().getPort();
    }

    @Override
    public void close() {
      server.stop(0);
      executor.shutdownNow();
    }
  }

  /** Counts raw TCP connections: proves "rejected before connecting". */
  static final class Tripwire implements AutoCloseable {
    private final AtomicInteger connections = new AtomicInteger();
    private final ServerSocket socket;

    Tripwire() throws IOException {
      this(InetAddress.getByName("localhost"));
    }

    Tripwire(InetAddress address) throws IOException {
      socket = new ServerSocket(0, 50, address);
      Thread thread =
          new Thread(() -> {
            while (!socket.isClosed()) {
              try (Socket accepted = socket.accept()) {
                connections.incrementAndGet();
              } catch (IOException closed) {
                return;
              }
            }
          });
      thread.setDaemon(true);
      thread.start();
    }

    int port() {
      return socket.getLocalPort();
    }

    /** Gives the accept thread time to count a connection that was just made. */
    int settledConnections() throws InterruptedException {
      Thread.sleep(150);
      return connections.get();
    }

    @Override
    public void close() throws IOException {
      socket.close();
    }
  }

  private static InetSocketAddress loopback() throws IOException {
    return new InetSocketAddress(InetAddress.getByName("localhost"), 0);
  }

  static void reply(HttpExchange exchange, int status, String body) throws IOException {
    byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
    exchange.sendResponseHeaders(status, bytes.length == 0 ? -1 : bytes.length);
    exchange.getResponseBody().write(bytes);
    exchange.close();
  }

  /** A self-signed key pair whose only subject alternative name is {@code dns}. */
  static KeyStore keyPair(Path dir, String dns) throws Exception {
    Path file = dir.resolve(dns + ".p12");
    Path keytool = Path.of(System.getProperty("java.home"), "bin", "keytool");
    Process process =
        new ProcessBuilder(
                keytool.toString(),
                "-genkeypair",
                "-keyalg",
                "EC",
                "-groupname",
                "secp256r1",
                "-alias",
                "stub",
                "-dname",
                "CN=" + dns,
                "-ext",
                "SAN=dns:" + dns,
                "-validity",
                "2",
                "-storetype",
                "PKCS12",
                "-keystore",
                file.toString(),
                "-storepass",
                new String(PASS))
            .redirectErrorStream(true)
            .start();
    String output = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
    if (process.waitFor() != 0) {
      throw new IllegalStateException("keytool failed: " + output);
    }
    KeyStore store = KeyStore.getInstance("PKCS12");
    try (InputStream in = Files.newInputStream(file)) {
      store.load(in, PASS);
    }
    return store;
  }

  static SSLContext serverTls(KeyStore keyPair) throws Exception {
    KeyManagerFactory keys = KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm());
    keys.init(keyPair, PASS);
    SSLContext context = SSLContext.getInstance("TLS");
    context.init(keys.getKeyManagers(), null, null);
    return context;
  }

  static SSLContext clientTrusting(KeyStore... keyPairs) throws Exception {
    KeyStore trust = KeyStore.getInstance("PKCS12");
    trust.load(null, null);
    for (int i = 0; i < keyPairs.length; i++) {
      trust.setCertificateEntry("stub" + i, keyPairs[i].getCertificate("stub"));
    }
    TrustManagerFactory factory =
        TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());
    factory.init(trust);
    SSLContext context = SSLContext.getInstance("TLS");
    context.init(null, factory.getTrustManagers(), null);
    return context;
  }
}
