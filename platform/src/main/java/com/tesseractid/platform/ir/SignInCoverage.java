package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(SignInCoverage.Complete.class),
  @JsonSubTypes.Type(SignInCoverage.Incomplete.class)
})
public sealed interface SignInCoverage {
  @JsonTypeName("complete")
  record Complete() implements SignInCoverage {}

  @JsonTypeName("incomplete")
  record Incomplete(Reason reason) implements SignInCoverage {
    public Incomplete {
      Checks.required(reason, "reason");
    }
  }
}
