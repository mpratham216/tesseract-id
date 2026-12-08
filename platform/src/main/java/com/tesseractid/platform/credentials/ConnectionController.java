package com.tesseractid.platform.credentials;

import java.io.IOException;
import java.io.InputStream;
import java.util.Locale;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * {@code PUT /api/connections/pingone/{environmentId}}, the only way a connector secret enters the
 * platform (ADR-0011 point 1). Never logs.
 */
@RestController
class ConnectionController {

  private static final int MAX_BODY = 4 * 1024;

  private final PingOneConnect connect;

  ConnectionController(PingOneConnect connect) {
    this.connect = connect;
  }

  // the stream, not @RequestBody: no framework code may buffer or format a body holding a secret
  @PutMapping(
      path = "/api/connections/pingone/{environmentId}",
      consumes = MediaType.APPLICATION_JSON_VALUE)
  ResponseEntity<Object> put(@PathVariable String environmentId, InputStream body)
      throws IOException {
    // not UUID.fromString, which accepts 1-1-1-1-1; this value becomes part of a Vault path
    if (!environmentId.matches("\\p{XDigit}{8}(-\\p{XDigit}{4}){3}-\\p{XDigit}{12}")) {
      return ResponseEntity.badRequest().build();
    }
    byte[] input = body.readNBytes(MAX_BODY + 1);
    if (input.length > MAX_BODY) {
      return ResponseEntity.status(HttpStatus.CONTENT_TOO_LARGE).build();
    }
    return connect.connect(environmentId.toLowerCase(Locale.ROOT), input);
  }
}
