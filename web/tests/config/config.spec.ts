import { spawnSync } from "node:child_process";
import { existsSync, readFileSync, rmSync, writeFileSync } from "node:fs";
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
  expect(y).toMatch(/^allowBuilds:/m);
  expect(y).not.toMatch(/^\s+[^\s:#]+:\s*true\s*$/m); // no allowBuilds entry set to true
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

type Msg = { severity: number; ruleId: string | null };
const lint = (file: string) => {
  const r = spawnSync("pnpm", ["exec", "eslint", "--no-ignore", "-f", "json", file], {
    shell: true,
    encoding: "utf8",
  });
  let out: { messages: Msg[] }[] = [];
  try {
    out = JSON.parse(r.stdout || "[]");
  } catch {
    /* lint tool missing: status is non-zero and errors stays empty */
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

// Bypass controls: each must be rejected by the restricted-syntax rule itself (not by a parse error).
const dir = "tests/config/controls";
const REMOTE = [
  "control-remote-reexport-named.ts",
  "control-remote-reexport-all.ts",
  "control-remote-protocol-relative.ts",
  "control-remote-upper.ts",
  "control-remote-dynamic-template.ts",
  ...["js", "jsx", "mjs", "mts"].flatMap((e) => [
    `control-remote-import-ext.${e}`,
    `control-remote-reexport-ext.${e}`,
  ]),
];
const HTML = [
  "control-dangerous-html-ext.jsx",
  ...["js", "mjs", "ts", "mts", "tsx", "jsx"].flatMap((e) => [
    `control-createelement-ident.${e}`,
    `control-createelement-string.${e}`,
  ]),
  ...["tsx", "jsx"].flatMap((e) => [`control-spread-ident.${e}`, `control-spread-string.${e}`]),
];
for (const f of [...REMOTE, ...HTML]) {
  test(`lint bypass control is an error: ${f}`, () => {
    const r = lint(`${dir}/${f}`);
    expect(r.errors.filter((m) => m.ruleId === "no-restricted-syntax").length).toBeGreaterThan(0);
    expect(r.status).not.toBe(0);
  });
}

test("pnpm typecheck covers web/tests (a type error in a spec fails it); controls are excluded", () => {
  test.setTimeout(300_000);
  const tsc = () => spawnSync("pnpm", ["typecheck"], { shell: true, encoding: "utf8", timeout: 120_000 });
  const probe = "tests/config/zz-type-error-probe.spec.ts";
  try {
    writeFileSync(probe, 'export const n: number = "not a number";\n');
    const bad = tsc();
    expect(bad.status, "typecheck must fail on a type error in tests/").not.toBe(0);
    expect(bad.stdout + bad.stderr).toContain("zz-type-error-probe");
  } finally {
    rmSync(probe, { force: true });
  }
  const ok = tsc(); // remote-import controls cannot resolve; they must be excluded
  expect(ok.status, ok.stdout + ok.stderr).toBe(0);
});
