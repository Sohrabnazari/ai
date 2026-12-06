import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import test from 'node:test';

import {
  assessWorktreeBranch,
  formatStopMessage,
  isExactHubBranch,
  runWorktreeGuard,
  suggestRelatedBranch,
} from './worktree-branch-guard.mjs';

test('hub branch names match folder names and reject agent checkouts', () => {
  assert.equal(isExactHubBranch('feat/ai-harness'), true);
  assert.equal(isExactHubBranch('develop'), true);
  assert.equal(isExactHubBranch('claude/session'), false);
  assert.equal(isExactHubBranch('agents/task'), false);
  assert.equal(isExactHubBranch('.claude/worktrees/session'), false);
  assert.equal(suggestRelatedBranch('claude/jenkinsfile-changes-review-d49136'), 'feat/jenkinsfile-changes-review');
  assert.equal(suggestRelatedBranch('fix/product-api'), 'fix/product-api');
});

test('a folder on another branch stops and names both choices', () => {
  const report = assessWorktreeBranch({
    hubRoot: '/hub',
    toplevel: '/hub/feat/ai-harness',
    currentBranch: 'claude/session-abc123',
    statusLines: ['?? note.txt'],
    foreignCommits: ['abc1234 foreign change'],
    worktrees: [
      { worktree: '/hub/develop', branch: 'develop' },
      { worktree: '/hub/feat/ai-harness', branch: 'claude/session-abc123' },
    ],
  });

  assert.equal(report.ok, false);
  assert.equal(report.suggestion, 'feat/session');
  const text = formatStopMessage(report, '/hub/feat/ai-harness');
  assert.match(text, /Worktree branch guard: stop/);
  assert.match(text, /feat\/ai-harness/);
  assert.match(text, /claude\/session-abc123/);
  assert.match(text, /note\.txt/);
  assert.match(text, /foreign change/);
  assert.match(text, /Extra folder/);
  assert.match(text, /Correct worktree/);
  assert.match(text, /develop at \/hub\/develop/);
});

test('the same folder and branch is allowed to continue', () => {
  const report = assessWorktreeBranch({
    hubRoot: '/hub',
    toplevel: '/hub/feat/ai-harness',
    currentBranch: 'feat/ai-harness',
    worktrees: [{ worktree: '/hub/feat/ai-harness', branch: 'feat/ai-harness' }],
  });
  assert.equal(report.ok, true);
});

/**
 * Runs Git with a fixed author so the fixture commits do not depend on the developer config.
 * @param {string} cwd
 * @param {string[]} args
 */
function git(cwd, args) {
  const result = spawnSync('git', ['-c', 'user.name=Guard Test', '-c', 'user.email=guard@example.com', ...args], {
    cwd,
    encoding: 'utf8',
  });
  if (result.status !== 0) throw new Error((result.stderr || result.stdout || 'git failed').trim());
  return result.stdout.trim();
}

test('the guard blocks a mismatched folder until the user picks an extra folder or an existing one', () => {
  const root = mkdtempSync(path.join(tmpdir(), 'worktree-guard-'));
  try {
    const seed = path.join(root, 'seed');
    const hub = path.join(root, 'hub');
    mkdirSync(seed);
    mkdirSync(hub);
    git(seed, ['init', '-b', 'develop']);
    git(seed, ['commit', '--allow-empty', '-m', 'init']);
    git(seed, ['clone', '--bare', seed, path.join(hub, '.bare')]);
    git(hub, ['--git-dir=.bare', 'worktree', 'add', path.join(hub, 'develop'), 'develop']);
    git(hub, ['--git-dir=.bare', 'worktree', 'add', '-b', 'feat/demo', path.join(hub, 'feat/demo'), 'develop']);

    const demo = path.join(hub, 'feat/demo');
    const matching = runWorktreeGuard({ cwd: demo });
    assert.equal(matching.exitCode, 0);
    assert.match(matching.text, /feat\/demo/);

    git(demo, ['checkout', '-b', 'claude/session-abc123']);
    writeFileSync(path.join(demo, 'committed.txt'), 'saved\n');
    git(demo, ['add', 'committed.txt']);
    git(demo, ['commit', '-m', 'foreign change']);
    writeFileSync(path.join(demo, 'note.txt'), 'foreign\n');

    const blocked = runWorktreeGuard({ cwd: demo });
    assert.equal(blocked.exitCode, 2);
    assert.match(blocked.text, /Branch this folder belongs to: feat\/demo/);
    assert.match(blocked.text, /claude\/session-abc123/);
    assert.match(blocked.text, /note\.txt/);
    assert.match(blocked.text, /foreign change/);
    assert.equal(existsSync(path.join(hub, 'feat/session')), false);

    const notYet = runWorktreeGuard({ cwd: demo, choice: 'extra-folder', branch: 'feat/session' });
    assert.equal(notYet.exitCode, 2);
    assert.match(notYet.text, /was not applied/);
    assert.equal(existsSync(path.join(hub, 'feat/session')), false);

    const created = runWorktreeGuard({
      cwd: demo,
      choice: 'extra-folder',
      branch: 'feat/session',
      yes: true,
      takeChanges: true,
    });
    assert.equal(created.exitCode, 2);
    assert.match(created.text, /Extra folder created/);
    assert.equal(readFileSync(path.join(hub, 'feat/session/note.txt'), 'utf8'), 'foreign\n');
    assert.equal(readFileSync(path.join(hub, 'feat/session/committed.txt'), 'utf8'), 'saved\n');
    assert.equal(existsSync(path.join(demo, 'note.txt')), false);
    assert.equal(git(path.join(hub, 'feat/session'), ['branch', '--show-current']), 'feat/session');

    const opened = runWorktreeGuard({ cwd: path.join(hub, 'feat/session') });
    assert.equal(opened.exitCode, 0);

    const existing = runWorktreeGuard({
      cwd: demo,
      choice: 'use-existing',
      branch: 'feat/session',
      yes: true,
    });
    assert.equal(existing.exitCode, 2);
    assert.match(existing.text, /Stop in this folder/);
    assert.ok(existing.text.includes(path.join(hub, 'feat/session')));

    const stay = runWorktreeGuard({ cwd: demo, choice: 'use-existing', branch: 'feat/demo', yes: true });
    assert.equal(stay.exitCode, 2);
    assert.match(stay.text, /does not switch the branch/);

    const plain = mkdtempSync(path.join(root, 'plain-'));
    git(plain, ['init']);
    const normalClone = runWorktreeGuard({ cwd: plain });
    assert.equal(normalClone.exitCode, 0);
    assert.match(normalClone.text, /not a bare hub/);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
});
