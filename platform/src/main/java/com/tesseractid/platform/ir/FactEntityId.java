package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(FactEntityId.Exact.class),
  @JsonSubTypes.Type(Approximated.class)
})
public sealed interface FactEntityId permits FactEntityId.Exact, Approximated {

  @JsonTypeName("exact")
  record Exact(String value) implements FactEntityId {
    public Exact {
      Checks.entityId(value);
    }
  }
}
