package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.List;
import java.util.Optional;

/** One item per entity type per tenant. Absence is a fact only when complete. */
@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "kind")
@JsonSubTypes({
  @JsonSubTypes.Type(Coverage.Complete.class),
  @JsonSubTypes.Type(Coverage.Incomplete.class)
})
public sealed interface Coverage {

  @JsonTypeName("complete")
  record Complete(String tenant, EntityType entityType, Optional<List<MemberKind>> memberKinds)
      implements Coverage {
    public Complete {
      Checks.tenantId(tenant);
      Checks.required(entityType, "entityType");
      memberKinds =
          Checks.required(memberKinds, "memberKinds")
              .map(kinds -> Checks.nonEmpty(kinds, "memberKinds"));
    }
  }

  @JsonTypeName("incomplete")
  record Incomplete(String tenant, EntityType entityType, Reason reason) implements Coverage {
    public Incomplete {
      Checks.tenantId(tenant);
      Checks.required(entityType, "entityType");
      Checks.required(reason, "reason");
    }
  }
}
