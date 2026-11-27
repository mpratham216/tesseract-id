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
  private final String vendorRequestId;

  EgressResponse(int status, byte[] body, String retryAfter, String vendorRequestId) {
    this.status = status;
    this.body = body;
    this.retryAfter = retryAfter;
    this.vendorRequestId = vendorRequestId;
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

  /** The {@code request-id} header, only if all of it is a short plain id. */
  public Optional<String> vendorRequestId() {
    return Optional.ofNullable(vendorRequestId);
  }

  @Override
  public String toString() {
    return "EgressResponse[status=" + status + "]";
  }
}
