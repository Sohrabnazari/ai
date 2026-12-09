/**
 * Owner-file scopes. A pattern is a repository-relative file ("src/a.ts"), a directory ending in "/"
 * ("src/"), or a directory followed by "/**". Nothing else is a wildcard: a scope that cannot be read
 * exactly is refused rather than guessed.
 */
export function normalizeScope(pattern: string): { path: string; dir: boolean } {
  const trimmed = pattern.trim();
  if (!trimmed || trimmed.startsWith("/") || trimmed.split("/").includes("..")) {
    throw new Error(`invalid owner file ${pattern}`);
  }
  if (trimmed === "**") return { path: "", dir: true };
  if (trimmed.endsWith("/**")) return { path: `${trimmed.slice(0, -3)}/`, dir: true };
  if (trimmed.endsWith("/")) return { path: trimmed, dir: true };
  if (/[*?[\]]/.test(trimmed)) throw new Error(`unsupported wildcard in owner file ${pattern}`);
  return { path: trimmed, dir: false };
}

export function inScope(file: string, patterns: readonly string[]): boolean {
  return patterns.some((pattern) => {
    const scope = normalizeScope(pattern);
    return scope.dir ? file.startsWith(scope.path) : file === scope.path;
  });
}

/** Two scopes overlap when any file could belong to both. */
export function scopesOverlap(a: readonly string[], b: readonly string[]): boolean {
  for (const left of a.map(normalizeScope)) {
    for (const right of b.map(normalizeScope)) {
      if (left.path === right.path) return true;
      if (left.dir && right.path.startsWith(left.path)) return true;
      if (right.dir && left.path.startsWith(right.path)) return true;
    }
  }
  return false;
}
