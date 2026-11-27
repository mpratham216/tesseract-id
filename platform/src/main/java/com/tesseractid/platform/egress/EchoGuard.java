package com.tesseractid.platform.egress;

import java.nio.ByteBuffer;
import java.nio.CharBuffer;
import java.nio.charset.CharsetDecoder;
import java.nio.charset.CoderResult;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HexFormat;
import java.util.List;

/** The byte checks of ADR-0008 rules 9 and 10. Stateless. */
final class EchoGuard {

  private EchoGuard() {}

  /** Any form of the token in the body: raw, JSON-unescaped, or either one percent-decoded. */
  static boolean echoes(byte[] body, String token) {
    // ISO 8859-1 maps every byte to one char
    String raw = new String(body, StandardCharsets.ISO_8859_1);
    List<String> needles = needles(token);
    return inRawOrPercentDecoded(raw, needles)
        || raw.indexOf('\\') >= 0 && inRawOrPercentDecoded(unescape(raw), needles);
  }

  /** The same for a header value, which gets no JSON view. */
  static boolean echoes(String header, String token) {
    return inRawOrPercentDecoded(header, needles(token));
  }

  private static boolean inRawOrPercentDecoded(String text, List<String> needles) {
    if (needles.stream().anyMatch(text::contains)) {
      return true;
    }
    if (text.indexOf('%') < 0) {
      return false;
    }
    String decoded = percentDecode(text);
    return needles.stream().anyMatch(decoded::contains);
  }

  /** The token verbatim, its two one-case hex forms and its six base64 forms. */
  private static List<String> needles(String token) {
    byte[] bytes = token.getBytes(StandardCharsets.ISO_8859_1);
    List<String> needles = new ArrayList<>();
    needles.add(token);
    needles.add(HexFormat.of().formatHex(bytes));
    needles.add(HexFormat.of().withUpperCase().formatHex(bytes));
    for (int offset = 0; offset < 3; offset++) {
      byte[] shifted = new byte[offset + bytes.length];
      System.arraycopy(bytes, 0, shifted, offset, bytes.length);
      // keep only the chars whose six bits all come from the token
      int from = (offset * 8 + 5) / 6;
      int to = shifted.length * 8 / 6;
      for (Base64.Encoder encoder : List.of(Base64.getEncoder(), Base64.getUrlEncoder())) {
        needles.add(encoder.encodeToString(shifted).substring(from, to));
      }
    }
    return needles;
  }

  /** One left-to-right pass: "%" and two hex digits become one char, any other "%" stays. */
  private static String percentDecode(String text) {
    StringBuilder out = new StringBuilder(text.length());
    int i = 0;
    while (i < text.length()) {
      char c = text.charAt(i);
      int used = 1;
      if (c == '%') {
        int code = hex(text, i + 1, 2);
        if (code >= 0) {
          c = (char) code;
          used = 3;
        }
      }
      out.append(c);
      i += used;
    }
    return out.toString();
  }

  /**
   * One left-to-right pass, no JSON parser. Anything that is not an escape for a char up to U+007F
   * is copied as is, and the pass goes on at the very next char.
   */
  private static String unescape(String text) {
    StringBuilder out = new StringBuilder(text.length());
    int i = 0;
    while (i < text.length()) {
      char c = text.charAt(i);
      int used = 1;
      if (c == '\\' && i + 1 < text.length()) {
        char next = text.charAt(i + 1);
        int simple = "\"\\/bfnrt".indexOf(next);
        if (simple >= 0) {
          c = "\"\\/\b\f\n\r\t".charAt(simple);
          used = 2;
        } else if (next == 'u') {
          int code = hex(text, i + 2, 4);
          if (code >= 0 && code <= 0x7F) {
            c = (char) code;
            used = 6;
          }
        }
      }
      out.append(c);
      i += used;
    }
    return out.toString();
  }

  /** The value of the {@code count} hex digits at {@code from}, or -1. */
  private static int hex(String text, int from, int count) {
    if (from + count > text.length()
        || !text.substring(from, from + count).chars().allMatch(HexFormat::isHexDigit)) {
      return -1;
    }
    return HexFormat.fromHexDigits(text, from, from + count);
  }

  /** Strict UTF-8 (the JDK decoder refuses overlong forms and surrogates) with no NUL byte. */
  static boolean isStrictUtf8(byte[] body) {
    for (byte b : body) {
      if (b == 0) {
        return false;
      }
    }
    // decoded into a small reused buffer: only validity matters, not a 64 MB copy of the text
    CharsetDecoder decoder = StandardCharsets.UTF_8.newDecoder();
    ByteBuffer in = ByteBuffer.wrap(body);
    CharBuffer out = CharBuffer.allocate(8192);
    CoderResult result;
    do {
      result = decoder.decode(in, out.clear(), true);
    } while (result.isOverflow());
    return !result.isError();
  }
}
