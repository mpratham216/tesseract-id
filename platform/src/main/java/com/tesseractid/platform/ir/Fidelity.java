package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.List;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(Fidelity.Exact.class),
  @JsonSubTypes.Type(Fidelity.Approximated.class)
})
public sealed interface Fidelity {

  @JsonTypeName("exact")
  record Exact() implements Fidelity {}

  @JsonTypeName("approximated")
  record Approximated(List<Cause> causes) implements Fidelity {
    public Approximated {
      causes = Checks.nonEmpty(causes, "causes");
    }
  }
}
