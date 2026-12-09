/**
 * Command policy. Commands are argv arrays, never shell strings, so there is no quoting or
 * metacharacter surface; the policy decides only which programs (and optionally which first
 * argument) may run. Network, filesystem and resource limits are the sandbox's job, not this one's.
 */
export interface CommandPolicy {
  /** program name -> allowed first arguments, or "*" for any. */
  allow: Record<string, readonly string[] | "*">;
}

export const defaultPolicy: CommandPolicy = {
  allow: {
    node: "*",
    npm: ["test", "run", "ci"],
    pnpm: ["test", "run", "install", "lint", "type-check"],
    python3: "*",
    pytest: "*",
    ls: "*",
    cat: "*",
    true: "*",
  },
};

export class PolicyError extends Error {}

export function checkCommand(policy: CommandPolicy, argv: readonly string[]): void {
  const [program, first] = argv;
  if (!program) throw new PolicyError("empty command");
  if (program.includes("/")) throw new PolicyError(`program must be a bare name, got ${program}`);
  const rule = policy.allow[program];
  if (!rule) throw new PolicyError(`program ${program} is not allowlisted`);
  if (rule !== "*" && (first === undefined || !rule.includes(first))) {
    throw new PolicyError(`${program} ${first ?? ""} is not allowlisted`);
  }
  for (const arg of argv) {
    if (arg.includes("\0")) throw new PolicyError("NUL byte in argument");
  }
}
