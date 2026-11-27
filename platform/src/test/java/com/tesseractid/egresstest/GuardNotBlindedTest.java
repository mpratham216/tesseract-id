package com.tesseractid.egresstest;

import static com.tesseractid.platform.egress.EgressException.Category.BODY_TOO_LARGE;
import static com.tesseractid.platform.egress.EgressException.Category.IO_ERROR;
import static com.tesseractid.platform.egress.EgressException.Category.TIMEOUT;
import static com.tesseractid.platform.egress.EgressException.Category.UNSUPPORTED_ENCODING;
import static org.assertj.core.api.Assertions.assertThat;

import com.tesseractid.platform.egress.EgressClients;
import com.tesseractid.platform.egress.EgressException;
import com.tesseractid.platform.egress.EgressResponse;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.concurrent.atomic.AtomicReference;
import javax.net.ServerSocketFactory;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;
import org.junit.jupiter.params.provider.ValueSource;

/** S2b: the guard cannot be blinded, and an unscanned response gives its category alone. */
class GuardNotBlindedTest extends EchoTestSupport {

  // --- content coding ---------------------------------------------------------

  @ParameterizedTest
  @MethodSource("kinds")
  void anyOtherContentEncodingIsRefusedAlone(String kind) throws Exception {
    var target = target(kind);
    List<List<String>> encodings =
        List.of(
            List.of("gzip"),
            List.of("deflate"),
            List.of("GZip"),
            List.of("br"),
            List.of("x-synthetic"),
            List.of("gzip, identity"),
            List.of("identity, gzip"),
            List.of("identity", "gzip"),
            List.of("gzip", "gzip"));

    for (List<String> values : encodings) {
      for (int status : List.of(200, 429)) {
        target
            .stub()
            .handle(exchange -> {
              values.forEach(v -> exchange.getResponseHeaders().add("Content-Encoding", v));
              respond(
                  exchange,
                  status,
                  Map.of(REQUEST_ID, SENT, "Retry-After", "17"),
                  utf8("echo " + SENT));
            });
        target.stub().received.clear();

        assertAlone(target, UNSUPPORTED_ENCODING, () -> target.send(SENT), SENT);
      }
    }
  }

  @ParameterizedTest
  @MethodSource("kinds")
  void egressAsksForIdentityOnly(String kind) throws Exception {
    var target = target(kind);
    var asked = new AtomicReference<List<String>>();
    target
        .stub()
        .handle(exchange -> {
          asked.set(exchange.getRequestHeaders().get("Accept-Encoding"));
          respond(exchange, 200, Map.of("Content-Encoding", "Identity"), utf8("{}"));
        });

    assertThat(target.send(SENT).body()).isEqualTo(utf8("{}"));
    assertThat(asked.get()).containsExactly("identity");
  }

  // --- the token must be where the guard reads it -----------------------------

  static List<Arguments> badAuthorizations() {
    return Arrays.stream(
            new String[][] {
              {},
              {"Bearer " + SENT, "Bearer " + SENT},
              {"Bearer " + SENT, "Bearer other-token"},
              {"Bearer " + SENT, "Basic c3ludGhldGlj"},
              {""},
              {"Bearer"},
              {"Bearer "},
              {"Basic c3ludGhldGlj"},
              {SENT},
              {"Token " + SENT},
              {"Bearer my!token"},
              {"Bearer two words"},
              {"Bearer " + SENT + ", Bearer other-token"},
              {"Bearer " + SENT + ",x"},
              {"Bearer =abc"},
              {"Bearer ab=cd"},
              {"Bearer ="},
              {"Bearer \"abc\""},
              {"Bearer  abc"},
              {"Bearer a%41"}
            })
        .map(values -> Arguments.of((Object) values))
        .toList();
  }

  @ParameterizedTest
  @MethodSource("badAuthorizations")
  void aVendorRequestWithoutExactlyOneBearerToken68IsNotSent(String[] values) throws Exception {
    var target = target("vendor");
    var stub = target.stub();
    var client =
        target
            .clients()
            .vendor(
                https(stub.port(), ""),
                (request, body, execution) -> {
                  request.getHeaders().remove("Authorization");
                  for (String value : values) {
                    request.getHeaders().add("Authorization", value);
                  }
                  return execution.execute(request, body);
                });

    assertRejected(() -> client.get(https(stub.port(), "/x")), SENT);

    assertThat(stub.received).isEmpty();
  }

  @ParameterizedTest
  @ValueSource(
      strings = {
        "",
        " ",
        "my!root",
        "two words",
        "abc,def",
        "=abc",
        "ab=cd",
        "=",
        "a%41",
        "\"abc\"",
        "tab\tbed"
      })
  void aVaultTokenThatIsNotToken68IsNotSent(String token) throws Exception {
    var target = target("vault");

    assertRejected(() -> target.send(token));

    assertThat(target.stub().received).isEmpty();
  }

