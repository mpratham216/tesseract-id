package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes(@JsonSubTypes.Type(IdMember.class))
@JsonTypeName("id")
public record IdMember(String ref)
    implements UserMember, ApplicationMember, LocationMember, TargetMember {
  public IdMember {
    Checks.entityId(ref);
  }
}
