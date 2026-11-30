package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(FactSignInDevice.Exact.class),
  @JsonSubTypes.Type(Approximated.class)
})
public sealed interface FactSignInDevice permits FactSignInDevice.Exact, Approximated {
  @JsonTypeName("exact")
  record Exact(SignInDevice value) implements FactSignInDevice {
    public Exact {
      Checks.required(value, "value");
    }
  }
}
