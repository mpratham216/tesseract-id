import { spawnSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

// Run from web/ (playwright's cwd).
const read = (p: string) => readFileSync(p, "utf8");
const pkg = () => JSON.parse(read("package.json"));
const EXACT = /^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?$/;

test("scripts for every gate exist", () => {
  const s = pkg().scripts ?? {};
  for (const k of ["format:check", "lint", "typecheck", "build", "preview", "test:e2e", "storybook:build"]) {
    expect(s[k], `script ${k}`).toBeTruthy();
  }
});

test("every dependency is an exact pin; packageManager is pinned pnpm; TypeScript 6.0.x", () => {
  const p = pkg();
  const all: Record<string, string> = { ...p.dependencies, ...p.devDependencies };
  expect(Object.keys(all).length).toBeGreaterThan(0);
  for (const [name, v] of Object.entries(all)) expect(v, name).toMatch(EXACT);
  expect(p.packageManager).toMatch(/^pnpm@\d+\.\d+\.\d+/);
  expect(all.typescript).toMatch(/^6\.0\./);
  expect(existsSync("pnpm-lock.yaml")).toBe(true);
});

test("pnpm settings: 7-day release age, no-downgrade, build scripts blocked", () => {
  const y = read("pnpm-workspace.yaml");
  expect(y).toMatch(/^minimumReleaseAge:\s*10080\s*$/m); // minutes = 7 days
  expect(y).toMatch(/^trustPolicy:\s*no-downgrade\s*$/m);
  expect(y).not.toMatch(/dangerouslyAllowAllBuilds:\s*true/);
  expect(y).toMatch(/^(onlyBuiltDependencies|ignoredBuiltDependencies):/m);
});

test("tsconfig is strict", () => {
  expect(read("tsconfig.json")).toMatch(/"strict"\s*:\s*true/);
});

test("storybook telemetry is off", () => {
  const main = [".storybook/main.ts", ".storybook/main.js"].find(existsSync);
  expect(main, ".storybook/main.ts").toBeTruthy();
  expect(read(main!)).toMatch(/disableTelemetry\s*:\s*true/);
});

test("storybook builds", () => {
  test.setTimeout(300_000);
  const r = spawnSync("pnpm", ["storybook:build"], { shell: true, encoding: "utf8", timeout: 240_000 });
  expect(r.status, r.stdout + r.stderr).toBe(0);
  expect(existsSync("storybook-static/index.html")).toBe(true);
});

type Msg = { severity: number };
const lint = (file: string) => {
  const r = spawnSync("pnpm", ["exec", "eslint", "--no-ignore", "-f", "json", file], {
    shell: true,
    encoding: "utf8",
  });
  let out: { messages: Msg[] }[] = [];
  try {
    out = JSON.parse(r.stdout || "[]");
  } catch {
    /* eslint not installed: status is non-zero and errors stays empty */
  }
  const errors = out.flatMap((f) => f.messages).filter((m) => m.severity === 2);
  return { status: r.status, errors };
};

test("lint control: dangerouslySetInnerHTML is an error", () => {
  const r = lint("tests/config/controls/control-dangerous-html.tsx");
  expect(r.errors.length).toBeGreaterThan(0);
  expect(r.status).not.toBe(0);
});

test("lint control: remote URL import is an error", () => {
  const r = lint("tests/config/controls/control-remote-import.ts");
  expect(r.errors.length).toBeGreaterThan(0);
  expect(r.status).not.toBe(0);
});

test("lint control: clean file has 0 errors", () => {
  const r = lint("tests/config/controls/control-clean.tsx");
  expect(r.status).toBe(0);
  expect(r.errors).toEqual([]);
});
