package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.List;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({@JsonSubTypes.Type(FactMethods.Exact.class), @JsonSubTypes.Type(Approximated.class)})
public sealed interface FactMethods permits FactMethods.Exact, Approximated {
  @JsonTypeName("exact")
  record Exact(List<Method> value) implements FactMethods {
    public Exact {
      value = Checks.list(value, "value");
    }
  }
}
