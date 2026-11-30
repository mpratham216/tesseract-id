package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.regex.Pattern;

/** A free vendor string, not an enum. */
@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(FactDeviceText.Exact.class),
  @JsonSubTypes.Type(Approximated.class)
})
public sealed interface FactDeviceText permits FactDeviceText.Exact, Approximated {

  @JsonTypeName("exact")
  record Exact(String value) implements FactDeviceText {
    // printable ASCII without '@'
    private static final Pattern TEXT = Pattern.compile("[ -?A-~]++");

    public Exact {
      Checks.matches(value, "value", 64, TEXT);
    }
  }
}
