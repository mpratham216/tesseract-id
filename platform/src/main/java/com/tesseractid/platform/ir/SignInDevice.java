package com.tesseractid.platform.ir;

public record SignInDevice(
    FactEntityId deviceId,
    FactTrustType trustType,
    FactBoolean compliant,
    FactBoolean managed,
    FactDeviceText os) {

  public SignInDevice {
    Checks.required(deviceId, "deviceId");
    Checks.required(trustType, "trustType");
    Checks.required(compliant, "compliant");
    Checks.required(managed, "managed");
    Checks.required(os, "os");
  }
}
