package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(All.class),
  @JsonSubTypes.Type(IdMember.class),
  @JsonSubTypes.Type(LocationMember.Named.class),
  @JsonSubTypes.Type(Opaque.class)
})
public sealed interface LocationMember permits All, IdMember, LocationMember.Named, Opaque {
  @JsonTypeName("named")
  record Named(String value) implements LocationMember {
    public Named {
      Checks.oneOf(value, "value", "allTrusted");
    }
  }
}
