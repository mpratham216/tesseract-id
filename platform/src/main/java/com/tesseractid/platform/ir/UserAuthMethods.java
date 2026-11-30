package com.tesseractid.platform.ir;

public record UserAuthMethods(
    String id, Provenance provenance, Fidelity fidelity, String userId, FactMethods methods) {

  public UserAuthMethods {
    Checks.entityId(id);
    Checks.required(provenance, "provenance");
    Checks.required(fidelity, "fidelity");
    Checks.entityId(userId);
    Checks.required(methods, "methods");
  }
}
