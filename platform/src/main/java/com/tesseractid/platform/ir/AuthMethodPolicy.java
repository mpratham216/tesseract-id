package com.tesseractid.platform.ir;

import java.util.List;

public record AuthMethodPolicy(
    String id,
    Provenance provenance,
    Fidelity fidelity,
    FactMethod method,
    FactBoolean enabled,
    Targets targets) {

  public AuthMethodPolicy {
    Checks.entityId(id);
    Checks.required(provenance, "provenance");
    Checks.required(fidelity, "fidelity");
    Checks.required(method, "method");
    Checks.required(enabled, "enabled");
    Checks.required(targets, "targets");
  }

  public record Targets(List<TargetMember> include, List<TargetMember> exclude) {
    public Targets {
      include = Checks.list(include, "include");
      exclude = Checks.list(exclude, "exclude");
    }
  }
}
