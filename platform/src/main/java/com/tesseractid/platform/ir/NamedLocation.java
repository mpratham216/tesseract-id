package com.tesseractid.platform.ir;

public record NamedLocation(
    String id, Provenance provenance, Fidelity fidelity, LocationDefinition definition) {

  public NamedLocation {
    Checks.entityId(id);
    Checks.required(provenance, "provenance");
    Checks.required(fidelity, "fidelity");
    Checks.required(definition, "definition");
  }
}
