package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(All.class),
  @JsonSubTypes.Type(None.class),
  @JsonSubTypes.Type(IdMember.class),
  @JsonSubTypes.Type(UserMember.Named.class),
  @JsonSubTypes.Type(Opaque.class)
})
public sealed interface UserMember permits All, None, IdMember, UserMember.Named, Opaque {
  @JsonTypeName("named")
  record Named(String value) implements UserMember {
    public Named {
      Checks.oneOf(value, "value", "guestsOrExternalUsers");
    }
  }
}
