package com.tesseractid.egresstest;

import static com.tesseractid.platform.egress.EgressException.Category.UNSUPPORTED_ENCODING;
import static org.assertj.core.api.Assertions.assertThat;

import java.nio.charset.Charset;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Named;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;

/** S2b, ADR-0008 rule 10: a 2xx body is strict UTF-8 without a raw NUL byte. */
class Utf8BodyTest extends EchoTestSupport {

  private static final byte[] BOM = hex("efbbbf");

  private static byte[] hex(String digits) {
    return HexFormat.of().parseHex(digits);
  }

  /** The token in JSON with its E replaced by the given (overlong) bytes. */
  private static byte[] overlong(String bytesForE) {
    int e = SENT.indexOf('E');
    return concat(
        utf8("{\"a\":\"" + SENT.substring(0, e)),
        hex(bytesForE),
        utf8(SENT.substring(e + 1) + "\"}"));
  }

  /** {@code before} + the bytes + {@code after}. */
  private static byte[] around(String before, String bytes, String after) {
    return concat(utf8(before), hex(bytes), utf8(after));
  }

  static List<Arguments> refusedBodies() {
    List<Named<byte[]>> bodies = new ArrayList<>();
    String json = "{\"a\":\"" + SENT + "\"}";
    for (String name : List.of("UTF-16LE", "UTF-16BE", "UTF-32LE", "UTF-32BE")) {
      Charset charset = Charset.forName(name);
      bodies.add(Named.of(name, json.getBytes(charset)));
      bodies.add(
          Named.of(name + " with BOM", (Character.toString(0xFEFF) + json).getBytes(charset)));
    }
    bodies.add(Named.of("overlong 2-byte", overlong("c185")));
    bodies.add(Named.of("overlong 3-byte", overlong("e08185")));
    bodies.add(Named.of("overlong 4-byte", overlong("f0808185")));
    bodies.add(Named.of("overlong NUL", around("{\"a\":\"", "c080", "\"}")));
    bodies.add(Named.of("raw NUL", around("{\"a\":\"x", "00", "\"}")));
    bodies.add(Named.of("only a NUL", hex("00")));
    bodies.add(Named.of("NUL after the JSON", around("{}", "00", "")));
    bodies.add(Named.of("encoded surrogate", around("{\"a\":\"", "eda080", "\"}")));
    bodies.add(Named.of("above U+10FFFF", around("{\"a\":\"", "f4908080", "\"}")));
    bodies.add(Named.of("cut sequence at the end", around("{\"a\":\"", "e282", "")));
    bodies.add(Named.of("cut sequence in the middle", around("", "e282", "{}")));
    bodies.add(Named.of("lone continuation byte", around("{}", "80", "")));
    bodies.add(Named.of("byte FF", around("{}", "ff", "")));
    bodies.add(Named.of("Latin-1", "{\"a\":\"é\"}".getBytes(StandardCharsets.ISO_8859_1)));
    List<Arguments> result = new ArrayList<>();
    for (String kind : kinds()) {
      bodies.forEach(body -> result.add(Arguments.of(kind, body)));
    }
    return result;
  }

  @ParameterizedTest(name = "{0}: {1}")
  @MethodSource("refusedBodies")
  void aSuccessBodyThatIsNotStrictUtf8IsRefused(String kind, byte[] body) throws Exception {
    var target = target(kind);
    // a charset in Content-Type is ignored: only the bytes count
    target
        .stub()
        .handle(exchange ->
            respond(
                exchange,
                200,
                Map.of("Content-Type", "application/json; charset=utf-16", REQUEST_ID, "abc-123"),
                body));

    assertAlone(target, UNSUPPORTED_ENCODING, () -> target.send(SENT), SENT, "abc-123");
  }

  @ParameterizedTest
  @MethodSource("kinds")
  void anyOtherSuccessStatusIsCheckedToo(String kind) throws Exception {
    var target = target(kind);
    target.stub().handle(exchange -> respond(exchange, 201, Map.of(), hex("ff")));

    assertAlone(target, UNSUPPORTED_ENCODING, () -> target.send(SENT), SENT);
  }

  @ParameterizedTest
  @MethodSource("kinds")
  void anEchoWinsOverAnInvalidByte(String kind) throws Exception {
    var target = target(kind);
    for (byte[] body :
        List.of(
            concat(hex("ff"), utf8(SENT)),
            concat(utf8(SENT), hex("00")),
            concat(utf8(SENT), hex("e282")),
            concat(BOM, utf8(SENT)),
            concat(hex("ff"), utf8(SENT.replace("/", "\\/"))))) {
      target.stub().handle(exchange -> respond(exchange, 200, Map.of(), body));

      assertEcho(target, SENT);
    }
  }

  private static final byte[] LATIN_1_PAGE =
      "<html><body>Dépassé: réessayez</body></html>".getBytes(StandardCharsets.ISO_8859_1);

  @ParameterizedTest
  @CsvSource({
    "vendor,302", "vendor,404", "vendor,429", "vendor,503",
    "vault,302", "vault,404", "vault,429", "vault,503"
  })
  void aLatin1ErrorPageKeepsStatusAndRetryAfter(String kind, int status) throws Exception {
    var target = target(kind);
    target
        .stub()
        .handle(exchange -> respond(exchange, status, Map.of("Retry-After", "17"), LATIN_1_PAGE));

    var response = target.send(SENT);

    assertThat(response.status()).isEqualTo(status);
    assertThat(response.retryAfter()).contains("17");
    assertThat(response.body()).isEmpty();
  }

  @ParameterizedTest
  @CsvSource({
    "vendor,302", "vendor,404", "vendor,429", "vendor,503",
    "vault,302", "vault,404", "vault,429", "vault,503"
  })
  void aLatin1ErrorPageWithTheTokenIsAnEcho(String kind, int status) throws Exception {
    var target = target(kind);
    target
        .stub()
        .handle(exchange ->
            respond(
                exchange,
                status,
                Map.of("Retry-After", "17"),
                concat(LATIN_1_PAGE, utf8(SENT), LATIN_1_PAGE)));

    assertEcho(target, SENT);
  }

  @ParameterizedTest
  @MethodSource("kinds")
  void strictUtf8PassesUnchanged(String kind) throws Exception {
    var target = target(kind);
    // 2-, 3- and 4-byte characters, and the code points next to the forbidden ranges
    StringBuilder text = new StringBuilder("é ß 中 € ");
    for (int codePoint : new int[] {0x1F600, 0x10FFFF, 0xD7FF, 0xE000, 0xFFFD}) {
      text.appendCodePoint(codePoint);
    }

    assertPassesUnchanged(target, SENT, concat(BOM, utf8("{}")), "UTF-8 BOM stays");
    assertPassesUnchanged(target, SENT, utf8("{\"a\":\"" + text + "\"}"), "multi-byte");
    assertPassesUnchanged(target, SENT, utf8("{\"a\":\"\\u0000\"}"), "escaped NUL");
    assertPassesUnchanged(target, SENT, new byte[0], "empty body");
  }

  @ParameterizedTest
  @CsvSource({"vendor,utf-16", "vendor,iso-8859-1", "vault,utf-16", "vault,iso-8859-1"})
  void aCharsetInContentTypeIsIgnored(String kind, String charset) throws Exception {
    var target = target(kind);
    byte[] body = utf8("{\"a\":\"é 中\"}");
    target
        .stub()
        .handle(exchange ->
            respond(
                exchange,
                200,
                Map.of("Content-Type", "application/json; charset=" + charset),
                body));

    assertThat(target.send(SENT).body()).isEqualTo(body);
  }
}
