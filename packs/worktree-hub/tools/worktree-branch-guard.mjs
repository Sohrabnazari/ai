#!/usr/bin/env node
/**
 * Stop an agent when the open folder and the checked-out branch are different names.
 *
 * In the bare hub, the folder path under the hub is the branch name.
 * feat/ai-harness/ is branch feat/ai-harness and no other branch.
 * The command asks before it creates a folder or sends the user to another one.
 */
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import path from 'node:path';

const AGENT_PREFIX = /^(?:claude|agents)\//;
const SESSION_SUFFIX = /-[a-f0-9]{6}$/i;
const SHOWN_LIMIT = 15;

/**
 * Raised when the guard cannot apply a choice safely.
 */
export class GuardError extends Error {
  /**
   * @param {string} message
   * @param {number} [exitCode]
   */
  constructor(message, exitCode = 1) {
    super(message);
    this.name = 'GuardError';
    this.exitCode = exitCode;
  }
}

/**
 * Reads one Git command. A non-zero status throws with Git's own message.
 * @param {string} cwd
 * @param {string[]} args
 */
export function runGit(cwd, args) {
  const result = spawnSync('git', args, {
    cwd,
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  if (result.status !== 0) {
    const detail = (result.stderr || result.stdout || '').trim();
    throw new GuardError(detail || `git ${args.join(' ')} failed`);
  }
  return result.stdout.trim();
}

/**
 * Reads one Git command and keeps a failing status for the caller to interpret.
 * @param {string} cwd
 * @param {string[]} args
 */
function runGitAllowFailure(cwd, args) {
  const result = spawnSync('git', args, {
    cwd,
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  return { status: result.status ?? 1, stdout: (result.stdout || '').trim(), stderr: (result.stderr || '').trim() };
}

/**
 * Accepts a branch name that can also be a folder inside the hub.
 * Agent prefixes and hidden hub directories are refused so those checkouts are not created again.
 * @param {string} name
 */
export function isExactHubBranch(name) {
  if (!name || name === '.' || name === '..') return false;
  if (name.startsWith('.') || name.startsWith('-') || name.startsWith('/') || name.endsWith('/')) return false;
  if (name.endsWith('.lock') || name.includes('..') || name.includes('@{')) return false;
  if (/[\s~^:?*[\\]/.test(name)) return false;
  if (AGENT_PREFIX.test(name)) return false;
  const first = name.split('/')[0];
  if (first.startsWith('.') || first === 'copilot-worktrees') return false;
  return true;
}

/**
 * Turns the current agent branch into a hub branch related to that work.
 * A name that still needs a type prefix is returned as a feat/ suggestion.
 * @param {string | null | undefined} currentBranch
 */
export function suggestRelatedBranch(currentBranch) {
  if (!currentBranch) return null;
  const slug = currentBranch.replace(AGENT_PREFIX, '').replace(SESSION_SUFFIX, '');
  if (!slug || slug.startsWith('.') || slug.includes('..')) return null;
  if (!slug.includes('/') && isExactHubBranch(`feat/${slug}`)) return `feat/${slug}`;
  if (isExactHubBranch(slug)) return slug;
  return null;
}

/**
 * Returns the branch this folder is allowed to hold.
 * The hub root and folders outside the hub have no branch of their own.
 * @param {string} hubRoot
 * @param {string} toplevel
 */
export function branchForFolder(hubRoot, toplevel) {
  const relative = path.relative(hubRoot, toplevel);
  if (relative === '') return { place: 'hub-root', branch: '' };
  if (relative.startsWith('..') || path.isAbsolute(relative)) return { place: 'outside', branch: '' };
  return { place: 'folder', branch: relative.split(path.sep).join('/') };
}

/**
 * Finds the hub folder whose path is exactly this branch, when that branch is checked out there.
 * @param {Array<{ worktree: string, branch?: string }>} worktrees
 * @param {string} hubRoot
 * @param {string} branch
 */
export function findOwnedWorktree(worktrees, hubRoot, branch) {
  if (!isExactHubBranch(branch)) return null;
  const expected = path.resolve(hubRoot, ...branch.split('/'));
  return worktrees.find((entry) => entry.branch === branch && path.resolve(entry.worktree) === expected) ?? null;
}

/**
 * Decides whether the agent may edit this folder, and which choice to ask for when it may not.
 */
export function assessWorktreeBranch({
  hubRoot,
  toplevel,
  currentBranch,
  statusLines = [],
  foreignCommits = [],
  worktrees = [],
}) {
  const folder = branchForFolder(hubRoot, toplevel);
  const owned = worktrees.filter((entry) => entry.branch && findOwnedWorktree([entry], hubRoot, entry.branch));
  const suggestion = suggestRelatedBranch(currentBranch);
  const files = statusLines.filter(Boolean);
  const namesMatch = folder.place === 'folder' && folder.branch === currentBranch && isExactHubBranch(folder.branch);

  return {
    ok: namesMatch,
    folder,
    currentBranch: currentBranch || '',
    files,
    foreignCommits,
    suggestion,
    owned,
  };
}

/**
 * Writes the stop message and the two choices the user must answer.
 * @param {ReturnType<typeof assessWorktreeBranch>} report
 * @param {string} toplevel
 */
export function formatStopMessage(report, toplevel) {
  const expected = report.folder.branch || '(no branch belongs to this folder)';
  const checkedOut = report.currentBranch || '(detached HEAD)';
  const lines = [
    'Worktree branch guard: stop.',
    '',
    `Folder: ${toplevel}`,
    `Branch this folder belongs to: ${expected}`,
    `Branch checked out here: ${checkedOut}`,
    '',
    'The folder name and the branch name must be the same. This agent must not edit, commit, or create another checkout until you choose.',
  ];

  if (report.folder.place === 'hub-root') {
    lines.push('This path is the hub root. It is not a branch folder. Open the branch folder, or create one.');
  }
  if (report.folder.place === 'outside') {
    lines.push(
      'This folder is outside the hub. Agent checkouts under .claude/worktrees, .bare.worktrees, and copilot-worktrees stay blocked.'
    );
  }
  if (report.folder.place === 'folder' && !isExactHubBranch(report.folder.branch)) {
    lines.push(`The path ${report.folder.branch} is not a hub branch folder.`);
  }

  lines.push('', 'Changes that are not part of this folder branch:');
  if (!report.files.length && !report.foreignCommits.length) {
    lines.push('- No extra file or commit is waiting. The branch name still does not match the folder.');
  }
  for (const file of report.files.slice(0, SHOWN_LIMIT)) lines.push(`- File: ${file}`);
  if (report.files.length > SHOWN_LIMIT) lines.push(`- ${report.files.length - SHOWN_LIMIT} more files`);
  for (const commit of report.foreignCommits.slice(0, SHOWN_LIMIT)) lines.push(`- Commit: ${commit}`);
  if (report.foreignCommits.length > SHOWN_LIMIT) {
    lines.push(`- ${report.foreignCommits.length - SHOWN_LIMIT} more commits`);
  }

  lines.push(
    '',
    'Choose one:',
    '1. Extra folder. One new folder holds these changes. Its path and its branch are the same name.',
    report.suggestion
      ? `   Suggested name: ${report.suggestion}`
      : '   Pass a name such as feat/short-name, fix/short-name, or chore/short-name.',
    '   npm run ai -- worktree-guard --choice extra-folder --branch <branch> --take-changes --yes',
    '2. Correct worktree. Continue in the folder that already has the branch you want.',
    '   npm run ai -- worktree-guard --choice use-existing --branch <branch> --yes'
  );

  const homes = report.owned.slice(0, SHOWN_LIMIT);
  if (homes.length) {
    lines.push('', 'Folders whose name already matches their branch:');
    for (const entry of homes) lines.push(`- ${entry.branch} at ${entry.worktree}`);
  }

  lines.push('', 'Reply with 1 or 2. Do not keep working in this folder.');
  return lines.join('\n');
}

/**
 * @param {string} cwd
 * @param {(cwd: string, args: string[]) => string} git
 */
function readWorktrees(cwd, git) {
  const output = git(cwd, ['worktree', 'list', '--porcelain']);
  if (!output) return [];
  return output.split('\n\n').flatMap((block) => {
    const entry = {};
    for (const line of block.split('\n').filter(Boolean)) {
      const space = line.indexOf(' ');
      if (space === -1) entry[line] = true;
      else entry[line.slice(0, space)] = line.slice(space + 1);
    }
    if (!entry.worktree) return [];
    const branch = typeof entry.branch === 'string' ? entry.branch.replace(/^refs\/heads\//, '') : '';
    return [{ worktree: entry.worktree, branch }];
  });
}

/**
 * @param {string} toplevel
 * @param {(cwd: string, args: string[]) => string} git
 * @param {string} expectedBranch
 */
function readForeignCommits(toplevel, git, expectedBranch) {
  const candidates = [];
  if (expectedBranch && isExactHubBranch(expectedBranch)) candidates.push(expectedBranch);
  candidates.push('develop');
  for (const base of candidates) {
    const found = runGitAllowFailure(toplevel, ['rev-parse', '--verify', '--quiet', `${base}^{commit}`]);
    if (found.status !== 0) continue;
    const log = git(toplevel, ['log', '--format=%h %s', `${base}..HEAD`]);
    if (!log) return [];
    return log.split('\n').filter(Boolean);
  }
  return [];
}

/**
 * Collects the folder, branch, files, and commits the guard compares.
 * @param {string} cwd
 * @param {(cwd: string, args: string[]) => string} git
 */
export function inspectCheckout(cwd, git = runGit) {
  const toplevel = git(cwd, ['rev-parse', '--show-toplevel']);
  const common = git(toplevel, ['rev-parse', '--git-common-dir']);
  const commonDir = path.resolve(toplevel, common);
  const hubRoot = path.basename(commonDir) === '.bare' ? path.dirname(commonDir) : null;
  if (!hubRoot) {
    return { hubRoot: null, toplevel, report: null };
  }

  const currentBranch = git(toplevel, ['branch', '--show-current']);
  const folder = branchForFolder(hubRoot, toplevel);
  const status = git(toplevel, ['status', '--porcelain']);
  const statusLines = status ? status.split('\n') : [];
  const foreignCommits = readForeignCommits(toplevel, git, folder.branch);
  const worktrees = readWorktrees(toplevel, git);
  const report = assessWorktreeBranch({
    hubRoot,
    toplevel,
    currentBranch,
    statusLines,
    foreignCommits,
    worktrees,
  });
  return { hubRoot, toplevel, report, worktrees };
}

/**
 * Creates the extra folder after the user has chosen it.
 * Uncommitted files move only when takeChanges is set.
 */
function createExtraFolder({ git, hubRoot, toplevel, branch, takeChanges, files }) {
  if (!isExactHubBranch(branch)) {
    throw new GuardError(
      `Branch "${branch || ''}" cannot be a hub folder. Use feat/short-name, fix/short-name, or chore/short-name. The folder and the branch must match, and claude/ or agents/ names stay unused.`
    );
  }
  const target = path.resolve(hubRoot, ...branch.split('/'));
  if (path.relative(hubRoot, target).split(path.sep).join('/') !== branch) {
    throw new GuardError(`Refusing ${target}. That path is not the folder for ${branch}.`);
  }
  if (existsSync(target)) throw new GuardError(`Folder already exists: ${target}`);

  const worktrees = readWorktrees(toplevel, git);
  const home = worktrees.find((entry) => entry.branch === branch);
  if (home) {
    throw new GuardError(
      `Branch ${branch} is already open at ${home.worktree}. Choose use-existing --branch ${branch}.`
    );
  }

  if (files.length && !takeChanges) {
    throw new GuardError(
      'This folder has uncommitted changes. Re-run the extra-folder choice with --take-changes so those files move with the new branch.'
    );
  }

  let stashed = false;
  if (files.length && takeChanges) {
    git(toplevel, ['stash', 'push', '--include-untracked', '-m', `worktree-guard ${branch}`]);
    stashed = true;
  }

  try {
    const exists = runGitAllowFailure(toplevel, ['show-ref', '--verify', '--quiet', `refs/heads/${branch}`]);
    if (exists.status === 0) git(toplevel, ['worktree', 'add', target, branch]);
    else git(toplevel, ['worktree', 'add', '-b', branch, target, 'HEAD']);
    if (stashed) git(target, ['stash', 'pop']);
  } catch (error) {
    if (stashed) {
      try {
        git(toplevel, ['stash', 'pop']);
      } catch {
        throw new GuardError(
          `${error instanceof Error ? error.message : String(error)}\nThe stash "worktree-guard ${branch}" is still in this repository. Apply it before editing.`
        );
      }
    }
    throw error;
  }

  return target;
}

/**
 * Runs the guard for the checkout that contains cwd.
 * Exit 0 means this folder matches its branch.
 * Exit 2 means the agent must stop in this folder.
 * @param {{ cwd?: string, choice?: string, branch?: string, yes?: boolean, takeChanges?: boolean, git?: (cwd: string, args: string[]) => string }} [options]
 */
export function runWorktreeGuard({
  cwd = process.cwd(),
  choice = '',
  branch = '',
  yes = false,
  takeChanges = false,
  git = runGit,
} = {}) {
  let inspected;
  try {
    inspected = inspectCheckout(cwd, git);
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    return { exitCode: 1, text: `Worktree branch guard failed: ${message}` };
  }

  if (!inspected.hubRoot) {
    return {
      exitCode: 0,
      text: 'Worktree branch guard: this checkout is not a bare hub. The folder and branch rule is not applied.',
    };
  }

  const { report, toplevel, hubRoot } = inspected;
  if (!report) return { exitCode: 1, text: 'Worktree branch guard failed: the checkout could not be read.' };
  if (report.ok) {
    return {
      exitCode: 0,
      text: `Worktree branch guard: ${report.folder.branch} is checked out in its own folder.`,
    };
  }

  const question = formatStopMessage(report, toplevel);
  if (!choice || !yes) {
    const pending = choice ? `\n\nThe choice "${choice}" was not applied. Add --yes only after you pick it.` : '';
    return { exitCode: 2, text: `${question}${pending}` };
  }

  try {
    if (choice === 'extra-folder') {
      const target = createExtraFolder({
        git,
        hubRoot,
        toplevel,
        branch,
        takeChanges,
        files: report.files,
      });
      return {
        exitCode: 2,
        text: [
          question,
          '',
          `Extra folder created: ${target}`,
          `Branch ${branch} is checked out there. The folder name and the branch name match.`,
          'Stop in this folder. Continue in the extra folder.',
        ].join('\n'),
      };
    }

    if (choice === 'use-existing') {
      const selected = branch || report.currentBranch;
      const home = selected ? findOwnedWorktree(report.owned, hubRoot, selected) : null;
      if (!home) {
        const belongsHere =
          report.folder.place === 'folder' &&
          isExactHubBranch(report.folder.branch) &&
          path.resolve(hubRoot, ...report.folder.branch.split('/')) === path.resolve(toplevel);
        const hint = belongsHere
          ? `This folder is the home of ${report.folder.branch}, and ${report.currentBranch || 'a detached HEAD'} is checked out instead. Move that work to an extra folder first. This command does not switch the branch.`
          : `No hub folder is named ${selected || 'the current branch'}. Choose an extra folder, or pass --branch for a folder listed above.`;
        return { exitCode: 2, text: `${question}\n\n${hint}` };
      }
      return {
        exitCode: 2,
        text: [
          question,
          '',
          `Correct worktree: ${home.worktree}`,
          `Branch ${home.branch} is checked out there.`,
          'Stop in this folder. Continue in that worktree.',
        ].join('\n'),
      };
    }

    throw new GuardError('Choice must be extra-folder or use-existing.');
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    const exitCode = error instanceof GuardError ? error.exitCode : 1;
    return { exitCode, text: `${question}\n\nWorktree branch guard did not change the checkout: ${message}` };
  }
}

function readCliOptions(argv) {
  const options = { choice: '', branch: '', yes: false, takeChanges: false };
  for (let index = 0; index < argv.length; index += 1) {
    const value = argv[index];
    if (value === '--yes') options.yes = true;
    else if (value === '--take-changes') options.takeChanges = true;
    else if (value === '--choice') options.choice = argv[(index += 1)] || '';
    else if (value === '--branch') options.branch = argv[(index += 1)] || '';
    else if (value === '--help') options.help = true;
    else throw new GuardError(`Unknown option: ${value}`);
  }
  return options;
}

const invokedDirectly =
  process.argv[1] && path.resolve(process.argv[1]) === path.resolve(new URL(import.meta.url).pathname);

if (invokedDirectly) {
  try {
    const options = readCliOptions(process.argv.slice(2));
    if (options.help) {
      console.log(
        'Usage: npm run ai -- worktree-guard [--choice extra-folder|use-existing --branch <branch> --take-changes --yes]'
      );
    } else {
      const result = runWorktreeGuard(options);
      console.log(result.text);
      process.exitCode = result.exitCode;
    }
  } catch (error) {
    console.error(error instanceof Error ? error.message : String(error));
    process.exitCode = error instanceof GuardError ? error.exitCode : 1;
  }
}
