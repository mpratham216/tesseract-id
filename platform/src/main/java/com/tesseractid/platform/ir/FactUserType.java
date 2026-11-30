package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(FactUserType.Exact.class),
  @JsonSubTypes.Type(Approximated.class)
})
public sealed interface FactUserType permits FactUserType.Exact, Approximated {

  @JsonTypeName("exact")
  record Exact(String value) implements FactUserType {
    public Exact {
      Checks.oneOf(value, "value", "guest", "member");
    }
  }
}
