package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({@JsonSubTypes.Type(FactMethod.Exact.class), @JsonSubTypes.Type(Approximated.class)})
public sealed interface FactMethod permits FactMethod.Exact, Approximated {
  @JsonTypeName("exact")
  record Exact(Method value) implements FactMethod {
    public Exact {
      Checks.required(value, "value");
    }
  }
}
