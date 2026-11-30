package com.tesseractid.platform.ir;

public record RoleAssignment(
    String id,
    Provenance provenance,
    Fidelity fidelity,
    String roleId,
    String principalId,
    FactBoolean active,
    RoleScope scope) {

  public RoleAssignment {
    Checks.entityId(id);
    Checks.required(provenance, "provenance");
    Checks.required(fidelity, "fidelity");
    Checks.entityId(roleId);
    Checks.entityId(principalId);
    Checks.required(active, "active");
    Checks.required(scope, "scope");
  }
}
