import { randomBytes } from "node:crypto";
import type { FastifyInstance, FastifyRequest } from "fastify";
import type pg from "pg";
import { z } from "zod";
import { roleAllows } from "../auth/permissions.js";
import { APPROVAL_TTL_HOURS, DeniedError } from "../domain/approvals.js";
import {
  BUILTIN_PROFILES,
  type Chain,
  chainFor,
  type ExecutionProfile,
  effectiveSettings,
  findProfile,
  grantedCapabilities,
  latestPolicy,
  recordDecision,
  resolve,
  validateLayer,
  withGrants,
} from "../domain/autonomy.js";
import {
  AUTONOMY,
  type AutonomyPolicy,
  CAPABILITIES,
  DECISIONS,
  type Decision,
  MODES,
  type Snapshot,
  snapshotIntact,
} from "../domain/policy.js";
import type { ExecutionRow } from "../domain/runs.js";
import {
  audit,
  HubError,
  organizationRole,
  requireProjectPermission,
  sha256,
  type Tx,
  withTx,
} from "../domain/store.js";
import { idempotent, parse } from "./util.js";

const iso = (value: unknown) => (value instanceof Date ? value.toISOString() : (value ?? null));

const capabilities = z.partialRecord(z.enum(CAPABILITIES), z.enum(DECISIONS));
const limits = z.record(
  z.string().regex(/^[a-z][a-z0-9_]{0,63}$/),
  z.union([z.number(), z.string().max(64)]),
);

/** Narrower-scope policy layer edits. `version` is the current layer version (0 when none): natural idempotency. */
const configPatch = z.strictObject({
  version: z.number().int().min(0),
  operating_mode: z.enum(MODES).optional(),
  autonomy_level: z.enum(AUTONOMY).optional(),
  capabilities: capabilities.optional(),
  limits: limits.optional(),
  agent_selection: z.record(z.string(), z.unknown()).optional(),
});
const projectConfigPatch = configPatch.extend({
  default_profile_id: z
    .string()
    .regex(/^[a-z0-9]+(-[a-z0-9]+)*$/)
    .nullable()
    .optional(),
});

/** Mirrors schemas/execution-profile.schema.json (checked by test/policy-routes.test.ts against the builtins). */
export const executionProfile = z.strictObject({
  schema_version: z.literal("1.0.0"),
  id: z.string().regex(/^[a-z0-9]+(-[a-z0-9]+)*$/),
  name: z.string().min(1).max(200),
  operating_mode: z.enum(MODES),
  autonomy_level: z.enum(AUTONOMY),
  agent_selection: z.strictObject({
    strategy: z.enum(["manual", "capability_based", "round_robin"]),
    preferred_providers: z
      .array(z.string())
      .refine((v) => new Set(v).size === v.length, "preferred_providers must be unique"),
  }),
  limits: z.strictObject({
    max_parallel_agents: z.number().int().min(1).max(100),
    max_retries: z.number().int().min(0).max(20),
    timeout_minutes: z.number().int().min(1).max(10080),
    max_cost: z.number().min(0),
    currency: z.string().regex(/^[A-Z]{3}$/),
  }),
  approvals: z.strictObject({
    plan: z.enum(["human", "automatic_within_policy"]),
    review: z.enum(["human_always", "human_on_exception", "agent_with_evidence"]),
    git_push: z.enum(["deny", "approval", "automatic_within_policy"]),
    pull_request_create: z.enum(["deny", "approval", "automatic_within_policy"]),
    merge: z.enum(["deny", "approval", "automatic_within_policy"]),
    staging_deploy: z.enum(["deny", "approval", "automatic_within_policy"]),
    production_deploy: z.enum(["deny", "approval", "automatic_within_policy"]),
  }),
});

const createProfile = z.strictObject({ organization_id: z.string(), profile: executionProfile });
const patchProfile = z.strictObject({
  organization_id: z.string(),
  version: z.number().int().min(1),
  profile: executionProfile.omit({ id: true, schema_version: true }).partial(),
});

