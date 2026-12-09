import { StaticTokenAuthenticator } from "../src/auth/authenticator.js";
import { permissionsFor, roleAllows } from "../src/auth/permissions.js";
import { allowedActions, initialState, isTerminal, resolveTransition } from "../src/domain/stateMachine.js";
import { canonicalJson, sha256 } from "../src/domain/store.js";

describe("task state machine (kit contract)", () => {
  it("starts queued and follows actions, not target states", () => {
    expect(initialState).toBe("queued");
    expect(resolveTransition("queued", "start_preparation")).toMatchObject({
      ok: true,
      transition: { to: "preparing" },
    });
    expect(resolveTransition("queued", "approve_plan")).toEqual({ ok: false, reason: "unknown_action" });
  });

  it("marks approval-gated actions", () => {
    const approve = resolveTransition("awaiting_plan_approval", "approve_plan");
    expect(approve.ok && approve.transition.approval_required).toBe(true);
  });

  it("refuses every action from a terminal state", () => {
    for (const state of ["completed", "failed", "cancelled"]) {
      expect(isTerminal(state)).toBe(true);
      expect(resolveTransition(state, "cancel")).toEqual({ ok: false, reason: "terminal_state" });
    }
  });

  it("lets every non-terminal state fail or cancel", () => {
    for (const state of ["queued", "preparing", "exploring", "implementing", "verifying", "blocked"]) {
      expect(allowedActions(state)).toEqual(expect.arrayContaining(["fail", "cancel"]));
    }
  });
});

describe("roles", () => {
  it("are cumulative", () => {
    expect(roleAllows("viewer", "project.read")).toBe(true);
    expect(roleAllows("viewer", "task.write")).toBe(false);
    expect(roleAllows("member", "task.write")).toBe(true);
    expect(roleAllows("member", "approval.decide")).toBe(false);
    expect(roleAllows("admin", "approval.decide")).toBe(true);
    expect(permissionsFor("owner").size).toBe(13);
  });
});

describe("StaticTokenAuthenticator", () => {
  const token = "t".repeat(32);
  it("resolves only exact bearer tokens", async () => {
    const auth = new StaticTokenAuthenticator({ [token]: { id: "u1", type: "user" } }, "test");
    await expect(auth.authenticate(`Bearer ${token}`)).resolves.toEqual({ id: "u1", type: "user" });
    await expect(auth.authenticate(`Bearer ${token}x`)).resolves.toBeNull();
    await expect(auth.authenticate(token)).resolves.toBeNull();
    await expect(auth.authenticate(undefined)).resolves.toBeNull();
  });
  it("refuses production and short tokens", () => {
    expect(() => new StaticTokenAuthenticator({}, "production")).toThrow(/production/);
    expect(() => new StaticTokenAuthenticator({ short: { id: "u", type: "user" } }, "test")).toThrow(/24/);
  });
});

describe("canonical hashing", () => {
  it("ignores key order and undefined", () => {
    expect(canonicalJson({ b: 1, a: [2, { d: 1, c: undefined }] })).toBe('{"a":[2,{"d":1}],"b":1}');
    expect(sha256({ a: 1, b: 2 })).toBe(sha256({ b: 2, a: 1 }));
  });
});