  /** Control: the whole token68 alphabet, with padding, is sent. */
  @ParameterizedTest
  @MethodSource("kinds")
  void everyToken68CharacterIsAccepted(String kind) throws Exception {
    var target = target(kind);
    String token = "AZaz09-._~+/==";

    assertPassesUnchanged(target, token, utf8("{}"), "token68");

    var sent = target.stub().received.getFirst();
    assertThat(kind.equals("vendor") ? sent.authorization() : sent.vaultToken()).endsWith(token);
  }

  // --- the vendor request id --------------------------------------------------

  private static EgressResponse withRequestId(Target target, int status, String value) {
    target
        .stub()
        .handle(exchange -> respond(exchange, status, Map.of(REQUEST_ID, value), utf8("{}")));
    return target.send(SENT);
  }

  @ParameterizedTest
  @ValueSource(ints = {200, 401, 429, 503})
  void aCleanRequestIdIsReturnedOnEveryStatus(int status) throws Exception {
    var target = target("vendor");
    String uuid = "0F8fad5b-d9cb-469f-a165-70867728950e";

    assertThat(withRequestId(target, status, uuid).vendorRequestId()).contains(uuid);
  }

  @ParameterizedTest
  @MethodSource("kinds")
  void aResponseWithoutRequestIdHasNone(String kind) throws Exception {
    var target = target(kind);
    target
        .stub()
        .handle(exchange -> respond(exchange, 200, Map.of("x-synthetic-id", "abc"), utf8("{}")));

    assertThat(target.send(SENT).vendorRequestId()).isEmpty();
  }

  /** Dropped whole, never trimmed or truncated: [A-Za-z0-9-], 1 to 64 characters. */
  @ParameterizedTest
  @ValueSource(
      strings = {
        "",
        "a_b",
        "a.b",
        "a b",
        "a;b",
        "a/b",
        "a,b",
        "a\tb",
        "{abc}",
        "<script>",
        "user@example.invalid",
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
      })
  void aDirtyRequestIdIsDropped(String value) throws Exception {
    var target = target("vendor");

    var response = withRequestId(target, 200, value);

    assertThat(response.status()).isEqualTo(200);
    assertThat(response.vendorRequestId()).isEmpty();
  }

  @ParameterizedTest
  @ValueSource(ints = {1, 63, 64})
  void aRequestIdUpToSixtyFourCharactersIsKept(int length) throws Exception {
    var target = target("vendor");
    String id = "a".repeat(length);

    assertThat(withRequestId(target, 200, id).vendorRequestId()).contains(id);
  }

  /** Property: a returned id is exactly the header, and only if the whole header is clean. */
  @ParameterizedTest
  @ValueSource(longs = {1, 2})
  void onlyAWholeCleanRequestIdSurvives(long seed) throws Exception {
    var target = target("vendor");
    Random random = new Random(seed);
    // the first 13 characters are all clean
    String alphabet = "abcXYZ019----_.:;=+/!$%";
    for (int i = 0; i < 100; i++) {
      StringBuilder id = new StringBuilder("a");
      int usable = random.nextBoolean() ? 13 : alphabet.length();
      for (int n = random.nextInt(75); n > 0; n--) {
        id.append(alphabet.charAt(random.nextInt(usable)));
      }
      String value = id.append('z').toString();

      var result = withRequestId(target, 200, value).vendorRequestId();

      assertThat(result.orElse(null))
          .as("seed %d, value %s", seed, value)
          .isEqualTo(value.matches("[A-Za-z0-9-]{1,64}") ? value : null);
    }
  }

  @ParameterizedTest
  @ValueSource(ints = {200, 400})
  void aTokenEndpointRequestIdIsNeverReturned(int status) throws Exception {
    var target = target("vendor");
    var stub = target.stub();
    stub.handle(
        exchange -> respond(exchange, status, Map.of(REQUEST_ID, "clean-id-1"), utf8("{}")));

    var response =
        target.clients().tokenEndpoint(https(stub.port(), "/token")).post(Map.of("a", "b"));

    assertThat(response.status()).isEqualTo(status);
    assertThat(response.vendorRequestId()).isEmpty();
  }

  // --- trailers (a raw socket: HttpServer cannot send them) -------------------

