package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({@JsonSubTypes.Type(FactCountry.Exact.class), @JsonSubTypes.Type(Approximated.class)})
public sealed interface FactCountry permits FactCountry.Exact, Approximated {
  @JsonTypeName("exact")
  record Exact(String value) implements FactCountry {
    public Exact {
      Checks.countryCode(value);
    }
  }
}
