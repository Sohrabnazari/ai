import { execFileSync } from "node:child_process";
import { join } from "node:path";
import {
  type AutonomyPolicy,
  CAPABILITIES,
  evaluate,
  PolicyError,
  snapshot,
  snapshotIntact,
} from "../src/domain/policy.js";

const kit = join(__dirname, "..", "..");

/** Runs the kit's Python engine on the same inputs. */
function python(chains: AutonomyPolicy[][], actor: string) {
  const script = `
import json, sys
sys.path.insert(0, ${JSON.stringify(join(kit, "tools"))})
import platform_policy as p
chains, actor = json.load(sys.stdin), ${JSON.stringify(actor)}
out = []
for chain in chains:
    try:
        out.append({"evals": [p.evaluate(chain, c, actor=actor) for c in p.CAPABILITIES], "snapshot": p.snapshot(chain, actor=actor)})
    except p.PolicyError as e:
        out.append({"error": str(e)})
print(json.dumps(out))
`;
  return JSON.parse(
    execFileSync("python3", ["-I", "-c", script], { input: JSON.stringify(chains) }).toString(),
  );
}

const chains: AutonomyPolicy[][] = [
  [],
  [{ id: "org", version: 1, scope: "organization", operating_mode: "hybrid", autonomy_level: "supervised" }],
  [
    {
      id: "acme-org",
      version: 1,
      scope: "organization",
      operating_mode: "hybrid",
      capabilities: {
        "pull_request.merge": "approval",
        "deployment.production": "deny",
        "policy.modify": "deny",
      },
    },
    { id: "hybrid-semi-autonomous", version: 1, scope: "project", autonomy_level: "semi_autonomous" },
  ],
  [
    { id: "o", version: 2, scope: "organization", autonomy_level: "highly_autonomous" },
    { id: "p", version: 1, scope: "project", operating_mode: "monitoring" },
    {
      id: "t",
      version: 3,
      scope: "task",
      capabilities: { "deployment.production": "allow", "git.push": "allow" },
    },
  ],
  [{ id: "o", version: 1, scope: "organization", capabilities: { "deployment.production": "allow" } }],
  [
    { id: "t", version: 1, scope: "task" },
    { id: "o", version: 1, scope: "organization" },
  ],
  [{ id: "bad", version: 1, scope: "organization", capabilities: { "made.up": "allow" } as never }],
];

describe.each(["agent", "human"])("parity with tools/platform_policy.py (actor %s)", (actor) => {
  const expected = python(chains, actor);
  test.each(chains.map((chain, i) => [i, chain] as const))("chain %i", (i, chain) => {
    const want = expected[i];
    if (want.error) {
      expect(() => snapshot(chain, CAPABILITIES, actor)).toThrow(PolicyError);
      expect(() => snapshot(chain, CAPABILITIES, actor)).toThrow(want.error);
      return;
    }
    expect(CAPABILITIES.map((c) => evaluate(chain, c, actor))).toEqual(want.evals);
    const snap = snapshot(chain, CAPABILITIES, actor);
    expect(snap).toEqual(want.snapshot);
    expect(snapshotIntact(snap)).toBe(true);
    expect(snapshotIntact({ ...snap, decisions: { ...snap.decisions, "git.push": "allow" } })).toBe(
      snap.decisions["git.push"] === "allow",
    );
  });
});
