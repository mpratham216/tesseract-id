package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.regex.Pattern;

/** The opaque arm of a union: a construct we do not model. */
@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes(@JsonSubTypes.Type(Opaque.class))
@JsonTypeName("opaque")
public record Opaque(Reason reason, String sourcePointer) {

  private static final Pattern SOURCE_POINTER =
      Pattern.compile("(?:/(?:[A-Za-z0-9@._$-]|~[01])*+)*+");

  public Opaque {
    Checks.required(reason, "reason");
    Checks.matches(sourcePointer, "sourcePointer", 256, SOURCE_POINTER);
  }
}
