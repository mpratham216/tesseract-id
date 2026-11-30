package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(All.class),
  @JsonSubTypes.Type(IdMember.class),
  @JsonSubTypes.Type(Opaque.class)
})
public sealed interface TargetMember permits All, IdMember, Opaque {}
