package com.tesseractid.platform.egress;

import java.util.Optional;

/**
 * What leaves egress from one exchange. Deliberately not a record: nothing of the content may be
 * printed. The body is empty unless the status is 2xx.
 */
public final class EgressResponse {

  private final int status;
  private final byte[] body;
  private final String retryAfter;

  EgressResponse(int status, byte[] body, String retryAfter) {
    this.status = status;
    this.body = body;
    this.retryAfter = retryAfter;
  }

  public int status() {
    return status;
  }

  /** Not copied: a body can be 32 MB and belongs to the caller of this one exchange. */
  public byte[] body() {
    return body;
  }

  public Optional<String> retryAfter() {
    return Optional.ofNullable(retryAfter);
  }

  @Override
  public String toString() {
    return "EgressResponse[status=" + status + "]";
  }
}
