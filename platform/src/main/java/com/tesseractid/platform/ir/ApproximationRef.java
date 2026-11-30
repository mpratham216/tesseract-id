package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.regex.Pattern;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(ApproximationRef.Entity.class),
  @JsonSubTypes.Type(ApproximationRef.Coverage.class)
})
public sealed interface ApproximationRef {
  @JsonTypeName("entity")
  record Entity(String entityId, String pointer, Reason reason) implements ApproximationRef {
    private static final Pattern POINTER = Pattern.compile("(?:/(?:[A-Za-z0-9._-]|~[01])*+)*+");

    public Entity {
      Checks.entityId(entityId);
      Checks.matches(pointer, "pointer", 256, POINTER);
      Checks.required(reason, "reason");
    }
  }

  @JsonTypeName("coverage")
  record Coverage(String tenant, EntityType entityType, Reason reason) implements ApproximationRef {
    public Coverage {
      Checks.tenantId(tenant);
      Checks.required(entityType, "entityType");
      Checks.required(reason, "reason");
    }
  }
}
