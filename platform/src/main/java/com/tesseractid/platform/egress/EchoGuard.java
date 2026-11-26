package com.tesseractid.platform.egress;

import java.nio.ByteBuffer;
import java.nio.CharBuffer;
import java.nio.charset.CharsetDecoder;
import java.nio.charset.CoderResult;
import java.nio.charset.StandardCharsets;
import java.util.HexFormat;

/** The byte checks of ADR-0008 rules 9 and 10. Stateless. */
final class EchoGuard {

  private EchoGuard() {}

  /** The token verbatim, or once JSON-escaped. ISO 8859-1 maps every byte to one char. */
  static boolean echoes(byte[] body, String token) {
    String raw = new String(body, StandardCharsets.ISO_8859_1);
    return raw.contains(token) || raw.indexOf('\\') >= 0 && unescape(raw).contains(token);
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
          int code = hex4(text, i + 2);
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

  /** The value of the four hex digits at {@code from}, or -1. */
  private static int hex4(String text, int from) {
    if (from + 4 > text.length()
        || !text.substring(from, from + 4).chars().allMatch(HexFormat::isHexDigit)) {
      return -1;
    }
    return HexFormat.fromHexDigits(text, from, from + 4);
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
