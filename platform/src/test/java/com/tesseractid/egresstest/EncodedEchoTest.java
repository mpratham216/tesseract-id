package com.tesseractid.egresstest;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.catchThrowable;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Base64;
import java.util.HexFormat;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import java.util.function.IntPredicate;
import java.util.regex.Pattern;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;

/**
 * S2c, ADR-0008 rule 9: a base64, hex or percent-encoded copy of the sent token is refused. A
 * doubled backslash in a string literal here is one real backslash byte on the wire.
 */
class EncodedEchoTest extends EchoTestSupport {

  /**
   * Fake token68. The three tildes put a plus (URL-safe: a dash) into the base64 of the token at
   * every offset, so the two alphabets give different text. Tilde, slash and plus are what a
   * percent-encoder may change.
   */
  private static final String ENC = "fake~~~Token/AbC+123";

  private static final String OTHER = "dummy~~~Other/XyZ+789";
  private static final String BACKSLASH = "\\";

  /** Bytes around the token inside the encoded data; high bits set, so nothing assumes zeros. */
  private static final byte[] FILL = {(byte) 0xFF, (byte) 0xFF, (byte) 0xFF};

  private static String base64(String token, int offset, int tail, boolean urlSafe, boolean pad) {
    Base64.Encoder encoder = urlSafe ? Base64.getUrlEncoder() : Base64.getEncoder();
    byte[] data = concat(Arrays.copyOf(FILL, offset), utf8(token), Arrays.copyOf(FILL, tail));
    return (pad ? encoder : encoder.withoutPadding()).encodeToString(data);
  }

  private static String hex(String token, boolean upper) {
    HexFormat format = upper ? HexFormat.of().withUpperCase() : HexFormat.of();
    return format.formatHex(utf8(token));
  }

  private static String percent(String token, IntPredicate encoded, String format) {
    StringBuilder out = new StringBuilder();
    for (int i = 0; i < token.length(); i++) {
      char c = token.charAt(i);
      out.append(encoded.test(i) ? "%" + String.format(format, (int) c) : String.valueOf(c));
    }
    return out.toString();
  }

  private static IntPredicate reserved(String token) {
    return i -> "~/+".indexOf(token.charAt(i)) >= 0;
  }

  /** The six-byte JSON escape of one character. */
  private static String unicode(char c) {
    return BACKSLASH + "u" + String.format("%04x", (int) c);
  }

  /** Puts {@code encoded} at the very start and very end of the body, and inside JSON. */
  private static void places(Map<String, String> into, String name, String encoded) {
    into.put(name + " / whole body", encoded);
    into.put(name + " / start", encoded + " trailing text");
    into.put(name + " / end", "leading text " + encoded);
    into.put(name + " / JSON value", "{\"a\":\"" + encoded + "\"}");
  }

  private static Map<String, String> base64Bodies(String token) {
    Map<String, String> bodies = new LinkedHashMap<>();
    for (boolean urlSafe : List.of(false, true)) {
      for (boolean pad : List.of(true, false)) {
        for (int offset = 0; offset < 3; offset++) {
          for (int tail = 0; tail < 3; tail++) {
            places(
                bodies,
                "base64 url=%s pad=%s offset=%d tail=%d".formatted(urlSafe, pad, offset, tail),
                base64(token, offset, tail, urlSafe, pad));
          }
        }
      }
    }
    return bodies;
  }

  private static Map<String, String> hexBodies(String token) {
    Map<String, String> bodies = new LinkedHashMap<>();
    places(bodies, "hex lower", hex(token, false));
    places(bodies, "hex upper", hex(token, true));
    bodies.put("hex inside longer hex", "00ff" + hex(token, false) + "ff00");
    return bodies;
  }

  private static Map<String, String> percentBodies(String token) {
    Map<String, String> bodies = new LinkedHashMap<>();
    places(bodies, "percent fully, upper", percent(token, i -> true, "%02X"));
    places(bodies, "percent fully, lower", percent(token, i -> true, "%02x"));
    places(bodies, "percent reserved only, upper", percent(token, reserved(token), "%02X"));
    places(bodies, "percent reserved only, lower", percent(token, reserved(token), "%02x"));
    places(bodies, "percent every other", percent(token, i -> i % 2 == 0, "%02x"));
    places(bodies, "percent first only", percent(token, i -> i == 0, "%02X"));
    places(bodies, "percent last only", percent(token, i -> i == token.length() - 1, "%02X"));
    // any other percent sign is copied, and the pass goes on at the very next byte
    for (String junk : List.of("%", "%%", "%4", "%z", "%zz", "100% ")) {
      bodies.put("percent after " + junk, junk + percent(token, i -> true, "%02x"));
    }
    bodies.put("percent then a trailing percent", percent(token, i -> i == 0, "%02x") + "%");
    return bodies;
  }

