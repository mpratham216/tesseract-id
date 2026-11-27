package com.tesseractid.platform.ir;

public record Cause(Reason reason, String detailCode) {
  public Cause {
    Checks.required(reason, "reason");
    Checks.detailCode(detailCode);
  }
}
