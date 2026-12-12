#!/usr/bin/env node
// PreToolUse hook (Bash and PowerShell): turns CLAUDE.md's git and gate rules into hard blocks.
// Exit 2 blocks the tool call and shows stderr to the agent. Anything unexpected exits 0
// (fail open): CI and code review remain the real gates.
import { execFileSync } from 'node:child_process';
import { realpathSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

// Matched only at the start of a command, after quoted text is removed.
const GATE = /^((\.[\\/])?gradlew(\.bat)?\b|uv\s+(lock|run)\b|pnpm\s+(install|format:check|lint|typecheck|build|test(:\w+)?)\b)/;
const startsWithGate = (piece) => piece.split(/&&|\|\|/).some((s) => GATE.test(s.trim()));

// Drops heredoc bodies, PowerShell here-strings, quoted text with spaces and line continuations,
// so commit messages and PR bodies never count as commands. A quoted single word ("main") keeps
// its value, so quoting a refspec or path does not hide it.
const unquote = (cmd) =>
  cmd
    .replace(/<<-?\s*(['"]?)(\w+)\1[^\n]*\n[\s\S]*?\n\s*\2(?=\s|$)/g, '')
    .replace(/@'[\s\S]*?'@|@"[\s\S]*?"@/g, '""')
    .replace(/"([^"\s\\;&|<>]*)"|'([^'\s;&|<>]*)'/g, '$1$2')
    .replace(/"(?:\\.|[^"\\])*"|'[^']*'/g, '""')
    .replace(/[\\`]\r?\n/g, ' ');

// A redirection and its target (`>f`, `>> f`, `2>&1`, `&>f`, `<f`) ends the word before it and is not
// a git argument. Digits are a file descriptor only as a whole word (`main2>f` pushes `main2`).
const REDIRECT = /(?:(?<![^\s;&|])(?:\d+|\*)|&)?[<>]+[&|]?[ \t]*[^\s;&|<>()]*/g;

function currentBranch(cwd) {
  try {
    return execFileSync('git', ['symbolic-ref', '--short', 'HEAD'], { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
  } catch {
    return null;
  }
}

const NO_VERIFY = 'Never skip the git hooks (--no-verify, core.hooksPath).';

export function check(command, cwd) {
  const text = unquote(command).replace(REDIRECT, ' ');
  // A gate is fine as the last piece (setup such as `$env:JAVA_HOME=...; .\gradlew.bat build`);
  // a gate followed by anything else hides its exit code.
  const pieces = text.split(/;|\r?\n/).filter((p) => p.trim());
  if (pieces.slice(0, -1).some(startsWithGate)) {
    return 'A gate command followed by ";" or a new line hides its failure: run each gate in its own call. Setup before a gate is fine. See CLAUDE.md, Gates.';
  }
  for (const segment of text.split(/&&|\|\||;|\||&|\r?\n/)) {
    const words = segment.trim().split(/\s+/);
    if (words[0] !== 'git') continue;
    let i = 1;
    let dir = cwd;
    while (words[i]?.startsWith('-')) {
      if (words[i] === '-C') dir = resolve(cwd, words[++i] ?? '.');
      else if (words[i] === '-c' && /^core\.hookspath=/i.test(words[++i] ?? '')) return NO_VERIFY;
      i++;
    }
    const verb = words[i];
    const args = words.slice(i + 1);
    const shortFlag = (letter) => args.some((w) => /^-[a-zA-Z]+$/.test(w) && w.includes(letter));
    if (verb === 'commit' && (args.includes('--no-verify') || shortFlag('n'))) return NO_VERIFY;
    if (verb !== 'push') continue;
    if (args.includes('--no-verify')) return NO_VERIFY;
    if (shortFlag('f') || args.some((w) => /^(--force(-with-lease|-if-includes)?(=.*)?|\+.*)$/.test(w))) {
      return 'Force-push is not allowed: never rewrite pushed history (QA\'s commit stays). Add a new commit instead.';
    }
    if (args.includes('--mirror') || args.includes('--all')) {
      return '--mirror and --all push main too: push only the story branch.';
    }
    const refspecs = args.filter((w) => !w.startsWith('-')).slice(1);
    if (refspecs.some((r) => /(^|:)(refs\/heads\/)?main$/.test(r))) {
      return 'Nobody pushes to main: push the story branch and open a PR. See docs/process/factory.md.';
    }
    // shortcut: a plain push is checked against the hook's cwd (or -C), so `cd other && git push` checks the wrong repo; CI and review still catch it.
    if ((refspecs.length === 0 || refspecs.includes('HEAD')) && currentBranch(dir) === 'main') {
      return 'You are on main: nobody pushes to main. Create a story branch and open a PR.';
    }
  }
  return null;
}

// Node loads the main module by its real path, so compare real paths: a linked folder must still run the hook.
const isMain = () => {
  try {
    return realpathSync(process.argv[1]).toLowerCase() === realpathSync(fileURLToPath(import.meta.url)).toLowerCase();
  } catch {
    return false;
  }
};

if (process.argv[1] && isMain()) {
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