  /** One encoding on top of another that rule 9's four views cover. */
  private static Map<String, String> combinedBodies(String token) {
    String standard = base64(token, 0, 0, false, true);
    assertThat(standard).contains("+");
    Map<String, String> bodies = new LinkedHashMap<>();

    // base64 in JSON: some encoders write plus as an escape
    places(bodies, "base64, plus as JSON escape", standard.replace("+", unicode('+')));
    places(
        bodies,
        "base64, one letter as JSON escape",
        standard.substring(0, 5) + unicode(standard.charAt(5)) + standard.substring(6));
    // 0xFF neighbours give slashes; no slash can come from token68 bytes alone
    String slashed = base64(token, 3, 3, false, true);
    assertThat(slashed).contains("/");
    places(bodies, "base64, slash as backslash-slash", slashed.replace("/", BACKSLASH + "/"));

    // percent-encoded base64 and hex
    places(bodies, "base64, percent-encoded plus", standard.replace("+", "%2B"));
    places(bodies, "base64, fully percent-encoded", percent(standard, i -> true, "%02x"));
    places(
        bodies, "hex, partly percent-encoded", percent(hex(token, false), i -> i % 3 == 0, "%02X"));

    // percent-encoded token inside a JSON-escaped string
    String encoded = percent(token, reserved(token), "%02X");
    places(bodies, "percent, % as JSON escape", encoded.replace("%", unicode('%')));
    places(
        bodies,
        "percent, hex digit as JSON escape",
        encoded.replace("%2F", "%" + unicode('2') + "F"));
    places(
        bodies,
        "percent beside backslash-slash",
        percent(token, i -> token.charAt(i) == '~', "%02x").replace("/", BACKSLASH + "/"));

    String lower = hex(token, false);
    places(bodies, "hex, one digit as JSON escape", unicode(lower.charAt(0)) + lower.substring(1));
    return bodies;
  }

  private void assertAllRefused(String kind, int status, Map<String, String> bodies)
      throws Exception {
    var target = target(kind);
    for (var body : bodies.entrySet()) {
      assertThat(body.getValue())
          .as("the verbatim scan misses it: " + body.getKey())
          .doesNotContain(ENC);
      byte[] bytes = utf8(body.getValue());
      target.stub().handle(exchange -> respond(exchange, status, Map.of(), bytes));

      assertThat(catchThrowable(() -> target.send(ENC))).as(body.getKey()).isNotNull();
      assertEcho(target, ENC);
    }
  }

  /** Guards the fixtures: at each offset the token's own base64 differs between the alphabets. */
  @Test
  void theFakeTokenTellsTheBase64AlphabetsApart() {
    for (int offset = 0; offset < 3; offset++) {
      assertThat(base64(ENC, offset, 0, false, false)).as("offset %d", offset).contains("+");
      assertThat(base64(ENC, offset, 0, true, false)).as("offset %d", offset).contains("-");
    }
  }

  @ParameterizedTest
  @CsvSource({"vendor,200", "vendor,401", "vendor,503", "vault,200", "vault,401", "vault,503"})
  void aBase64EchoIsRefused(String kind, int status) throws Exception {
    assertAllRefused(kind, status, base64Bodies(ENC));
  }

  @ParameterizedTest
  @CsvSource({"vendor,200", "vendor,401", "vendor,503", "vault,200", "vault,401", "vault,503"})
  void aHexEchoIsRefused(String kind, int status) throws Exception {
    assertAllRefused(kind, status, hexBodies(ENC));
  }

  @ParameterizedTest
  @CsvSource({"vendor,200", "vendor,401", "vendor,503", "vault,200", "vault,401", "vault,503"})
  void aPercentEncodedEchoIsRefused(String kind, int status) throws Exception {
    assertAllRefused(kind, status, percentBodies(ENC));
  }

  @ParameterizedTest
  @CsvSource({"vendor,200", "vendor,401", "vendor,503", "vault,200", "vault,401", "vault,503"})
  void anEncodingSeenOnlyThroughAnotherViewIsRefused(String kind, int status) throws Exception {
    assertAllRefused(kind, status, combinedBodies(ENC));
  }

