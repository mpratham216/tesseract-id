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
let status: number | null = null;
const errorsBy = new Map<string, Msg[]>();

// One ESLint spawn over every control (JSON output); each control is asserted per file below.
test.beforeAll(() => {
  const r = spawnSync(
    "pnpm",
    ["exec", "eslint", "--no-ignore", "-f", "json", ...controls.map((f) => `${dir}/${f}`)],
    {
      shell: true,
      encoding: "utf8",
      maxBuffer: 64 * 1024 * 1024,
    },
  );
  status = r.status;
  let out: { filePath: string; messages: Msg[] }[] = [];
  try {
    out = JSON.parse(r.stdout || "[]");
  } catch {
    /* lint tool missing: no entries, every control test fails */
  }
  for (const f of out) {
    const name = f.filePath.replace(/\\/g, "/").split("/").pop()!;
    errorsBy.set(
      name,
      f.messages.filter((m) => m.severity === 2),
    );
  }
});

test("lint controls cover every needed case", () => {
  expect(controls.length).toBeGreaterThanOrEqual(60);
  for (const ext of ["cts", "cjs"])
    expect(
      controls.some((f) => f.endsWith(`.${ext}`)),
      ext,
    ).toBe(true);
});

for (const f of controls) {
  test(`lint control: ${f}`, () => {
    const errors = errorsBy.get(f);
    expect(errors, `eslint produced no result for ${f}`).toBeDefined();
    if (isClean(f)) {
      expect(errors).toEqual([]);
    } else {
      expect(errors!.filter((m) => m.ruleId === "no-restricted-syntax").length).toBeGreaterThan(0);
      expect(status).not.toBe(0);
    }
  });
}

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
