#!/usr/bin/env node
// PreToolUse hook (Bash and PowerShell): turns CLAUDE.md's git and gate rules into hard blocks.
// Exit 2 blocks the tool call and shows stderr to the agent. Anything unexpected exits 0
// (fail open): CI and code review remain the real gates.
import { execFileSync } from 'node:child_process';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

// Matched only at the start of a command, so text in PR bodies or commit messages does not trip it.
const GATE = /^((\.[\\/])?gradlew(\.bat)?\b|uv\s+(lock|run)\b|pnpm\s+(install|format:check|lint|typecheck|build|test(:\w+)?)\b)/;
const startsWithGate = (piece) => piece.split(/&&|\|\|/).some((s) => GATE.test(s.trim()));
const COMMIT_MESSAGE_FLAG = /^(-m|-F|-am|--message(=.*)?|--file(=.*)?)$/;

function currentBranch(cwd) {
  try {
    return execFileSync('git', ['symbolic-ref', '--short', 'HEAD'], { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
  } catch {
    return null;
  }
}

export function check(command, cwd) {
  const pieces = command.split(';').filter((p) => p.trim());
  if (pieces.length > 1 && pieces.some(startsWithGate)) {
    return 'Gate commands must run one per call, never chained with ";" (it hides failures). See CLAUDE.md, Gates.';
  }
  for (const segment of command.split(/&&|\|\||;|\||\r?\n/)) {
    const words = segment.trim().split(/\s+/);
    // shortcut: only a segment that starts with `git` counts, so `git -C dir push` is not checked.
    if (words[0] !== 'git') continue;
    const verb = words[1];
    const args = words.slice(2);
    if (verb === 'commit') {
      const message = args.findIndex((w) => COMMIT_MESSAGE_FLAG.test(w));
      const flags = message < 0 ? args : args.slice(0, message);
      if (flags.includes('--no-verify') || flags.includes('-n')) return 'Never skip the git hooks (--no-verify).';
    }
    if (verb !== 'push') continue;
    if (args.includes('--no-verify')) return 'Never skip the git hooks (--no-verify).';
    if (args.some((w) => /^(-f|--force(-with-lease|-if-includes)?(=.*)?|\+.*)$/.test(w))) {
      return 'Force-push is not allowed: never rewrite pushed history (QA\'s commit stays). Add a new commit instead.';
    }
    const refspecs = args.filter((w) => !w.startsWith('-')).slice(1);
    if (refspecs.some((r) => /(^|:)(refs\/heads\/)?main$/.test(r))) {
      return 'Nobody pushes to main: push the story branch and open a PR. See docs/process/factory.md.';
    }
    // shortcut: uses the hook's cwd, so `cd other && git push` checks the wrong repo; CI and review still catch it.
    if ((refspecs.length === 0 || refspecs.includes('HEAD')) && currentBranch(cwd) === 'main') {
      return 'You are on main: nobody pushes to main. Create a story branch and open a PR.';
    }
  }
  return null;
}

if (process.argv[1] && resolve(process.argv[1]).toLowerCase() === fileURLToPath(import.meta.url).toLowerCase()) {
  let raw = '';
  process.stdin.on('data', (chunk) => (raw += chunk));
  process.stdin.on('end', () => {
    let reason = null;
    try {
      const input = JSON.parse(raw);
      reason = check(String(input.tool_input?.command ?? ''), input.cwd || process.cwd());
    } catch {
      process.exit(0);
    }
    if (reason) {
      process.stderr.write(`Blocked by .claude/hooks/guard-commands.mjs: ${reason}\n`);
      process.exit(2);
    }
    process.exit(0);
  });
}
