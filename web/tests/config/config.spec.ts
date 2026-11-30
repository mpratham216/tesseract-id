import { spawnSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

// Run from web/ (playwright's cwd).
// Tests here share the disk (probe file, storybook output), so opt out of fullyParallel.
// "default", not "serial": serial would skip the remaining tests after the first failure.
test.describe.configure({ mode: "default" });

const probe = "tests/config/zz-type-error-probe.spec.ts";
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
  expect(y).not.toMatch(/dangerouslyAllowAllBuilds:\s*true/i);
  expect(y).toMatch(/^allowBuilds:/m);
  expect(allowsABuild(y), "an allowBuilds entry is true").toBe(false);
});

// True when allowBuilds enables any package, in block or flow (inline map) style.
const allowsABuild = (yaml: string) => {
  const y = yaml.replace(/#.*$/gm, "");
  return (
    /^\s+["']?[^\s:"']+["']?\s*:\s*true\s*$/im.test(y) || /allowBuilds\s*:\s*\{[^}]*:\s*["']?true\b/i.test(y)
  );
};
test("allowBuilds check catches block and flow style true", () => {
  expect(allowsABuild("allowBuilds:\n  x: true\n")).toBe(true);
  expect(allowsABuild("allowBuilds: {x: true}\n")).toBe(true);
  expect(allowsABuild("allowBuilds: { esbuild: false, x: true }\n")).toBe(true);
  for (const v of ["True", "TRUE"]) {
    expect(allowsABuild(`allowBuilds:\n  x: ${v}\n`), v).toBe(true);
    expect(allowsABuild(`allowBuilds: {x: ${v}}\n`), v).toBe(true);
  }
  expect(allowsABuild("allowBuilds:\n  esbuild: false\n")).toBe(false);
  expect(allowsABuild("allowBuilds: {esbuild: false}\n")).toBe(false);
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
const dir = "tests/config/controls";
const controls = readdirSync(dir)
  .filter((f) => f.startsWith("control-"))
  .sort();
const isClean = (f: string) => f.startsWith("control-clean");
type FileResult = { filePath: string; messages: Msg[] };
const baseName = (path: string) => path.replace(/\\/g, "/").split("/").pop()!;

// Problems for one listed control in the JSON output of the single batched run (empty = as expected).
const lintProblems = (f: string, results: FileResult[]): string[] => {
  const mine = results.filter((r) => baseName(r.filePath) === f);
  if (mine.length !== 1) return [`listed ${f} appears ${mine.length} times in the eslint output, not once`];
  const errors = mine[0].messages.filter((m) => m.severity === 2);
  if (isClean(f)) return errors.map((m) => `clean control has an error: ${m.ruleId}`);
  return errors.some((m) => m.ruleId === "no-restricted-syntax") ? [] : ["no no-restricted-syntax error"];
};

test("lint controls cover every needed case", () => {
  expect(controls.length).toBeGreaterThanOrEqual(60);
  for (const ext of ["cts", "cjs"])
    expect(
      controls.some((f) => f.endsWith(`.${ext}`)),
      ext,
    ).toBe(true);
  for (const f of ["control-clean.tsx", "control-dangerous-html.tsx", "control-remote-import.ts"])
    expect(controls).toContain(f);
});

// One ESLint spawn over every control (CI minutes), with one soft assertion per file.
test("lint controls: one batched eslint run, every file as expected", () => {
  test.setTimeout(300_000);
  const r = spawnSync(
    "pnpm",
    ["exec", "eslint", "--no-ignore", "-f", "json", ...controls.map((f) => `${dir}/${f}`)],
    { shell: true, encoding: "utf8", maxBuffer: 64 * 1024 * 1024, timeout: 240_000 },
  );
  // 1 = lint errors found; 2 (crash, bad config) or null (killed) must not pass as "controls failed".
  expect(r.status, r.stderr).toBe(1);
  const results: FileResult[] = JSON.parse(r.stdout);
  expect(results.length, "eslint reported a different number of files than listed").toBe(controls.length);
  for (const f of controls) expect.soft(lintProblems(f, results), f).toEqual([]);
});

test("control: a listed file missing from (or doubled in) the eslint output fails", () => {
  const bad = { severity: 2, ruleId: "no-restricted-syntax" };
  const entry = (f: string) => ({ filePath: `C:\\x\\${f}`, messages: isClean(f) ? [] : [bad] });
  const full = controls.map(entry);
  expect(controls.flatMap((f) => lintProblems(f, full))).toEqual([]);
  // Every listed file, the clean ones included: absence must never read as "0 errors".
  for (const f of controls) {
    const without = full.filter((r) => baseName(r.filePath) !== f);
    expect(lintProblems(f, without), `missing ${f}`).not.toEqual([]);
    expect(lintProblems(f, [...full, entry(f)]), `doubled ${f}`).not.toEqual([]);
    // The wrong result for a listed file fails too.
    const messages = isClean(f) ? [bad] : [{ severity: 2, ruleId: "no-unused-vars" }];
    expect(lintProblems(f, [{ filePath: f, messages }]), `wrong result ${f}`).not.toEqual([]);
  }
});

test("pnpm typecheck covers web/tests (a type error in a spec fails it); controls are excluded", () => {
  test.setTimeout(300_000);
  const tsc = () => spawnSync("pnpm", ["typecheck"], { shell: true, encoding: "utf8", timeout: 120_000 });
  // A killed run can leave the probe behind; it is inside tsconfig's include.
  rmSync(probe, { force: true });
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
