package com.tesseractid.platform.ir;

import java.util.List;

public record CaPolicy(
    String id,
    Provenance provenance,
    Fidelity fidelity,
    FactPolicyState state,
    List<Condition> conditions,
    Grant grant,
    List<Opaque> sessionControls) {

  public CaPolicy {
    Checks.entityId(id);
    Checks.required(provenance, "provenance");
    Checks.required(fidelity, "fidelity");
    Checks.required(state, "state");
    conditions = Checks.list(conditions, "conditions");
    Checks.required(grant, "grant");
    sessionControls = Checks.list(sessionControls, "sessionControls");
  }
}
