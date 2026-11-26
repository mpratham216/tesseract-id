package com.tesseractid.egresstest;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.catchThrowable;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.function.IntPredicate;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;

/**
 * S2b, ADR-0008 rule 9: a once-JSON-escaped copy of the sent token is refused. A doubled backslash
 * in a string literal here is one real backslash byte on the wire.
 */
class JsonEscapedEchoTest extends EchoTestSupport {

  private static final String OTHER = "other-token/XyZE789";
  private static final String BACKSLASH = "\\";

  /** The six-byte escape of one character: backslash, u, four hex digits. */
  private static String unicode(char c, String format) {
    return BACKSLASH + "u" + String.format(format, (int) c);
  }

  /** Every character for which {@code escaped} says so is written as an escape. */
  private static String escape(String token, IntPredicate escaped, String format) {
    StringBuilder out = new StringBuilder();
    for (int i = 0; i < token.length(); i++) {
      char c = token.charAt(i);
      out.append(escaped.test(i) ? unicode(c, format) : String.valueOf(c));
    }
    return out.toString();
  }

  private static String mixedCaseHex(String token) {
    StringBuilder out = new StringBuilder();
    for (char c : token.toCharArray()) {
      String hex = String.format("%04x", (int) c);
      out.append(BACKSLASH)
          .append('u')
          .append(hex, 0, 3)
          .append(Character.toUpperCase(hex.charAt(3)));
    }
    return out.toString();
  }

  /** The escaped spellings of {@code token}, each of which a JSON parser would read as it. */
  private static Map<String, String> spellings(String token) {
    Map<String, String> result = new LinkedHashMap<>();
    result.put("fully, lower-case hex", escape(token, i -> true, "%04x"));
    result.put("fully, upper-case hex", escape(token, i -> true, "%04X"));
    result.put("mixed-case hex", mixedCaseHex(token));
    result.put("partly", escape(token, i -> i % 2 == 0, "%04x"));
    result.put("first character", escape(token, i -> i == 0, "%04x"));
    result.put("one middle character", escape(token, i -> i == 7, "%04x"));
    result.put("last character", escape(token, i -> i == token.length() - 1, "%04x"));
    result.put("slash", token.replace("/", BACKSLASH + "/"));
    return result;
  }

  /** Bodies around one escaped copy: valid JSON or not, no parser may be needed. */
  private static Map<String, String> contexts(String copy) {
    Map<String, String> result = new LinkedHashMap<>();
    result.put("value", "{\"a\":\"" + copy + "\"}");
    result.put("object key", "{\"" + copy + "\":1}");
    result.put("truncated JSON", "{\"a\":[{\"b\":\"" + copy);
    result.put("plain text", "error: " + copy + " rejected");
    result.put("after an unknown escape", "\\x" + copy);
    result.put("after a malformed u escape", "\\u00" + copy);
    result.put("after a lone backslash and a space", "\\ " + copy);
    result.put("after a surrogate pair", "{\"a\":\"\\uD83D\\uDE00" + copy + "\"}");
    result.put("after every other escape", "\\\"\\\\\\/\\b\\f\\n\\r\\t " + copy);
    return result;
  }

  @ParameterizedTest
  @CsvSource({"vendor,200", "vendor,401", "vendor,503", "vault,200", "vault,401", "vault,503"})
  void anEscapedEchoIsRefused(String kind, int status) throws Exception {
    var target = target(kind);
    for (var spelling : spellings(SENT).entrySet()) {
      for (var body : contexts(spelling.getValue()).entrySet()) {
        String what = spelling.getKey() + " / " + body.getKey();
        assertThat(body.getValue())
            .as("the raw scan alone misses it: " + what)
            .doesNotContain(SENT);
        byte[] bytes = utf8(body.getValue());
        target.stub().handle(exchange -> respond(exchange, status, Map.of(), bytes));

        assertThat(catchThrowable(() -> target.send(SENT))).as(what).isNotNull();
        assertEcho(target, SENT);
      }
    }
  }

  @ParameterizedTest
  @CsvSource({"vendor,200", "vendor,401", "vendor,503", "vault,200", "vault,401", "vault,503"})
  void anEscapeSplitAcrossNetworkChunksIsRefused(String kind, int status) throws Exception {
    var target = target(kind);
    String body = "{\"a\":\"" + escape(SENT, i -> true, "%04x") + "\"}";
    // inside an escape: after the backslash, after the u, between hex digits
    for (int cut : List.of(7, 8, 10, 40)) {
      byte[] head = utf8(body.substring(0, cut));
      byte[] tail = utf8(body.substring(cut));
      target.stub().handle(exchange -> respond(exchange, status, Map.of(), head, tail));

      assertEcho(target, SENT);
    }
  }

