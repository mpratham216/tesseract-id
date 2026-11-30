package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(FactRiskLevel.Exact.class),
  @JsonSubTypes.Type(Approximated.class)
})
public sealed interface FactRiskLevel permits FactRiskLevel.Exact, Approximated {
  @JsonTypeName("exact")
  record Exact(RiskLevel value) implements FactRiskLevel {
    public Exact {
      Checks.required(value, "value");
    }
  }
}
