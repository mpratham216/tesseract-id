package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(FactClientApp.Exact.class),
  @JsonSubTypes.Type(Approximated.class)
})
public sealed interface FactClientApp permits FactClientApp.Exact, Approximated {
  @JsonTypeName("exact")
  record Exact(ClientApp value) implements FactClientApp {
    public Exact {
      Checks.required(value, "value");
    }
  }
}
