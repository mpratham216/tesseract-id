package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(FactPolicyState.Exact.class),
  @JsonSubTypes.Type(Approximated.class)
})
public sealed interface FactPolicyState permits FactPolicyState.Exact, Approximated {
  @JsonTypeName("exact")
  record Exact(String value) implements FactPolicyState {
    public Exact {
      Checks.oneOf(value, "value", "off", "on", "reportOnly");
    }
  }
}
