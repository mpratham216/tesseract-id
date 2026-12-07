package com.tesseractid.platform.verification;

/** The engine gave no usable answer. Carries no cause and no engine text. */
final class EngineException extends RuntimeException {
  EngineException(String message) {
    super(message);
  }
}
