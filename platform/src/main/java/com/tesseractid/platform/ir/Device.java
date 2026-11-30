package com.tesseractid.platform.ir;

public record Device(
    String id,
    Provenance provenance,
    Fidelity fidelity,
    FactEntityIds userIds,
    FactTrustType trustType,
    FactBoolean compliant,
    FactBoolean managed,
    FactDeviceText os,
    FactDeviceText osVersion) {

  public Device {
    Checks.entityId(id);
    Checks.required(provenance, "provenance");
    Checks.required(fidelity, "fidelity");
    Checks.required(userIds, "userIds");
    Checks.required(trustType, "trustType");
    Checks.required(compliant, "compliant");
    Checks.required(managed, "managed");
    Checks.required(os, "os");
    Checks.required(osVersion, "osVersion");
  }
}
