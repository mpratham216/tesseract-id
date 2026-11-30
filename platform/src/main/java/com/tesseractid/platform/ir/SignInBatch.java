package com.tesseractid.platform.ir;

import java.util.List;

/** Root log document. The window rules are contract checks (plan section 9), not read here. */
public record SignInBatch(
    String irVersion,
    String tenant,
    String from,
    String to,
    SignInCoverage coverage,
    List<SignIn> signIns,
    SnapshotRef stateRef) {

  public SignInBatch {
    Checks.irVersion(irVersion);
    Checks.tenantId(tenant);
    Checks.timestamp(from);
    Checks.timestamp(to);
    Checks.required(coverage, "coverage");
    signIns = Checks.list(signIns, "signIns");
    Checks.required(stateRef, "stateRef");
  }
}
