package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(All.class),
  @JsonSubTypes.Type(PlatformMember.Named.class),
  @JsonSubTypes.Type(Opaque.class)
})
public sealed interface PlatformMember permits All, PlatformMember.Named, Opaque {
  @JsonTypeName("named")
  record Named(String value) implements PlatformMember {
    public Named {
      Checks.oneOf(value, "value", "android", "iOS", "linux", "macOS", "windows", "windowsPhone");
    }
  }
}