const resolveBody = z.strictObject({
  scope_type: z.enum(["project", "task"]),
  scope_id: z.string().min(1).max(128),
  requested_mode: z.enum(MODES).optional(),
  requested_autonomy: z.enum(AUTONOMY).optional(),
});

const permissionBody = z.strictObject({
  capability: z.enum(CAPABILITIES),
  reason: z.string().min(1).max(2000),
});

function requireHuman(request: FastifyRequest, what: string): void {
  if (request.principal.type !== "user") {
    throw new HubError(403, "human_only", `${what} is human-only`);
  }
}

async function requireOrgPermission(
  db: Tx | pg.Pool,
  request: FastifyRequest,
  organizationId: string | undefined,
  permission: "project.read" | "policy.modify",
): Promise<string> {
  if (!organizationId) throw new HubError(400, "invalid_request", "organization_id is required");
  const role = await organizationRole(db, organizationId, request.principal.id);
  // Not a member: 404, so other organizations' existence is not leaked.
  if (!role) throw new HubError(404, "not_found", "organization not found");
  if (!roleAllows(role, permission)) throw new HubError(403, "forbidden", `missing permission ${permission}`);
  return organizationId;
}

async function taskProject(db: Tx | pg.Pool, taskId: string): Promise<string> {
  const { rows } = await db.query<{ project_id: string }>("SELECT project_id FROM tasks WHERE id = $1", [
    taskId,
  ]);
  if (!rows[0]) throw new HubError(404, "not_found", "task not found");
  return rows[0].project_id;
}

async function readableExecution(db: Tx | pg.Pool, request: FastifyRequest, executionId: string) {
  const { rows } = await db.query<ExecutionRow & { policy_snapshot: Snapshot | null }>(
    "SELECT * FROM executions WHERE id = $1",
    [executionId],
  );
  const row = rows[0];
  if (!row) throw new HubError(404, "not_found", "execution not found");
  const organizationId = await requireProjectPermission(
    db,
    request.principal,
    row.project_id,
    "project.read",
  );
  return { row, organizationId };
}

function configView(
  scopeType: "project" | "task",
  scopeId: string,
  own: AutonomyPolicy | null,
  chain: Chain,
) {
  return {
    scope_type: scopeType,
    scope_id: scopeId,
    version: own?.version ?? 0,
    policy: own,
    profile: chain.profile,
    effective: resolve(chain, "agent"),
    settings: effectiveSettings(chain.layers),
  };
}

/** Writes the next version of a project or task policy layer and returns the new configuration. */
async function writeLayer(
  tx: Tx,
  request: FastifyRequest,
  scope: { type: "project" | "task"; id: string; projectId: string; organizationId: string },
  patch: z.infer<typeof configPatch>,
) {
  const current = await latestPolicy(tx, scope.type, scope.id);
  if ((current?.version ?? 0) !== patch.version) {
    throw new HubError(409, "version_conflict", "execution config changed since the given version");
  }
  const { version, ...given } = patch;
  // Absent fields keep the current layer's value (exactOptionalPropertyTypes: drop explicit undefined).
  const changes = Object.fromEntries(
    Object.entries(given).filter(([, value]) => value !== undefined),
  ) as Partial<AutonomyPolicy>;
  const next: AutonomyPolicy = {
    ...(current ?? {}),
    ...changes,
    capabilities: { ...(current?.capabilities ?? {}), ...(changes.capabilities ?? {}) },
    limits: { ...(current?.limits ?? {}), ...(changes.limits ?? {}) },
    id: `${scope.type}-${scope.id}`,
    version: version + 1,
    scope: scope.type,
  };
  validateLayer(next);
  try {
    await tx.query(
      "INSERT INTO autonomy_policies (scope_type, scope_id, version, body, created_by) VALUES ($1,$2,$3,$4,$5)",
      [scope.type, scope.id, next.version, next, request.principal.id],
    );
  } catch (error) {
    if ((error as { code?: string }).code === "23505") {
      throw new HubError(409, "version_conflict", "execution config changed since the given version");
    }
    throw error;
  }
  const chain = await chainFor(tx, scope.projectId, scope.type === "task" ? scope.id : undefined);
  // The whole chain must still resolve: a layer that breaks resolution is rejected with the write.
  const view = configView(scope.type, scope.id, next, chain);
  await audit(tx, {
    organizationId: scope.organizationId,
    projectId: scope.projectId,
    actor: request.principal,
    action: "policy.update",
    targetType: scope.type,
    targetId: scope.id,
    decision: "allow",
    correlationId: request.correlationId,
    payload: { version: next.version, changes, digest: view.effective.digest },
  });
  return view;
}

