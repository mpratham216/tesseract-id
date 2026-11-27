package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({@JsonSubTypes.Type(FactBoolean.Exact.class), @JsonSubTypes.Type(Approximated.class)})
public sealed interface FactBoolean permits FactBoolean.Exact, Approximated {

  @JsonTypeName("exact")
  record Exact(Boolean value) implements FactBoolean {
    public Exact {
      Checks.required(value, "value");
    }
  }
}
