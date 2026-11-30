package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(GrantItem.Mfa.class),
  @JsonSubTypes.Type(GrantItem.CompliantDevice.class),
  @JsonSubTypes.Type(GrantItem.HybridJoinedDevice.class),
  @JsonSubTypes.Type(GrantItem.AuthStrength.class),
  @JsonSubTypes.Type(Opaque.class)
})
public sealed interface GrantItem
    permits GrantItem.Mfa,
        GrantItem.CompliantDevice,
        GrantItem.HybridJoinedDevice,
        GrantItem.AuthStrength,
        Opaque {
  @JsonTypeName("mfa")
  record Mfa() implements GrantItem {}

  @JsonTypeName("compliantDevice")
  record CompliantDevice() implements GrantItem {}

  @JsonTypeName("hybridJoinedDevice")
  record HybridJoinedDevice() implements GrantItem {}

  @JsonTypeName("authStrength")
  record AuthStrength(String ref) implements GrantItem {
    public AuthStrength {
      Checks.entityId(ref);
    }
  }
}
