package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.List;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(None.class),
  @JsonSubTypes.Type(Grant.Block.class),
  @JsonSubTypes.Type(Grant.Controls.class),
  @JsonSubTypes.Type(Opaque.class)
})
public sealed interface Grant permits None, Grant.Block, Grant.Controls, Opaque {
  @JsonTypeName("block")
  record Block() implements Grant {}

  @JsonTypeName("controls")
  record Controls(String operator, List<GrantItem> items) implements Grant {
    public Controls {
      Checks.oneOf(operator, "operator", "and", "or");
      items = Checks.nonEmpty(items, "items");
    }
  }
}
