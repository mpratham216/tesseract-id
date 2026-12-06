package com.tesseractid.platform.verification;

/** The port to the engine (ADR-0010). Bytes only, so no header can cross it. */
interface EngineClient {

  /** Returns the engine's echo for these snapshot bytes. */
  byte[] verify(byte[] snapshot);
}
