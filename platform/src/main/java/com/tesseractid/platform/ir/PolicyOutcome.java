package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({@JsonSubTypes.Type(PolicyOutcome.Known.class), @JsonSubTypes.Type(Opaque.class)})
public sealed interface PolicyOutcome permits PolicyOutcome.Known, Opaque {
  @JsonTypeName("known")
  record Known(String value) implements PolicyOutcome {
    public Known {
      Checks.oneOf(
          value,
          "value",
          "failure",
          "notApplied",
          "notEnabled",
          "reportOnlyFailure",
          "reportOnlyInterrupted",
          "reportOnlyNotApplied",
          "reportOnlySuccess",
          "success",
          "unknown");
    }
  }
}
