package com.tesseractid.platform.ir;

public record PolicyResult(String policyId, PolicyOutcome result) {
  public PolicyResult {
    Checks.entityId(policyId);
    Checks.required(result, "result");
  }
}
