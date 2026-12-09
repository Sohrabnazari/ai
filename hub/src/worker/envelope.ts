import { z } from "zod";

/** Ids that become path segments and branch names; anything else is refused before touching disk. */
export const executionId = z.string().regex(/^exe_[a-z0-9]{8,64}$/);
export const projectId = z.string().regex(/^prj_[a-z0-9][a-z0-9-]{2,63}$/);
export const taskId = z.string().regex(/^tsk_[a-z0-9][a-z0-9-]{2,63}$/);

/**
 * What a claim hands the worker. Validated on the worker side too: the Hub is trusted, but a
 * worker must not turn a malformed envelope into a path, a branch name or a command.
 */
export const claimResponse = z.object({
  lease_token: z.string().min(16).max(128),
  execution: z.object({
    id: executionId,
    workflow_run_id: z.string(),
    project_id: projectId,
    task_id: taskId,
    step_id: z.string().regex(/^[a-z][a-z0-9-]{0,63}$/),
    agent_role: z.string(),
    action: z.string().regex(/^[a-z][a-z0-9_]{0,63}$/),
    write_scope: z.string(),
    approval_before: z.string(),
    attempt: z.number().int().min(1),
    max_attempts: z.number().int().min(1),
  }),
  job: z.object({
    repository_url: z.string().nullable(),
    base_ref: z
      .string()
      .regex(/^[A-Za-z0-9._/-]{1,200}$/)
      .refine((ref) => !ref.includes(".."), "no '..' in refs"),
    execution_policy: z.object({
      write_mode: z.enum(["none", "worktree", "branch"]),
      timeout_seconds: z.number().int().min(1).max(86_400),
    }),
    task: z.object({
      title: z.string(),
      requested_outcome: z.string(),
      acceptance_criteria: z.array(z.object({ id: z.string(), description: z.string() })),
      owner_files: z.array(z.string()),
    }),
    provider: z
      .object({
        provider_id: z.string().regex(/^[a-z][a-z0-9-]{1,63}$/),
        model_id: z.string().regex(/^[A-Za-z0-9._:@/-]{1,128}$/),
        auth_mode: z.string(),
        billing_mode: z.string(),
      })
      .nullable(),
    // The attempt's policy: snapshot decisions and grants. Absent from older Hubs: treated as "no grants".
    policy: z
      .object({
        digest: z.string(),
        decisions: z.record(z.string(), z.enum(["deny", "approval", "allow"])),
        granted: z.array(z.string()),
      })
      .optional(),
    effect: z
      .object({
        kind: z.literal("publish_branch"),
        repository_url: z.string(),
        branch: z.string().regex(/^hub\/tsk_[a-z0-9][a-z0-9-]{2,63}$/),
        head_sha: z.string().regex(/^[a-f0-9]{40,64}$/),
        workflow_run_id: z.string(),
        approval_id: z.string(),
      })
      .nullable(),
  }),
});
export type Claim = z.infer<typeof claimResponse>;
