package com.tesseractid.platform.credentials;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.boot.context.properties.bind.DefaultValue;

/** Not a record: a record's {@code toString} would print the token (ADR-0011 point 7). */
@ConfigurationProperties("tesseract.vault")
final class VaultToken {

  private final Secret token;

  VaultToken(@DefaultValue("") String token) {
    this.token = new Secret(token);
  }

  Secret token() {
    return token;
  }
}
