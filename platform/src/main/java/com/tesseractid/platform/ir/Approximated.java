package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

/** The approximated arm of every Fact. */
@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes(@JsonSubTypes.Type(Approximated.class))
@JsonTypeName("approximated")
public record Approximated(Reason reason, String detailCode)
    implements FactBoolean,
        FactEntityId,
        FactUserType,
        FactPolicyState,
        FactMethod,
        FactMethods,
        FactMfaBehavior,
        FactTrustType,
        FactDeviceText,
        FactEntityIds,
        FactClientApp,
        FactIp,
        FactCountry,
        FactSignInDevice,
        FactRiskLevel,
        FactSignInResult,
        FactPolicyResults {
  public Approximated {
    Checks.required(reason, "reason");
    Checks.detailCode(detailCode);
  }
}
