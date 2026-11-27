package com.tesseractid.platform.ir;

import java.util.regex.Pattern;

/** Identifies one IR document, not a state (ADR-0007 rule 6). */
public record SnapshotRef(String snapshotId, String irVersion, String contentHash) {

  private static final Pattern SNAPSHOT_ID = Pattern.compile("[A-Za-z0-9._~-]++");
  private static final Pattern CONTENT_HASH = Pattern.compile("sha256:[0-9a-f]{64}");

  public SnapshotRef {
    Checks.matches(snapshotId, "snapshotId", 128, SNAPSHOT_ID);
    Checks.irVersion(irVersion);
    Checks.matches(contentHash, "contentHash", 71, CONTENT_HASH);
  }
}
