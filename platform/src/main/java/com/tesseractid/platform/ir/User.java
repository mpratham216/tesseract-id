package com.tesseractid.platform.ir;

public record User(
    String id,
    Provenance provenance,
    Fidelity fidelity,
    FactBoolean accountEnabled,
    FactUserType userType,
    FactEntityId domainId) {

  public User {
    Checks.entityId(id);
    Checks.required(provenance, "provenance");
    Checks.required(fidelity, "fidelity");
    Checks.required(accountEnabled, "accountEnabled");
    Checks.required(userType, "userType");
    Checks.required(domainId, "domainId");
  }
}
