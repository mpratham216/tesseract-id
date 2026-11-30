package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(All.class),
  @JsonSubTypes.Type(ClientAppMember.Named.class),
  @JsonSubTypes.Type(Opaque.class)
})
public sealed interface ClientAppMember permits All, ClientAppMember.Named, Opaque {
  @JsonTypeName("named")
  record Named(ClientApp value) implements ClientAppMember {
    public Named {
      Checks.required(value, "value");
    }
  }
}