  /** Answers one connection with exactly these bytes. */
  private int rawServer(boolean tls, String response) throws Exception {
    ServerSocketFactory factory =
        tls
            ? Stubs.serverTls(localhostKey).getServerSocketFactory()
            : ServerSocketFactory.getDefault();
    ServerSocket server =
        track(factory.createServerSocket(0, 1, InetAddress.getByName("localhost")));
    Thread thread =
        new Thread(() -> {
          try (Socket socket = server.accept()) {
            InputStream in = socket.getInputStream();
            StringBuilder head = new StringBuilder();
            for (int b = in.read(); b >= 0; b = in.read()) {
              head.append((char) b);
              if (head.toString().endsWith("\r\n\r\n")) {
                break;
              }
            }
            OutputStream out = socket.getOutputStream();
            out.write(response.getBytes(StandardCharsets.US_ASCII));
            out.flush();
            pause(500);
          } catch (IOException closed) {
            // the client may hang up first
          }
        });
    thread.setDaemon(true);
    thread.start();
    return server.getLocalPort();
  }

  private EgressResponse fromRawServer(String kind, String headers, String trailers)
      throws Exception {
    int port =
        rawServer(
            kind.equals("vendor"),
            "HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\nConnection: close\r\n"
                + headers
                + "\r\n2\r\n{}\r\n0\r\n"
                + trailers
                + "\r\n");
    EgressClients clients =
        egress(
            resolvingTo(PUBLIC),
            allow("localhost:" + port),
            "tesseract.vault.address=http://localhost:" + port);
    return kind.equals("vendor")
        ? clients.vendor(https(port, ""), bearer(SENT)).get(https(port, "/x"))
        : clients.vault().get("/v1/x", SENT);
  }

  /** Control: without trailers the raw server is a working vendor and Vault. */
  @ParameterizedTest
  @MethodSource("kinds")
  void theRawServerAnswersAChunkedResponse(String kind) throws Exception {
    var response = fromRawServer(kind, "request-id: header-id\r\n", "");

    assertThat(response.body()).isEqualTo(utf8("{}"));
    assertThat(response.vendorRequestId()).contains("header-id");
  }

  @ParameterizedTest
  @CsvSource({"vendor,false", "vendor,true", "vault,false", "vault,true"})
  void nothingFromATrailerComesOut(String kind, boolean withHeader) throws Exception {
    List<String> trailers =
        List.of(
            "request-id: trailer-id\r\nRetry-After: 99\r\n",
            "request-id: " + SENT + "\r\n",
            "x-synthetic: " + SENT + "\r\nRetry-After: " + SENT + "\r\n");
    for (String trailer : trailers) {
      EgressResponse response;
      try {
        response = fromRawServer(kind, withHeader ? "request-id: header-id\r\n" : "", trailer);
      } catch (EgressException refused) {
        // refusing a response with trailers is also fine: the exception carries nothing
        assertThat(refused.getCause()).isNull();
        assertThat(refused.getMessage()).isNull();
        continue;
      }
      assertThat(response.body()).isEqualTo(utf8("{}"));
      assertThat(response.retryAfter()).isEmpty();
      assertThat(response.vendorRequestId().orElse(null))
          .isEqualTo(withHeader ? "header-id" : null);
    }
  }

  // --- unscanned responses ----------------------------------------------------

  private static final int CAP = 32 * 1024 * 1024;

  /** Headers and a body that both echo: only a complete response may be judged by its content. */
  @ParameterizedTest
  @CsvSource({
    "vendor,200,cut",
    "vendor,429,cut",
    "vault,200,cut",
    "vault,429,cut",
    "vendor,200,too-large",
    "vendor,429,too-large",
    "vault,200,too-large",
    "vendor,200,slow",
    "vendor,429,slow",
    "vault,200,slow"
  })
  void anUnscannedResponseGivesItsCategoryAlone(String kind, int status, String failure)
      throws Exception {
    var target =
        failure.equals("slow")
            ? target(kind, "tesseract.egress.exchange-timeout=3s")
            : target(kind);
    target
        .stub()
        .handle(exchange -> {
          exchange.getResponseHeaders().add(REQUEST_ID, SENT);
          exchange.getResponseHeaders().add("Retry-After", SENT);
          exchange.sendResponseHeaders(status, failure.equals("cut") ? 1000 : 0);
          OutputStream out = exchange.getResponseBody();
          out.write(utf8("echo " + SENT + " "));
          out.flush();
          if (failure.equals("too-large")) {
            byte[] block = new byte[64 * 1024];
            Arrays.fill(block, (byte) 'a');
            for (int left = CAP + 1; left > 0; left -= block.length) {
              out.write(block, 0, Math.min(left, block.length));
            }
          } else if (failure.equals("slow")) {
            for (int i = 0; i < 300; i++) {
              pause(100);
              out.write('a');
              out.flush();
            }
          }
          exchange.close();
        });
    EgressException.Category expected =
        switch (failure) {
          case "cut" -> IO_ERROR;
          case "too-large" -> BODY_TOO_LARGE;
          default -> TIMEOUT;
        };

    assertAlone(target, expected, () -> target.send(SENT), SENT);
  }
}
