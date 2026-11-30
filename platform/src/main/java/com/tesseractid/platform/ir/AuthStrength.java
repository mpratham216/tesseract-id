package com.tesseractid.platform.ir;

import java.util.List;

public record AuthStrength(
    String id, Provenance provenance, Fidelity fidelity, List<Combination> allowedCombinations) {

  public AuthStrength {
    Checks.entityId(id);
    Checks.required(provenance, "provenance");
    Checks.required(fidelity, "fidelity");
    allowedCombinations = Checks.list(allowedCombinations, "allowedCombinations");
  }
}
