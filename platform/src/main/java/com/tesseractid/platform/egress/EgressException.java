package com.tesseractid.platform.egress;

/**
 * The only exception egress throws. It carries a category and nothing else: no message, URI, body
 * or cause, because any of those can hold a token or personal data (ADR-0008 rule 8).
 */
public final class EgressException extends RuntimeException {

  private static final long serialVersionUID = 1L;

  public enum Category {
    /** Refused by egress's rules or by the authorizer. Never retried. */
    BINDING_REJECTED,
    TIMEOUT,
    BODY_TOO_LARGE,
    /** The response contains the token that was just sent. Never retried. */
    CREDENTIAL_ECHO,
    /** A Content-Encoding, or a success body that is not strict UTF-8. Never retried. */
    UNSUPPORTED_ENCODING,
    IO_ERROR
  }

  private final Category category;

  EgressException(Category category) {
    this.category = category;
  }

  public Category category() {
    return category;
  }

  @Override
  public String toString() {
    return "EgressException[" + category + "]";
  }
}
