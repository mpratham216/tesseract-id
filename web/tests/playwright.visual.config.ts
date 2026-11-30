import { defineConfig } from "@playwright/test";
import base from "./playwright.config";

// Visual tests only (`pnpm test:visual`), in the pinned Linux Playwright image.
export default defineConfig({
  ...base,
  testMatch: "visual/**/*.spec.ts",
  testIgnore: [],
  // No platform suffix: Linux image baselines are the only ones.
  snapshotPathTemplate: "{testDir}/{testFileDir}/__screenshots__/{testFileName}/{arg}{ext}",
});
