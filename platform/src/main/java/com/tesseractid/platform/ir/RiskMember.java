package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({@JsonSubTypes.Type(RiskMember.Named.class), @JsonSubTypes.Type(Opaque.class)})
public sealed interface RiskMember permits RiskMember.Named, Opaque {
  @JsonTypeName("named")
  record Named(RiskLevel value) implements RiskMember {
    public Named {
      Checks.required(value, "value");
    }
  }
}
