package com.tesseractid.platform.ir;

public record GroupMembership(
    String id,
    Provenance provenance,
    Fidelity fidelity,
    String groupId,
    MemberId memberId,
    Boolean direct) {

  public GroupMembership {
    Checks.entityId(id);
    Checks.required(provenance, "provenance");
    Checks.required(fidelity, "fidelity");
    Checks.entityId(groupId);
    Checks.required(memberId, "memberId");
    Checks.required(direct, "direct");
  }
}
