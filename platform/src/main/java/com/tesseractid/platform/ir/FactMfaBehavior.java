package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(FactMfaBehavior.Exact.class),
  @JsonSubTypes.Type(Approximated.class)
})
public sealed interface FactMfaBehavior permits FactMfaBehavior.Exact, Approximated {
  @JsonTypeName("exact")
  record Exact(String value) implements FactMfaBehavior {
    public Exact {
      Checks.oneOf(
          value,
          "value",
          "acceptIfMfaDoneByFederatedIdp",
          "enforceMfaByFederatedIdp",
          "rejectMfaByFederatedIdp");
    }
  }
}
