// Run: node --test .claude/hooks/guard-commands.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync, symlinkSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { check } from './guard-commands.mjs';

const repoOn = (branch) => {
  const dir = mkdtempSync(join(tmpdir(), 'guard-'));
  execFileSync('git', ['init', '-q', '-b', branch], { cwd: dir });
  return dir;
};
const onMain = repoOn('main');
const onStory = repoOn('tes-1-story');

test('blocks', () => {
  for (const cmd of [
    'git push origin main',
    'git push origin HEAD:main',
    'git push origin tes-1:refs/heads/main',
    'cd x && git push -u origin main',
    'git push --force origin tes-1-story',
    'git push -f',
    'git push --force-with-lease origin tes-1-story',
    'git push origin +tes-1-story',
    'git push --no-verify origin tes-1-story',
    'git commit --no-verify -m "x"',
    'git commit -n -m "x"',
    'uv run --locked ruff check . ; uv run --locked pytest',
    '.\\gradlew.bat spotlessCheck; .\\gradlew.bat build',
    'pnpm lint; pnpm typecheck',
    'pnpm lint; echo done',
    'uv run --locked ruff check .\nuv run --locked pytest',
    'git commit -m "x" --no-verify',
    'git commit -nm x',
    'git commit -anm x',
    'git -c core.hooksPath=/dev/null commit -m x',
    'git push -uf origin tes-1-story',
    'git push --mirror origin',
    'git push --all origin',
    '& git push origin main',
    'git -C . push origin main',
    'git push origin "main"',
    "git push origin 'HEAD:main'",
    'git push origin main>out.txt',
    'git push origin main>>out.txt',
    'git push origin main2>out.txt HEAD:main',
    'git push origin main&>out.txt',
    'git push origin main<in.txt',
    'git push origin main > out.txt',
    'git push origin main >> out.txt',
    'git push origin main 2> out.txt',
    'git push origin main &> out.txt',
    'git push origin main < in.txt',
    'git push 2>&1 origin main',
    'git push &>out.txt origin main',
    'git push origin "main">out.txt',
  ]) {
    assert.ok(check(cmd, onStory), `should block: ${cmd}`);
  }
  assert.ok(check('git push', onMain), 'plain push on main');
  assert.ok(check('git push origin HEAD', onMain), 'HEAD push on main');
  for (const cmd of ['git push origin 2>&1', 'git push > out.txt', 'git push -q >/dev/null 2>&1']) {
    assert.ok(check(cmd, onMain), `should block on main: ${cmd}`);
  }
});

test('allows', () => {
  for (const cmd of [
    'git push -u origin tes-1-main-thing',
    'git push origin chore/agent-guardrails',
    'git push',
    'git commit -m "fix -n flag; and --no-verify text"',
    'git fetch origin main',
    'git switch main',
    'uv run --locked pytest',
    'cd engine && uv run --locked pytest',
    'echo a; echo b',
    "gh pr create --body-file - <<'EOF'\nIt blocks `;`-chained `uv run`; and git push origin main in prose.\nEOF",
    "cat > f <<'EOF'\nuv run a; uv run b\ngit push origin main\nEOF",
    "$env:JAVA_HOME='C:\\jdk-25'; .\\gradlew.bat spotlessCheck build",
    'cd engine; uv run --locked pytest',
    'git commit -m "fix; uv run now locked"',
    "git commit -m 'Gates green; pnpm lint clean'",
    "git commit -m @'\nuv run x; uv run y --no-verify\n'@",
    'uv run --locked pytest \\\n  -q',
    'git push -u origin tes-1-story 2>&1',
    'git commit --amend --no-edit',
    'git push origin "tes-1-story" > out.txt',
    'git push origin tes-1-x>out.txt',
    'git push origin tes-1-x>main',
    'git push origin tes-1-x 2> main',
    'git push origin main2>out.txt',
    'uv run python -c "print(1);print(2)"',
    'uv run --locked pytest -k "a;b"',
  ]) {
    assert.equal(check(cmd, onStory), null, `should allow: ${cmd}`);
  }
});

test('hook protocol: exit 2 with reason, exit 0 otherwise', () => {
  const script = fileURLToPath(new URL('./guard-commands.mjs', import.meta.url));
  const run = (command) =>
    spawnSync('node', [script], { input: JSON.stringify({ tool_input: { command }, cwd: onStory }), encoding: 'utf8' });
  const blocked = run('git push origin main');
  assert.equal(blocked.status, 2);
  assert.match(blocked.stderr, /Nobody pushes to main/);
  assert.equal(run('git status').status, 0);
  assert.equal(spawnSync('node', [script], { input: 'not json' }).status, 0);
});

test('hook still runs when started through a linked folder', (t) => {
  const tmp = mkdtempSync(join(tmpdir(), 'guard-link-'));
  const link = join(tmp, 'hooks');
  symlinkSync(fileURLToPath(new URL('.', import.meta.url)), link, 'junction');
  // Remove the link so no junction into the repo is left behind; rmSync does not follow links.
  t.after(() => rmSync(tmp, { recursive: true, force: true }));
  const res = spawnSync('node', [join(link, 'guard-commands.mjs')], {
    input: JSON.stringify({ tool_input: { command: 'git push origin main' }, cwd: onStory }),
    encoding: 'utf8',
  });
  assert.equal(res.status, 2);
});
