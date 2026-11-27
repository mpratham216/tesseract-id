package com.tesseractid.platform.ir;

import java.util.List;
import java.util.regex.Pattern;

/** The schema keywords record types cannot express. Messages never carry the value. */
final class Checks {

  // possessive runs keep java.util.regex from recursing once per character
  private static final String SEGMENT = "(?:[A-Za-z0-9._~-]++|%[0-9A-F]{2})++";
  private static final Pattern TENANT_ID = Pattern.compile(SEGMENT + "/" + SEGMENT);
  private static final Pattern ENTITY_ID =
      Pattern.compile((SEGMENT + "/").repeat(3) + SEGMENT + "(?::" + SEGMENT + ")*+");
  private static final Pattern TIMESTAMP =
      Pattern.compile(
          "[0-9]{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12][0-9]|3[01])"
              + "T(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]\\.[0-9]{3}Z");
  private static final Pattern DETAIL_CODE = Pattern.compile("[a-z0-9]++(?:-[a-z0-9]++)*+");

  private Checks() {}

  static <T> T required(T value, String name) {
    if (value == null) {
      throw new IrException(name + " is required");
    }
    return value;
  }

  static <T> List<T> list(List<T> value, String name) {
    return List.copyOf(required(value, name));
  }

  static <T> List<T> nonEmpty(List<T> value, String name) {
    if (required(value, name).isEmpty()) {
      throw new IrException(name + " is empty");
    }
    return List.copyOf(value);
  }

  /** Length is checked first, so a pattern never runs on unbounded input. */
  static void matches(String value, String name, int maxLength, Pattern pattern) {
    if (required(value, name).length() > maxLength || !pattern.matcher(value).matches()) {
      throw new IrException(name + " is malformed");
    }
  }

  static void tenantId(String value) {
    matches(value, "TenantId", 512, TENANT_ID);
  }

  static void entityId(String value) {
    matches(value, "EntityId", 2048, ENTITY_ID);
  }

  static void timestamp(String value) {
    matches(value, "Timestamp", 24, TIMESTAMP);
  }

  static void detailCode(String value) {
    matches(value, "DetailCode", 64, DETAIL_CODE);
  }

  static void irVersion(String value) {
    if (!"0.1".equals(value)) {
      throw new IrException("unsupported irVersion");
    }
  }
}
