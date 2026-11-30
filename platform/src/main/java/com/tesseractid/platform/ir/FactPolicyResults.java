package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.List;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(FactPolicyResults.Exact.class),
  @JsonSubTypes.Type(Approximated.class)
})
public sealed interface FactPolicyResults permits FactPolicyResults.Exact, Approximated {
  @JsonTypeName("exact")
  record Exact(List<PolicyResult> value) implements FactPolicyResults {
    public Exact {
      value = Checks.list(value, "value");
    }
  }
}
