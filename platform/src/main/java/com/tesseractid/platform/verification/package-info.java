/**
 * Checks a submitted snapshot and sends it to the engine over the one internal channel (ADR-0010).
 * No vendor credential, Vault address or token ever goes that way.
 */
@org.springframework.modulith.ApplicationModule(
    displayName = "Verification",
    allowedDependencies = "ir")
package com.tesseractid.platform.verification;
