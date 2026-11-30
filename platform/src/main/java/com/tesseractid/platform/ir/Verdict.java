package com.tesseractid.platform.ir;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import com.fasterxml.jackson.annotation.JsonTypeName;
import java.util.List;

@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "result")
@JsonSubTypes({
  @JsonSubTypes.Type(Verdict.PASS.class),
  @JsonSubTypes.Type(Verdict.FAIL.class),
  @JsonSubTypes.Type(Verdict.RISK.class)
})
public sealed interface Verdict {
  @JsonTypeName("PASS")
  record PASS(String irVersion, SnapshotRef snapshotRef, List<String> proofRefs)
      implements Verdict {
    public PASS {
      Checks.irVersion(irVersion);
      Checks.required(snapshotRef, "snapshotRef");
      proofRefs = Checks.nonEmpty(proofRefs, "proofRefs");
      proofRefs.forEach(Checks::artifactRef);
    }
  }

  @JsonTypeName("FAIL")
  record FAIL(String irVersion, SnapshotRef snapshotRef, String counterexampleRef)
      implements Verdict {
    public FAIL {
      Checks.irVersion(irVersion);
      Checks.required(snapshotRef, "snapshotRef");
      Checks.artifactRef(counterexampleRef);
    }
  }

  @JsonTypeName("RISK")
  record RISK(
      String irVersion,
      SnapshotRef snapshotRef,
      List<String> reasons,
      List<ApproximationRef> approximations)
      implements Verdict {
    public RISK {
      Checks.irVersion(irVersion);
      Checks.required(snapshotRef, "snapshotRef");
      reasons = Checks.nonEmpty(reasons, "reasons");
      reasons.forEach(r -> Checks.oneOf(r, "reason", "approximationUsed", "unintendedLoss"));
      approximations = Checks.list(approximations, "approximations");
    }
  }
}