  @ParameterizedTest
  @CsvSource({"vendor,200", "vendor,401", "vendor,503", "vault,200", "vault,401", "vault,503"})
  void anEncodedEchoSplitAcrossNetworkChunksIsRefused(String kind, int status) throws Exception {
    var target = target(kind);
    List<String> bodies =
        List.of(
            "a " + base64(ENC, 1, 0, false, true) + " z",
            "a " + base64(ENC, 2, 0, true, false) + " z",
            "a " + hex(ENC, false) + " z",
            "a " + hex(ENC, true) + " z",
            "a " + percent(ENC, i -> true, "%02x") + " z",
            "a " + percent(ENC, i -> true, "%02X").replace("%", unicode('%')) + " z");
    for (String body : bodies) {
      // 3 and 4 fall inside the first %XX or its escape; the others deeper in the copy
      for (int cut : List.of(3, 4, 11, body.length() - 5)) {
        byte[] head = utf8(body.substring(0, cut));
        byte[] tail = utf8(body.substring(cut));
        target.stub().handle(exchange -> respond(exchange, status, Map.of(), head, tail));

        assertThat(catchThrowable(() -> target.send(ENC))).as("%s @%d", body, cut).isNotNull();
        assertEcho(target, ENC);
      }
    }
  }

  private static Map<String, String> headerCopies(String token) {
    Map<String, String> copies = new LinkedHashMap<>();
    copies.put("hex lower", hex(token, false));
    copies.put("hex upper", hex(token, true));
    copies.put("base64", base64(token, 0, 0, false, true));
    copies.put("base64 url-safe, offset 1", base64(token, 1, 0, true, false));
    copies.put("percent fully", percent(token, i -> true, "%02x"));
    copies.put("percent reserved only", percent(token, reserved(token), "%02X"));
    copies.put("percent-encoded hex", percent(hex(token, false), i -> i == 0, "%02x"));
    return copies;
  }

  /** The request id and Retry-After are scanned raw and percent-decoded, before sanitising. */
  @ParameterizedTest
  @CsvSource({"vendor,200", "vendor,401", "vendor,503", "vault,200", "vault,401", "vault,503"})
  void anEncodedEchoInASurvivingHeaderIsRefused(String kind, int status) throws Exception {
    var target = target(kind);
    for (String header : List.of(REQUEST_ID, "Retry-After")) {
      for (var copy : headerCopies(ENC).entrySet()) {
        for (String value : List.of(copy.getValue(), "17 id-" + copy.getValue() + "; x")) {
          String what = header + " / " + copy.getKey() + " / " + value;
          target
              .stub()
              .handle(exchange -> respond(exchange, status, Map.of(header, value), utf8("{}")));

          assertThat(catchThrowable(() -> target.send(ENC))).as(what).isNotNull();
          assertEcho(target, ENC);
        }
      }
    }
  }

  @ParameterizedTest
  @MethodSource("kinds")
  void theSameEncodingsOfAnotherTokenPassUnchanged(String kind) throws Exception {
    var target = target(kind);
    Map<String, String> bodies = new LinkedHashMap<>();
    bodies.putAll(base64Bodies(OTHER));
    bodies.putAll(hexBodies(OTHER));
    bodies.putAll(percentBodies(OTHER));
    bodies.putAll(combinedBodies(OTHER));
    // shortened copies of the sent token
    String shortened = ENC.substring(0, ENC.length() - 2);
    bodies.put("shortened, base64", base64(shortened, 0, 0, false, true));
    bodies.put("shortened, hex", hex(shortened, false));
    bodies.put("shortened, percent", percent(shortened, i -> true, "%02x"));
    // percent decoding has no plus-to-space step and must not read past the end
    bodies.put("stray percents", "100% %% %4 %zz a+b %");
    bodies.put("only a percent", "%");

    for (var body : bodies.entrySet()) {
      assertPassesUnchanged(target, ENC, utf8(body.getValue()), body.getKey());
    }
  }

  @ParameterizedTest
  @MethodSource("kinds")
  void anotherTokensEncodingsInSurvivingHeadersKeepTheResponse(String kind) throws Exception {
    var target = target(kind);
    for (var copy : headerCopies(OTHER).entrySet()) {
      target
          .stub()
          .handle(exchange ->
              respond(
                  exchange,
                  429,
                  Map.of("Retry-After", "17", REQUEST_ID, copy.getValue()),
                  utf8("x")));

      var response = target.send(ENC);

      assertThat(response.status()).as(copy.getKey()).isEqualTo(429);
      assertThat(response.retryAfter()).as(copy.getKey()).contains("17");
    }
  }

