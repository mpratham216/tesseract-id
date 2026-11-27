package com.tesseractid.platform.ir;

/** Constants are the schema values, so no annotation can drift from them. */
public enum Reason {
  danglingReference,
  notCollected,
  predicted,
  stale,
  unmodelled,
  unrecognisedValue
}
