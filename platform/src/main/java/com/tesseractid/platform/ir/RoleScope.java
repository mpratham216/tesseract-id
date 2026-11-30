package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({@JsonSubTypes.Type(RoleScope.Tenant.class), @JsonSubTypes.Type(Opaque.class)})
public sealed interface RoleScope permits RoleScope.Tenant, Opaque {

  @JsonTypeName("tenant")
  record Tenant() implements RoleScope {}
}
