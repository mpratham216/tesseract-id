package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

/** Every arm carries the member's full id: the membership id is the composite of both. */
@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(MemberId.User.class),
  @JsonSubTypes.Type(MemberId.Group.class),
  @JsonSubTypes.Type(MemberId.Device.class),
  @JsonSubTypes.Type(MemberId.Opaque.class)
})
public sealed interface MemberId {

  @JsonTypeName("user")
  record User(String ref) implements MemberId {
    public User {
      Checks.entityId(ref);
    }
  }

  @JsonTypeName("group")
  record Group(String ref) implements MemberId {
    public Group {
      Checks.entityId(ref);
    }
  }

  @JsonTypeName("device")
  record Device(String ref) implements MemberId {
    public Device {
      Checks.entityId(ref);
    }
  }

  @JsonTypeName("opaque")
  record Opaque(Reason reason, String sourcePointer, String ref) implements MemberId {
    public Opaque {
      Checks.required(reason, "reason");
      Checks.sourcePointer(sourcePointer);
      Checks.entityId(ref);
    }
  }
}
