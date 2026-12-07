import { spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { expect, test } from "@playwright/test";

// VS-A1 plan section 6, tests 15 and 16 (seam S6). Run from web/ (playwright's cwd).

const pkg = () => JSON.parse(readFileSync("package.json", "utf8"));

test("Hey API is a dev-only exact pin (0.99.0) with its scripts and config", () => {
  const p = pkg();
  expect(p.devDependencies?.["@hey-api/openapi-ts"]).toBe("0.99.0");
  expect(p.dependencies?.["@hey-api/openapi-ts"]).toBeUndefined();
  expect(p.scripts?.["generate:api"], "script generate:api").toBeTruthy();
  expect(p.scripts?.["test:stack"], "script test:stack").toMatch(
    /playwright test -c tests\/playwright\.stack\.config\.ts/,
  );
  expect(existsSync("openapi-ts.config.ts")).toBe(true);
});

const files = (dir: string, base = dir): Record<string, string> =>
  Object.fromEntries(
    readdirSync(dir).flatMap((name) => {
      const full = join(dir, name);
      return statSync(full).isDirectory()
        ? Object.entries(files(full, base))
        : [[full.slice(base.length + 1).replaceAll("\\", "/"), readFileSync(full, "utf8")]];
    }),
  );

test("regenerating the client gives exactly the committed web/src/api/generated", () => {
  test.setTimeout(180_000);
  const out = mkdtempSync(join(tmpdir(), "tesseract-api-"));
  try {
    // No shell, so a space in the temp path survives; the bin runs under node (Windows has only .cmd shims).
    const bin = "node_modules/@hey-api/openapi-ts/bin/run.js";
    const r = spawnSync(process.execPath, [bin, "-o", out], {
      encoding: "utf8",
      timeout: 150_000,
    });
    expect(r.status, r.stdout + r.stderr).toBe(0);
    const committed = files("src/api/generated");
    expect(Object.keys(committed).length, "committed client is empty").toBeGreaterThan(0);
    expect(files(out)).toEqual(committed);
  } finally {
    rmSync(out, { recursive: true, force: true });
  }
});
