package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.Optional;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(Authentication.Managed.class),
  @JsonSubTypes.Type(Authentication.Federated.class),
  @JsonSubTypes.Type(Opaque.class)
})
public sealed interface Authentication
    permits Authentication.Managed, Authentication.Federated, Opaque {
  @JsonTypeName("managed")
  record Managed() implements Authentication {}

  @JsonTypeName("federated")
  record Federated(Optional<Federation> federation) implements Authentication {
    public Federated {
      Checks.required(federation, "federation");
    }
  }
}
