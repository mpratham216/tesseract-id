package com.tesseractid.platform.ir;

import java.util.regex.Pattern;

public record Domain(
    String id,
    Provenance provenance,
    Fidelity fidelity,
    String name,
    Authentication authentication) {

  private static final Pattern NAME = Pattern.compile("[A-Za-z0-9.-]++");

  public Domain {
    Checks.entityId(id);
    Checks.required(provenance, "provenance");
    Checks.required(fidelity, "fidelity");
    Checks.matches(name, "name", 253, NAME);
    Checks.required(authentication, "authentication");
  }
}
