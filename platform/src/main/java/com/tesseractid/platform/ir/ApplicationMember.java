package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(All.class),
  @JsonSubTypes.Type(None.class),
  @JsonSubTypes.Type(IdMember.class),
  @JsonSubTypes.Type(ApplicationMember.Named.class),
  @JsonSubTypes.Type(Opaque.class)
})
public sealed interface ApplicationMember
    permits All, None, IdMember, ApplicationMember.Named, Opaque {
  @JsonTypeName("named")
  record Named(String value) implements ApplicationMember {
    public Named {
      Checks.oneOf(value, "value", "microsoftAdminPortals", "office365");
    }
  }
}
