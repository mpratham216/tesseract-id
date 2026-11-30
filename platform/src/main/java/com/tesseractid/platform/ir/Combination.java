package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.List;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({@JsonSubTypes.Type(Combination.Methods.class), @JsonSubTypes.Type(Opaque.class)})
public sealed interface Combination permits Combination.Methods, Opaque {
  @JsonTypeName("methods")
  record Methods(List<Method> methods) implements Combination {
    public Methods {
      methods = Checks.nonEmpty(methods, "methods");
    }
  }
}
