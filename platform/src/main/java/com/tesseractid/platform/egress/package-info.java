/**
 * The only module that speaks HTTP (ADR-0008): guarded clients for vendor reads, the token endpoint
 * and Vault. It keeps no credential, request or response between exchanges.
 */
@org.springframework.modulith.ApplicationModule(
    displayName = "Egress",
    allowedDependencies = {})
package com.tesseractid.platform.egress;
