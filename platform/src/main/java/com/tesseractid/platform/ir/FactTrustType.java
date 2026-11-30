package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(FactTrustType.Exact.class),
  @JsonSubTypes.Type(Approximated.class)
})
public sealed interface FactTrustType permits FactTrustType.Exact, Approximated {
  @JsonTypeName("exact")
  record Exact(String value) implements FactTrustType {
    public Exact {
      Checks.oneOf(value, "value", "azureAd", "serverAd", "workplace");
    }
  }
}
