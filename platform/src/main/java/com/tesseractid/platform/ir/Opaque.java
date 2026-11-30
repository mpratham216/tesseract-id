package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

/** The opaque arm of a union: a construct we do not model. */
@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes(@JsonSubTypes.Type(Opaque.class))
@JsonTypeName("opaque")
public record Opaque(Reason reason, String sourcePointer)
    implements RoleScope,
        UserMember,
        ApplicationMember,
        LocationMember,
        PlatformMember,
        ClientAppMember,
        RiskMember,
        Condition,
        GrantItem,
        Grant,
        LocationDefinition,
        Combination,
        TargetMember,
        Authentication,
        PolicyOutcome {

  public Opaque {
    Checks.required(reason, "reason");
    Checks.sourcePointer(sourcePointer);
  }
}
