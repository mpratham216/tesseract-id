package com.tesseractid.platform.credentials;

/** A secret value that cannot be printed or serialised by accident. */
final class Secret {

  private final char[] value;

  Secret(String value) {
    this.value = value.toCharArray();
  }

  String reveal() {
    return new String(value);
  }

  @Override
  public String toString() {
    return "Secret[redacted]";
  }
}