/**
 * Autonomy policy, execution profiles and per-execution policy evidence
 * (docs/autonomy-policy-and-execution.md). Policy edits are human-only and versioned; executions keep
 * the snapshot they were claimed under.
 */
export function registerPolicyRoutes(api: FastifyInstance, pool: pg.Pool): void {
  // ------------------------------------------------------------ execution config

  api.get<{ Params: { projectId: string } }>("/projects/:projectId/execution-config", async (request) => {
    const { projectId } = request.params;
    await requireProjectPermission(pool, request.principal, projectId, "project.read");
    return configView(
      "project",
      projectId,
      await latestPolicy(pool, "project", projectId),
      await chainFor(pool, projectId),
    );
  });

  api.patch<{ Params: { projectId: string } }>("/projects/:projectId/execution-config", async (request) => {
    requireHuman(request, "changing execution config");
    const { projectId } = request.params;
    const body = parse(projectConfigPatch, request.body);
    return withTx(pool, async (tx) => {
      const organizationId = await requireProjectPermission(
        tx,
        request.principal,
        projectId,
        "policy.modify",
      );
      const { default_profile_id, ...patch } = body;
      if (default_profile_id !== undefined) {
        if (default_profile_id !== null && !(await findProfile(tx, organizationId, default_profile_id))) {
          throw new HubError(422, "unknown_profile", `execution profile ${default_profile_id} not found`);
        }
        await tx.query("UPDATE projects SET default_profile_id = $2, updated_at = now() WHERE id = $1", [
          projectId,
          default_profile_id,
        ]);
      }
      return writeLayer(tx, request, { type: "project", id: projectId, projectId, organizationId }, patch);
    });
  });

  api.get<{ Params: { taskId: string } }>("/tasks/:taskId/execution-config", async (request) => {
    const { taskId } = request.params;
    const projectId = await taskProject(pool, taskId);
    await requireProjectPermission(pool, request.principal, projectId, "project.read");
    return configView(
      "task",
      taskId,
      await latestPolicy(pool, "task", taskId),
      await chainFor(pool, projectId, taskId),
    );
  });

  api.patch<{ Params: { taskId: string } }>("/tasks/:taskId/execution-config", async (request) => {
    requireHuman(request, "changing execution config");
    const { taskId } = request.params;
    const body = parse(configPatch, request.body);
    return withTx(pool, async (tx) => {
      const projectId = await taskProject(tx, taskId);
      const organizationId = await requireProjectPermission(
        tx,
        request.principal,
        projectId,
        "policy.modify",
      );
      return writeLayer(tx, request, { type: "task", id: taskId, projectId, organizationId }, body);
    });
  });

  api.get<{ Params: { executionId: string } }>("/executions/:executionId/config", async (request) => {
    const { row } = await readableExecution(pool, request, request.params.executionId);
    const chain = await chainFor(pool, row.project_id, row.task_id);
    return {
      execution_id: row.id,
      attempt: row.attempt,
      // What the attempt actually runs on, if it has been claimed; otherwise what it would run on now.
      snapshot: row.policy_snapshot ?? null,
      current: resolve(chain, "agent"),
      settings: effectiveSettings(chain.layers),
      profile: chain.profile,
    };
  });

  // ------------------------------------------------------------ policy evidence

  api.get<{ Params: { executionId: string } }>("/executions/:executionId/policy", async (request) => {
    const { row } = await readableExecution(pool, request, request.params.executionId);
    const snap = row.policy_snapshot ?? null;
    const grants = await pool.query(
      `SELECT id, payload->>'capability' AS capability, (payload->>'attempt')::int AS attempt,
              payload->>'snapshot_digest' AS snapshot_digest, state, approver, decided_at
         FROM approval_requests
        WHERE action_type LIKE 'permission:%' AND payload->>'execution_id' = $1
        ORDER BY requested_at`,
      [row.id],
    );
    const granted = snap ? await grantedCapabilities(pool, row.id, snap.digest) : [];
    return {
      execution_id: row.id,
      attempt: row.attempt,
      snapshot: snap,
      intact: snap ? snapshotIntact(snap) : null,
      granted,
      effective_decisions: snap ? withGrants(snap, granted) : null,
      permission_requests: grants.rows.map((g) => ({ ...g, decided_at: iso(g.decided_at) })),
    };
  });

  api.get<{ Params: { executionId: string } }>(
    "/executions/:executionId/policy-decisions",
    async (request) => {
      const { row } = await readableExecution(pool, request, request.params.executionId);
      const { rows } = await pool.query(
        `SELECT id::text, attempt, kind, capability, decision, detail, digest, actor_type, actor_id, created_at
         FROM policy_decisions WHERE execution_id = $1 ORDER BY id`,
        [row.id],
      );
      return { execution_id: row.id, decisions: rows.map((r) => ({ ...r, created_at: iso(r.created_at) })) };
    },
  );

  api.post("/policies/resolve", async (request) => {
    const body = parse(resolveBody, request.body);
    return withTx(pool, async (tx) => {
      const projectId = body.scope_type === "task" ? await taskProject(tx, body.scope_id) : body.scope_id;
      const organizationId = await requireProjectPermission(tx, request.principal, projectId, "project.read");
      const chain = await chainFor(tx, projectId, body.scope_type === "task" ? body.scope_id : undefined);
      // The request is a session layer: it can only narrow what the chain already allows.
      if (body.requested_mode || body.requested_autonomy) {
        chain.layers.push({
          id: "session-request",
          version: 1,
          scope: "session",
          ...(body.requested_mode ? { operating_mode: body.requested_mode } : {}),
          ...(body.requested_autonomy ? { autonomy_level: body.requested_autonomy } : {}),
        });
      }
      const actor = request.principal.type === "user" ? "human" : "agent";
      const snap = resolve(chain, actor);
      await recordDecision(tx, {
        organizationId,
        projectId,
        kind: "resolve",
        detail: {
          scope_type: body.scope_type,
          scope_id: body.scope_id,
          request: body,
          policies: snap.policies,
        },
        digest: snap.digest,
        actor: request.principal,
      });
      return {
        scope_type: body.scope_type,
        scope_id: body.scope_id,
        actor,
        snapshot: snap,
        settings: effectiveSettings(chain.layers),
        profile: chain.profile,
      };
    });
  });

  // ------------------------------------------------------------ permission requests

  api.post<{ Params: { executionId: string } }>(
    "/executions/:executionId/request-permission",
    async (request, reply) => {
      const body = parse(permissionBody, request.body);
      return idempotent(
        pool,
        request,
        reply,
        "post_executions_by_executionid_request_permission",
        async (tx) => {
          const { rows } = await tx.query<ExecutionRow & { policy_snapshot: Snapshot | null }>(
            "SELECT * FROM executions WHERE id = $1 FOR UPDATE",
            [request.params.executionId],
          );
          const execution = rows[0];
          if (!execution) throw new HubError(404, "not_found", "execution not found");
          const organizationId = await requireProjectPermission(
            tx,
            request.principal,
            execution.project_id,
            "execution.request_permission",
          );
          if (!["leased", "ready", "pending", "awaiting_approval"].includes(execution.status)) {
            throw new HubError(409, "execution_closed", `execution is ${execution.status}`);
          }
          // An attempt is judged by the snapshot it runs on; before a claim, by the current chain.
          const snap =
            execution.policy_snapshot ??
            resolve(await chainFor(tx, execution.project_id, execution.task_id), "agent");
          const decision = snap.decisions[body.capability] as Decision;
          if (
            decision === "approval" &&
            (await grantedCapabilities(tx, execution.id, snap.digest)).includes(body.capability)
          ) {
            return {
              status: 200,
              body: { execution_id: execution.id, capability: body.capability, decision, granted: true },
            };
          }
          const evidence = {
            organizationId,
            projectId: execution.project_id,
            executionId: execution.id,
            attempt: execution.attempt,
            kind: "permission_request" as const,
            capability: body.capability,
            decision,
            detail: { reason: body.reason, policies: snap.policies },
            digest: snap.digest,
            actor: request.principal,
          };
          await recordDecision(tx, evidence);
          if (decision === "deny") {
            throw new DeniedError(
              403,
              "policy_denied",
              `${body.capability} is denied under ${snap.policies.join(", ")}`,
              {
                organizationId,
                projectId: execution.project_id,
                actor: request.principal,
                action: "execution.request_permission",
                targetType: "execution",
                targetId: execution.id,
                decision: "deny",
                correlationId: request.correlationId,
                payload: { capability: body.capability, reason: body.reason, digest: snap.digest },
              },
            );
          }
          await audit(tx, {
            organizationId,
            projectId: execution.project_id,
            actor: request.principal,
            action: "execution.request_permission",
            targetType: "execution",
            targetId: execution.id,
            decision: decision === "allow" ? "allow" : "approval",
            correlationId: request.correlationId,
            payload: { capability: body.capability, reason: body.reason, digest: snap.digest },
          });
          if (decision === "allow") {
            return {
              status: 200,
              body: { execution_id: execution.id, capability: body.capability, decision, granted: true },
            };
          }
          // Approval: a human decides through the normal approvals API; the request names the exact attempt.
          const { rows: task } = await tx.query<{ version: number }>(
            "SELECT version FROM tasks WHERE id = $1",
            [execution.task_id],
          );
          const payload = {
            execution_id: execution.id,
            attempt: execution.attempt,
            capability: body.capability,
            reason: body.reason,
            snapshot_digest: snap.digest,
          };
          const inserted = await tx.query<{ id: string }>(
            `INSERT INTO approval_requests (id, project_id, task_id, action_type, payload, payload_hash, base_revision,
             requested_by, expires_at)
           VALUES ($1,$2,$3,$4,$5,$6,$7,$8, now() + make_interval(hours => $9))
           ON CONFLICT (task_id, action_type) WHERE state = 'pending' DO NOTHING RETURNING id`,
            [
              `apr_${randomBytes(12).toString("hex")}`,
              execution.project_id,
              execution.task_id,
              `permission:${body.capability}`,
              payload,
              `sha256:${sha256(payload)}`,
              task[0]?.version ?? 0,
              request.principal.id,
              APPROVAL_TTL_HOURS,
            ],
          );
          let approvalId = inserted.rows[0]?.id;
          if (!approvalId) {
            const open = await tx.query<{ id: string; payload: { execution_id?: string } }>(
              "SELECT id, payload FROM approval_requests WHERE task_id = $1 AND action_type = $2 AND state = 'pending'",
              [execution.task_id, `permission:${body.capability}`],
            );
            if (open.rows[0]?.payload.execution_id !== execution.id) {
              throw new HubError(
                409,
                "permission_request_open",
                "another execution of this task has this request open",
              );
            }
            approvalId = open.rows[0].id;
          }
          return {
            status: 202,
            body: {
              execution_id: execution.id,
              capability: body.capability,
              decision,
              granted: false,
              approval_request_id: approvalId,
            },
          };
        },
      );
    },
  );

  // ------------------------------------------------------------ execution profiles

  api.get<{ Querystring: { organization_id?: string } }>("/execution-profiles", async (request) => {
    const organizationId = await requireOrgPermission(
      pool,
      request,
      request.query.organization_id,
      "project.read",
    );
    const { rows } = await pool.query<{ body: ExecutionProfile; version: number; updated_at: Date }>(
      "SELECT body, version, updated_at FROM execution_profiles WHERE organization_id = $1 ORDER BY id",
      [organizationId],
    );
    return {
      profiles: [
        ...BUILTIN_PROFILES.map((profile) => ({ profile, version: 1, builtin: true, updated_at: null })),
        ...rows.map((r) => ({
          profile: r.body,
          version: r.version,
          builtin: false,
          updated_at: iso(r.updated_at),
        })),
      ],
    };
  });

  api.post("/execution-profiles", async (request, reply) => {
    requireHuman(request, "managing execution profiles");
    const body = parse(createProfile, request.body);
    return idempotent(pool, request, reply, "post_execution_profiles", async (tx) => {
      const organizationId = await requireOrgPermission(tx, request, body.organization_id, "policy.modify");
      if (BUILTIN_PROFILES.some((p) => p.id === body.profile.id)) {
        throw new HubError(409, "builtin_profile", `${body.profile.id} is a built-in profile`);
      }
      const { rowCount } = await tx.query(
        `INSERT INTO execution_profiles (organization_id, id, body, created_by) VALUES ($1,$2,$3,$4)
         ON CONFLICT DO NOTHING`,
        [organizationId, body.profile.id, body.profile, request.principal.id],
      );
      if (!rowCount) throw new HubError(409, "profile_exists", `profile ${body.profile.id} already exists`);
      await audit(tx, {
        organizationId,
        projectId: null,
        actor: request.principal,
        action: "execution_profile.create",
        targetType: "execution_profile",
        targetId: body.profile.id,
        decision: "allow",
        correlationId: request.correlationId,
        payload: body.profile,
      });
      return { status: 201, body: { profile: body.profile, version: 1, builtin: false } };
    });
  });

  api.patch<{ Params: { profileId: string } }>("/execution-profiles/:profileId", async (request) => {
    requireHuman(request, "managing execution profiles");
    const body = parse(patchProfile, request.body);
    return withTx(pool, async (tx) => {
      const organizationId = await requireOrgPermission(tx, request, body.organization_id, "policy.modify");
      const { profileId } = request.params;
      if (BUILTIN_PROFILES.some((p) => p.id === profileId)) {
        throw new HubError(409, "builtin_profile", `${profileId} is a built-in profile and cannot be edited`);
      }
      const { rows } = await tx.query<{ body: ExecutionProfile; version: number }>(
        "SELECT body, version FROM execution_profiles WHERE organization_id = $1 AND id = $2 FOR UPDATE",
        [organizationId, profileId],
      );
      const current = rows[0];
      if (!current) throw new HubError(404, "not_found", "execution profile not found");
      if (current.version !== body.version) {
        throw new HubError(409, "version_conflict", "profile changed since the given version");
      }
      const merged = parse(executionProfile, { ...current.body, ...body.profile });
      await tx.query(
        "UPDATE execution_profiles SET body = $3, version = version + 1, updated_at = now() WHERE organization_id = $1 AND id = $2",
        [organizationId, profileId, merged],
      );
      await audit(tx, {
        organizationId,
        projectId: null,
        actor: request.principal,
        action: "execution_profile.update",
        targetType: "execution_profile",
        targetId: profileId,
        decision: "allow",
        correlationId: request.correlationId,
        payload: { version: current.version + 1, changes: body.profile },
      });
      // Already-claimed executions keep their snapshot; new claims pick up the new version.
      return { profile: merged, version: current.version + 1, builtin: false };
    });
  });
}
