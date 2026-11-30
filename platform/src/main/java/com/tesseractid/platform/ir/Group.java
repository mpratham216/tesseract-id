package com.tesseractid.platform.ir;

/** A dynamic group is a list of members; its rule is not evaluated in v0. */
public record Group(String id, Provenance provenance, Fidelity fidelity, String membershipKind) {

  public Group {
    Checks.entityId(id);
    Checks.required(provenance, "provenance");
    Checks.required(fidelity, "fidelity");
    Checks.oneOf(membershipKind, "membershipKind", "assigned", "dynamic");
  }
}
