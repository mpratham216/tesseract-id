package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.List;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(FactEntityIds.Exact.class),
  @JsonSubTypes.Type(Approximated.class)
})
public sealed interface FactEntityIds permits FactEntityIds.Exact, Approximated {
  @JsonTypeName("exact")
  record Exact(List<String> value) implements FactEntityIds {
    public Exact {
      value = Checks.list(value, "value");
      value.forEach(Checks::entityId);
    }
  }
}