  /** Only the raw scan finds this one: undoing escapes turns backslash-n into a newline. */
  @ParameterizedTest
  @MethodSource("kinds")
  void theRawBytesAreScannedAsWellAsTheUnescapedCopy(String kind) throws Exception {
    var target = target(kind);
    target
        .stub()
        .handle(exchange ->
            respond(exchange, 200, Map.of(), utf8("plain text " + BACKSLASH + "nABC text")));

    assertEcho(target, "nABC");
  }

  @ParameterizedTest
  @MethodSource("kinds")
  void escapesThatDoNotSpellTheSentTokenPassUnchanged(String kind) throws Exception {
    var target = target(kind);
    Map<String, String> bodies = new LinkedHashMap<>();
    spellings(OTHER)
        .forEach((name, copy) -> bodies.put("another token, " + name, "{\"a\":\"" + copy + "\"}"));
    bodies.put(
        "every escape form",
        "{\"a\":\"\\\"\\\\\\/\\b\\f\\n\\r\\t\\u0041\\u00e9\\u00E9\\uD83D\\uDE00\"}");
    // U+0141 must not be cast to the byte 0x41, which is the A of the token
    bodies.put("A written as U+0141", SENT.replace("A", BACKSLASH + "u0141"));
    bodies.put("a full-width A, low byte 21", SENT.replace("A", BACKSLASH + "uFF21"));
    bodies.put("U+FF41, low byte 41", SENT.replace("A", BACKSLASH + "uFF41"));
    bodies.put("a lone surrogate", "{\"a\":\"\\uD800\"}");
    bodies.put("ends in a backslash", "text \\");
    bodies.put("ends in a cut escape", "text \\u00");
    bodies.put("ends in backslash u", "text \\u");
    bodies.put("only a backslash", "\\");
    bodies.put("not hex", "\\uZZZZ \\u-041 \\u+041 \\u 041");
    bodies.put("token cut off by a cut escape", SENT.substring(0, SENT.length() - 1) + "\\u00");
    // documented limit: one level of escaping only
    bodies.put(
        "double escaped",
        "{\"a\":\""
            + escape(SENT, i -> true, "%04x").replace(BACKSLASH, BACKSLASH + BACKSLASH)
            + "\"}");
    bodies.put("double escaped A", SENT.replace("A", "\\\\u0041"));

    for (var body : bodies.entrySet()) {
      assertPassesUnchanged(target, SENT, utf8(body.getValue()), body.getKey());
    }
  }

  private static final String TOKEN68 =
      "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~+/";
  private static final List<String> NOISE =
      List.of(
          "a", " ", "{", "\"", ":", "é", "中", "\\n", "\\\\", "\\\"", "\\u0041", "\\uD800", "\\x ",
          "\\u00 ", "\\ ");

  private static String noise(Random random) {
    StringBuilder out = new StringBuilder();
    for (int i = random.nextInt(30); i > 0; i--) {
      out.append(NOISE.get(random.nextInt(NOISE.size())));
    }
    return out.append(' ').toString();
  }

  /** Each character raw, as a u escape in either case, or (slash only) as backslash-slash. */
  private static List<String> randomSpelling(String token, Random random) {
    List<String> out = new ArrayList<>();
    for (char c : token.toCharArray()) {
      out.add(
          switch (random.nextInt(c == '/' ? 4 : 3)) {
            case 0 -> String.valueOf(c);
            case 1 -> unicode(c, "%04x");
            case 2 -> unicode(c, "%04X");
            default -> BACKSLASH + "/";
          });
    }
    return out;
  }

  /** Property: any one-level spelling of any token68 is found; one changed character is not. */
  @ParameterizedTest
  @MethodSource("kinds")
  void anyOneLevelSpellingOfAnyTokenIsRefused(String kind) throws Exception {
    var target = target(kind);
    for (int seed = 0; seed < 60; seed++) {
      Random random = new Random(seed);
      StringBuilder generated = new StringBuilder();
      for (int i = 8 + random.nextInt(50); i > 0; i--) {
        generated.append(TOKEN68.charAt(random.nextInt(TOKEN68.length())));
      }
      String token = generated.append("=".repeat(random.nextInt(3))).toString();
      List<String> spelled = randomSpelling(token, random);
      String before = noise(random);
      String after = noise(random);

      byte[] body = utf8(before + String.join("", spelled) + after);
      target.stub().handle(exchange -> respond(exchange, 200, Map.of(), body));
      assertThat(catchThrowable(() -> target.send(token)))
          .as("seed %d", seed)
          .hasToString("EgressException[CREDENTIAL_ECHO]");

      // control: '!' is not a token68 character, so this body cannot hold the token
      spelled.set(random.nextInt(spelled.size()), "!");
      assertPassesUnchanged(
          target, token, utf8(before + String.join("", spelled) + after), "control, seed " + seed);
    }
  }
}
