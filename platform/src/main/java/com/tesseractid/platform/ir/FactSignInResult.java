package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(FactSignInResult.Exact.class),
  @JsonSubTypes.Type(Approximated.class)
})
public sealed interface FactSignInResult permits FactSignInResult.Exact, Approximated {
  @JsonTypeName("exact")
  record Exact(String value) implements FactSignInResult {
    public Exact {
      Checks.oneOf(value, "value", "failure", "notApplied", "success");
    }
  }
}
