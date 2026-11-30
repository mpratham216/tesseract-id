package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.regex.Pattern;

/** An IP address is PII: never logged. */
@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({@JsonSubTypes.Type(FactIp.Exact.class), @JsonSubTypes.Type(Approximated.class)})
public sealed interface FactIp permits FactIp.Exact, Approximated {

  @JsonTypeName("exact")
  record Exact(String value) implements FactIp {
    private static final Pattern IP = Pattern.compile("[0-9A-Fa-f.:]{2,45}+");

    public Exact {
      Checks.matches(value, "value", 45, IP);
    }
  }
}
