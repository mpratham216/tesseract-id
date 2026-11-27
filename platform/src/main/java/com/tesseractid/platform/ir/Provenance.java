package com.tesseractid.platform.ir;

import java.util.regex.Pattern;

public record Provenance(
    String connector,
    String connectorVersion,
    String operation,
    String retrievedAt,
    String rawHash) {

  private static final Pattern CONNECTOR = Pattern.compile("[a-z][a-z0-9-]*+");
  private static final Pattern VERSION = Pattern.compile("[0-9]++\\.[0-9]++\\.[0-9]++");
  private static final Pattern OPERATION =
      Pattern.compile("(?:/(?:[A-Za-z0-9._~$-]++|\\{[A-Za-z]++\\}))++");
  private static final Pattern RAW_HASH = Pattern.compile("v1:[0-9a-f]{64}");

  public Provenance {
    Checks.matches(connector, "connector", 32, CONNECTOR);
    Checks.matches(connectorVersion, "connectorVersion", 32, VERSION);
    Checks.matches(operation, "operation", 256, OPERATION);
    Checks.timestamp(retrievedAt);
    Checks.matches(rawHash, "rawHash", 67, RAW_HASH);
  }
}