  /** Controls that document the limit of the guard (ADR-0008 consequences). */
  @ParameterizedTest
  @MethodSource("kinds")
  void theDocumentedLimitsPassUnchanged(String kind) throws Exception {
    var target = target(kind);
    Map<String, String> copies = new LinkedHashMap<>();

    // mixed-case hex: one letter upper, the first or the last
    String lower = hex(ENC, false);
    var letters = Pattern.compile("[a-f]").matcher(lower).results().toList();
    for (var letter : List.of(letters.getFirst(), letters.getLast())) {
      copies.put(
          "mixed-case hex @" + letter.start(),
          lower.substring(0, letter.start())
              + letter.group().toUpperCase(Locale.ROOT)
              + lower.substring(letter.end()));
    }

    copies.put("double percent, slash only", ENC.replace("/", "%252F"));
    copies.put("double percent, every byte", percent(ENC, i -> true, "%02X").replace("%", "%25"));

    String standard = base64(ENC, 0, 0, false, true);
    int middle = standard.length() / 2;
    Map<String, String> breaks =
        Map.of(
            "LF",
            "\n",
            "CRLF",
            "\r\n",
            "escaped LF",
            BACKSLASH + "n",
            "escaped CRLF",
            BACKSLASH + "r" + BACKSLASH + "n");
    breaks.forEach((name, lineBreak) ->
        copies.put(
            "base64 with a line break, " + name,
            standard.substring(0, middle) + lineBreak + standard.substring(middle)));

    for (var copy : copies.entrySet()) {
      assertThat(copy.getValue()).as(copy.getKey()).doesNotContain(ENC);
      assertPassesUnchanged(
          target, ENC, utf8("{\"a\":\"" + copy.getValue() + "\"}"), copy.getKey());
    }
  }

  private static final String TOKEN68 =
      "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~+/";

  private static String randomEncoding(String token, Random random) {
    return switch (random.nextInt(3)) {
      case 0 ->
          base64(
              token,
              random.nextInt(3),
              random.nextInt(3),
              random.nextBoolean(),
              random.nextBoolean());
      case 1 -> hex(token, random.nextBoolean());
      default -> {
        StringBuilder out = new StringBuilder();
        // the first character is always encoded, so the verbatim scan cannot find the copy
        for (int i = 0; i < token.length(); i++) {
          int c = token.charAt(i);
          out.append(
              switch (i == 0 ? 1 + random.nextInt(2) : random.nextInt(3)) {
                case 0 -> String.valueOf((char) c);
                case 1 -> "%" + String.format("%02x", c);
                default -> "%" + String.format("%02X", c);
              });
        }
        yield out.toString();
      }
    };
  }

  private static final List<String> NOISE =
      List.of(
          "a", "0", "F", "+", "/", "=", "-", "_", " ", "{", "\"", "é", "% ", "%%", "%41", "\\n",
          "\\u0041", "\\ ");

  private static String noise(Random random) {
    StringBuilder out = new StringBuilder();
    for (int i = random.nextInt(20); i > 0; i--) {
      out.append(NOISE.get(random.nextInt(NOISE.size())));
    }
    return out.append(' ').toString();
  }

  /** Property: any covered encoding of any token68 is found; that of a near miss is not. */
  @ParameterizedTest
  @MethodSource("kinds")
  void anyCoveredEncodingOfAnyTokenIsRefused(String kind) throws Exception {
    var target = target(kind);
    List<String> missed = new ArrayList<>();
    for (int seed = 0; seed < 90; seed++) {
      Random random = new Random(seed);
      StringBuilder generated = new StringBuilder();
      int length = 12 + random.nextInt(50);
      for (int i = 0; i < length; i++) {
        generated.append(TOKEN68.charAt(random.nextInt(TOKEN68.length())));
      }
      String token = generated.append("=".repeat(random.nextInt(3))).toString();
      String before = noise(random);
      String after = " " + noise(random);

      byte[] body = utf8(before + randomEncoding(token, random) + after);
      target.stub().handle(exchange -> respond(exchange, 200, Map.of(), body));
      Throwable thrown = catchThrowable(() -> target.send(token));
      if (thrown == null || !thrown.toString().equals("EgressException[CREDENTIAL_ECHO]")) {
        missed.add("seed " + seed);
      }

      // control: one character in the middle of the token is changed
      int at = length / 2;
      char changed = token.charAt(at) == 'q' ? 'r' : 'q';
      String near = token.substring(0, at) + changed + token.substring(at + 1);
      assertPassesUnchanged(
          target, token, utf8(before + randomEncoding(near, random) + after), "control " + seed);
    }
    assertThat(missed).as("echoes that passed").isEmpty();
  }
}
