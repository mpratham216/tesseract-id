package com.tesseractid.platform.verification;

import com.tesseractid.platform.ir.IrException;
import com.tesseractid.platform.ir.IrJson;
import com.tesseractid.platform.ir.Snapshot;
import java.io.IOException;
import java.io.InputStream;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

/** {@code POST /api/verifications} (contracts/api/platform.yaml). Stores and logs nothing. */
@RestController
class VerificationController {

  private static final int MAX_BODY = 4 * 1024 * 1024;

  private final EngineClient engine;

  VerificationController(EngineClient engine) {
    this.engine = engine;
  }

  // the stream, not @RequestBody: that would buffer a body of any size
  @PostMapping(path = "/api/verifications", consumes = MediaType.APPLICATION_JSON_VALUE)
  ResponseEntity<byte[]> verify(InputStream body) throws IOException {
    byte[] snapshot = body.readNBytes(MAX_BODY + 1);
    if (snapshot.length > MAX_BODY) {
      return ResponseEntity.status(HttpStatus.CONTENT_TOO_LARGE).build();
    }
    try {
      IrJson.read(snapshot, Snapshot.class);
    } catch (IrException invalid) {
      return ResponseEntity.badRequest().build();
    }
    return ResponseEntity.ok()
        .contentType(MediaType.APPLICATION_JSON)
        .body(engine.verify(snapshot));
  }

  // handled here so that Spring does not log it with a stack trace; error bodies come in A3
  @ExceptionHandler(EngineException.class)
  @ResponseStatus(HttpStatus.BAD_GATEWAY)
  void engineFailed() {}
}
