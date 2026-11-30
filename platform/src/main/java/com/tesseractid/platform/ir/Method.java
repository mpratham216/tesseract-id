package com.tesseractid.platform.ir;

/** Constants are the schema values, so no annotation can drift from them. */
public enum Method {
  deviceBasedPush,
  email,
  federatedMultiFactor,
  federatedSingleFactor,
  fido2,
  hardwareOath,
  microsoftAuthenticatorPush,
  password,
  sms,
  softwareOath,
  temporaryAccessPassMultiUse,
  temporaryAccessPassOneTime,
  voice,
  windowsHelloForBusiness,
  x509CertificateMultiFactor,
  x509CertificateSingleFactor
}
