package com.tesseractid.platform.ir;

/** An IR document or value was refused. Carries no document content: it may hold PII. */
public final class IrException extends RuntimeException {
  IrException(String message) {
    super(message);
  }
}
