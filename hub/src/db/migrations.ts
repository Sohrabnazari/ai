/**
 * Ordered, append-only schema migrations. Never edit a shipped migration; add a new one.
 * Embedded as strings so the compiled build needs no extra asset copying.
 */
export interface Migration {
  id: number;
  name: string;
  sql: string;
}

export const migrations: readonly Migration[] = [
  {
    id: 1,
    name: "init_identity_projects_tasks_audit",
    sql: `
CREATE TABLE organizations (
  id          text PRIMARY KEY CHECK (id ~ '^org_[a-z0-9][a-z0-9-]{2,63}$'),
  name        text NOT NULL CHECK (length(name) BETWEEN 1 AND 200),
  policy_id   text,
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE users (
  id          text PRIMARY KEY CHECK (id ~ '^[A-Za-z0-9_.:-]{1,128}$'),
  kind        text NOT NULL CHECK (kind IN ('user', 'agent', 'service')),
  display_name text NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TYPE member_role AS ENUM ('owner', 'admin', 'maintainer', 'member', 'viewer');

CREATE TABLE organization_memberships (
  organization_id text NOT NULL REFERENCES organizations(id),
  user_id         text NOT NULL REFERENCES users(id),
  role            member_role NOT NULL,
  created_at      timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, user_id)
);

CREATE TABLE projects (
  id                 text PRIMARY KEY CHECK (id ~ '^prj_[a-z0-9][a-z0-9-]{2,63}$'),
  organization_id    text NOT NULL REFERENCES organizations(id),
  name               text NOT NULL CHECK (length(name) BETWEEN 1 AND 200),
  repository_url     text,
  default_branch     text NOT NULL DEFAULT 'main',
  operating_mode     text NOT NULL DEFAULT 'supervised'
                     CHECK (operating_mode IN ('monitoring', 'supervised', 'semi_autonomous', 'autonomous')),
  default_profile_id text,
  policy_id          text,
  status             text NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'archived')),
  version            integer NOT NULL DEFAULT 1,
  created_at         timestamptz NOT NULL DEFAULT now(),
  updated_at         timestamptz NOT NULL DEFAULT now()
);

-- Project-scoped role; overrides the organization role for that project only.
CREATE TABLE project_memberships (
  project_id  text NOT NULL REFERENCES projects(id),
  user_id     text NOT NULL REFERENCES users(id),
  role        member_role NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (project_id, user_id)
);

CREATE TABLE tasks (
  id                  text PRIMARY KEY CHECK (id ~ '^tsk_[a-z0-9][a-z0-9-]{2,63}$'),
  project_id          text NOT NULL REFERENCES projects(id),
  title               text NOT NULL CHECK (length(title) BETWEEN 1 AND 240),
  requested_outcome   text NOT NULL CHECK (length(requested_outcome) >= 1),
  status              text NOT NULL DEFAULT 'queued',
  priority            text NOT NULL CHECK (priority IN ('critical', 'high', 'medium', 'low')),
  acceptance_criteria jsonb NOT NULL CHECK (jsonb_typeof(acceptance_criteria) = 'array'
                                            AND jsonb_array_length(acceptance_criteria) >= 1),
  owner_files         jsonb NOT NULL DEFAULT '[]'::jsonb,
  execution_policy    jsonb NOT NULL,
  version             integer NOT NULL DEFAULT 1,
  created_by          text NOT NULL REFERENCES users(id),
  created_at          timestamptz NOT NULL DEFAULT now(),
  updated_at          timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX tasks_project_idx ON tasks (project_id, created_at);

CREATE TABLE task_dependencies (
  task_id        text NOT NULL REFERENCES tasks(id),
  depends_on_id  text NOT NULL REFERENCES tasks(id),
  PRIMARY KEY (task_id, depends_on_id),
  CHECK (task_id <> depends_on_id)
);

CREATE TABLE task_transitions (
  id                    bigserial PRIMARY KEY,
  task_id               text NOT NULL REFERENCES tasks(id),
  from_state            text NOT NULL,
  to_state              text NOT NULL,
  action                text NOT NULL,
  actor_type            text NOT NULL CHECK (actor_type IN ('user', 'agent', 'system')),
  actor_id              text NOT NULL,
  action_payload_sha256 text NOT NULL CHECK (action_payload_sha256 ~ '^[a-f0-9]{64}$'),
  approval_id           text,
  reason                text,
  run_id                text,
  occurred_at           timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX task_transitions_task_idx ON task_transitions (task_id, id);

CREATE TABLE idempotency_keys (
  key            text NOT NULL CHECK (length(key) BETWEEN 8 AND 128),
  actor_id       text NOT NULL,
  operation_id   text NOT NULL,
  request_sha256 text NOT NULL,
  status_code    integer NOT NULL,
  response       jsonb NOT NULL,
  created_at     timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (actor_id, operation_id, key)
);

CREATE TABLE audit_events (
  seq             bigserial PRIMARY KEY,
  id              text NOT NULL UNIQUE,
  organization_id text NOT NULL,
  project_id      text,
  actor_type      text NOT NULL CHECK (actor_type IN ('user', 'agent', 'service', 'system')),
  actor_id        text NOT NULL,
  action          text NOT NULL CHECK (action ~ '^[a-z][a-z0-9_.]*$'),
  target_type     text NOT NULL,
  target_id       text NOT NULL,
  decision        text NOT NULL CHECK (decision IN ('allow', 'deny', 'approval')),
  correlation_id  text NOT NULL,
  payload         jsonb NOT NULL,
  payload_hash    text NOT NULL CHECK (payload_hash ~ '^sha256:[a-f0-9]{64}$'),
  created_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX audit_events_project_idx ON audit_events (project_id, seq);

-- Audit is append-only at the database level, not just by convention.
CREATE FUNCTION audit_events_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'audit_events is append-only';
END $$;
CREATE TRIGGER audit_events_no_update BEFORE UPDATE OR DELETE ON audit_events
  FOR EACH ROW EXECUTE FUNCTION audit_events_immutable();
CREATE TRIGGER audit_events_no_truncate BEFORE TRUNCATE ON audit_events
  FOR EACH STATEMENT EXECUTE FUNCTION audit_events_immutable();
`,
  },
  {
    id: 2,
    name: "approval_requests",
    sql: `
CREATE TABLE approval_requests (
  id                  text PRIMARY KEY CHECK (id ~ '^apr_[a-z0-9]{8,64}$'),
  project_id          text NOT NULL REFERENCES projects(id),
  task_id             text NOT NULL REFERENCES tasks(id),
  action_type         text NOT NULL,
  payload             jsonb NOT NULL,
  payload_hash        text NOT NULL CHECK (payload_hash ~ '^sha256:[a-f0-9]{64}$'),
  base_revision       integer NOT NULL,
  policy_version      text NOT NULL DEFAULT 'h1-proposed-1',
  state               text NOT NULL DEFAULT 'pending'
                      CHECK (state IN ('pending', 'approved', 'denied', 'invalidated', 'expired')),
  requested_by        text NOT NULL,
  approver            text,
  decision_reason     text,
  invalidation_reason text,
  consumed_at         timestamptz,
  requested_at        timestamptz NOT NULL DEFAULT now(),
  expires_at          timestamptz NOT NULL,
  decided_at          timestamptz,
  CHECK ((state = 'pending') = (decided_at IS NULL AND approver IS NULL) OR state IN ('invalidated', 'expired')),
  CHECK (consumed_at IS NULL OR state = 'approved'),
  CHECK (approver IS NULL OR approver <> requested_by)
);
-- At most one open request per task and gated action.
CREATE UNIQUE INDEX approval_requests_open_idx ON approval_requests (task_id, action_type) WHERE state = 'pending';
CREATE INDEX approval_requests_project_idx ON approval_requests (project_id, state, requested_at);
`,
  },
  {
    id: 3,
    name: "workflow_runs_executions_leases",
    sql: `
CREATE TABLE workflow_runs (
  id               text PRIMARY KEY CHECK (id ~ '^run_[a-z0-9]{8,64}$'),
  project_id       text NOT NULL REFERENCES projects(id),
  task_id          text NOT NULL REFERENCES tasks(id),
  template_id      text NOT NULL,
  template_version text NOT NULL,
  status           text NOT NULL DEFAULT 'running'
                   CHECK (status IN ('running', 'succeeded', 'failed', 'cancelled')),
  requested_by     text NOT NULL,
  created_at       timestamptz NOT NULL DEFAULT now(),
  finished_at      timestamptz
);
-- One active run per task: concurrent writers on one task are a scheduling bug, not a feature.
CREATE UNIQUE INDEX workflow_runs_active_idx ON workflow_runs (task_id) WHERE status = 'running';

CREATE TABLE workers (
  id          text PRIMARY KEY,
  providers   jsonb NOT NULL DEFAULT '[]'::jsonb,
  last_seen   timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE executions (
  id                 text PRIMARY KEY CHECK (id ~ '^exe_[a-z0-9]{8,64}$'),
  workflow_run_id    text NOT NULL REFERENCES workflow_runs(id),
  project_id         text NOT NULL REFERENCES projects(id),
  task_id            text NOT NULL REFERENCES tasks(id),
  step_id            text NOT NULL,
  agent_role         text NOT NULL,
  action             text NOT NULL,
  write_scope        text NOT NULL,
  approval_before    text NOT NULL,
  depends_on         jsonb NOT NULL DEFAULT '[]'::jsonb,
  max_attempts       integer NOT NULL CHECK (max_attempts BETWEEN 1 AND 10),
  attempt            integer NOT NULL DEFAULT 0,
  status             text NOT NULL DEFAULT 'pending'
                     CHECK (status IN ('pending', 'ready', 'awaiting_approval', 'leased', 'succeeded',
                                       'failed', 'cancelled', 'timed_out')),
  cancel_requested   boolean NOT NULL DEFAULT false,
  provider_id        text,
  model_id           text,
  worker_id          text REFERENCES workers(id),
  lease_token        text,
  lease_expires_at   timestamptz,
  started_at         timestamptz,
  finished_at        timestamptz,
  termination_reason text,
  outputs            jsonb,
  UNIQUE (workflow_run_id, step_id),
  CHECK ((status = 'leased') = (lease_token IS NOT NULL AND lease_expires_at IS NOT NULL AND worker_id IS NOT NULL))
);
CREATE INDEX executions_ready_idx ON executions (status, project_id) WHERE status = 'ready';
CREATE INDEX executions_lease_idx ON executions (lease_expires_at) WHERE status = 'leased';

CREATE TABLE execution_events (
  execution_id text NOT NULL REFERENCES executions(id),
  sequence     integer NOT NULL CHECK (sequence >= 1),
  attempt      integer NOT NULL,
  event_type   text NOT NULL CHECK (event_type ~ '^[a-z][a-z0-9_.]*$'),
  payload      jsonb NOT NULL,
  occurred_at  timestamptz NOT NULL,
  received_at  timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (execution_id, sequence)
);
`,
  },
  {
    id: 4,
    name: "provider_routing_and_usage",
    sql: `
-- Every routing decision, with the rejected candidates and why, per execution attempt.
CREATE TABLE routing_decisions (
  execution_id      text NOT NULL REFERENCES executions(id),
  attempt           integer NOT NULL,
  policy_id         text NOT NULL,
  task_class        text NOT NULL,
  selected_provider text NOT NULL,
  selected_model    text NOT NULL,
  candidates        jsonb NOT NULL,
  decided_at        timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (execution_id, attempt)
);

-- Usage is append-only and tied to an attempt. Subscription usage never carries a dollar cost;
-- what the provider reports is kept separately and never counted as spend.
CREATE TABLE usage_records (
  id                         bigserial PRIMARY KEY,
  execution_id               text NOT NULL REFERENCES executions(id),
  attempt                    integer NOT NULL,
  task_id                    text NOT NULL REFERENCES tasks(id),
  provider_id                text NOT NULL,
  model_id                   text NOT NULL,
  adapter_version            text NOT NULL,
  cli_version                text,
  auth_mode                  text NOT NULL,
  billing_mode               text NOT NULL CHECK (billing_mode IN ('subscription', 'api', 'unknown')),
  usage_status               text NOT NULL CHECK (usage_status IN ('reported', 'unavailable')),
  session_id                 text,
  input_tokens               bigint CHECK (input_tokens >= 0),
  output_tokens              bigint CHECK (output_tokens >= 0),
  api_cost_usd               numeric(12, 6) CHECK (api_cost_usd >= 0),
  provider_reported_cost_usd numeric(12, 6),
  recorded_at                timestamptz NOT NULL DEFAULT now(),
  CHECK (billing_mode = 'api' OR api_cost_usd IS NULL)
);
CREATE INDEX usage_records_task_idx ON usage_records (task_id);
CREATE FUNCTION usage_records_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'usage_records is append-only';
END $$;
CREATE TRIGGER usage_records_no_update BEFORE UPDATE OR DELETE ON usage_records
  FOR EACH ROW EXECUTE FUNCTION usage_records_immutable();
CREATE TRIGGER usage_records_no_truncate BEFORE TRUNCATE ON usage_records
  FOR EACH STATEMENT EXECUTE FUNCTION usage_records_immutable();
`,
  },
  {
    id: 5,
    name: "execution_attempts",
    sql: `
-- One immutable row per attempt: written at claim, closed exactly once.
CREATE TABLE execution_attempts (
  execution_id text NOT NULL REFERENCES executions(id),
  attempt      integer NOT NULL,
  worker_id    text NOT NULL,
  provider_id  text,
  model_id     text,
  started_at   timestamptz NOT NULL DEFAULT now(),
  finished_at  timestamptz,
  outcome      text CHECK (outcome IN ('succeeded', 'failed', 'cancelled', 'timed_out', 'lease_expired')),
  reason       text,
  outputs      jsonb,
  PRIMARY KEY (execution_id, attempt),
  CHECK ((outcome IS NULL) = (finished_at IS NULL))
);
CREATE FUNCTION execution_attempts_close_once() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP <> 'UPDATE' OR OLD.outcome IS NOT NULL
     OR (NEW.execution_id, NEW.attempt, NEW.worker_id, NEW.provider_id, NEW.model_id, NEW.started_at)
        IS DISTINCT FROM (OLD.execution_id, OLD.attempt, OLD.worker_id, OLD.provider_id, OLD.model_id, OLD.started_at) THEN
    RAISE EXCEPTION 'execution_attempts rows are immutable once closed';
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER execution_attempts_immutable BEFORE UPDATE OR DELETE ON execution_attempts
  FOR EACH ROW EXECUTE FUNCTION execution_attempts_close_once();
`,
  },
  {
    id: 6,
    name: "autonomy_policies_profiles_decisions",
    sql: `
-- Autonomy policy layers (schemas/autonomy-policy.schema.json). Each change is a new version; old
-- versions stay so any snapshot can be explained later.
CREATE TABLE autonomy_policies (
  scope_type  text NOT NULL CHECK (scope_type IN ('organization', 'project', 'task')),
  scope_id    text NOT NULL,
  version     integer NOT NULL CHECK (version >= 1),
  body        jsonb NOT NULL,
  created_by  text NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (scope_type, scope_id, version)
);
CREATE FUNCTION autonomy_policies_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'autonomy_policies is append-only; write a new version';
END $$;
CREATE TRIGGER autonomy_policies_no_update BEFORE UPDATE OR DELETE ON autonomy_policies
  FOR EACH ROW EXECUTE FUNCTION autonomy_policies_immutable();

-- Organization execution profiles (schemas/execution-profile.schema.json).
CREATE TABLE execution_profiles (
  organization_id text NOT NULL REFERENCES organizations(id),
  id              text NOT NULL CHECK (id ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
  version         integer NOT NULL DEFAULT 1,
  body            jsonb NOT NULL,
  created_by      text NOT NULL,
  updated_at      timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (organization_id, id)
);

-- Every policy evaluation that mattered: snapshots at claim, resolutions, permission requests.
CREATE TABLE policy_decisions (
  id              bigserial PRIMARY KEY,
  organization_id text NOT NULL,
  project_id      text,
  execution_id    text REFERENCES executions(id),
  attempt         integer,
  kind            text NOT NULL CHECK (kind IN ('snapshot', 'resolve', 'permission_request', 'enforcement')),
  capability      text,
  decision        text CHECK (decision IN ('deny', 'approval', 'allow')),
  detail          jsonb NOT NULL,
  digest          text,
  actor_type      text NOT NULL,
  actor_id        text NOT NULL,
  created_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX policy_decisions_execution_idx ON policy_decisions (execution_id, id);
CREATE FUNCTION policy_decisions_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'policy_decisions is append-only';
END $$;
CREATE TRIGGER policy_decisions_no_update BEFORE UPDATE OR DELETE ON policy_decisions
  FOR EACH ROW EXECUTE FUNCTION policy_decisions_immutable();

ALTER TABLE executions ADD COLUMN policy_snapshot jsonb;

-- Without a policy every capability is denied (deny by default), so each existing organization gets
-- the most restrictive preset that still lets a human run supervised work.
INSERT INTO autonomy_policies (scope_type, scope_id, version, body, created_by)
SELECT 'organization', id, 1,
       jsonb_build_object('id', id || '-default', 'version', 1, 'scope', 'organization',
                          'operating_mode', 'hybrid', 'autonomy_level', 'supervised'),
       'migration'
  FROM organizations;
`,
  },
  {
    id: 7,
    name: "integration_connections_sessions_events",
    sql: `
-- Integration gateway (docs/external-agent-integration.md). Connections hold references only:
-- credential_ref names a secret held elsewhere. The webhook signing secret is stored encrypted with
-- the Hub's integration key (AES-256-GCM) until the H0-03 secret store exists.
CREATE TABLE integration_connections (
  id                   text PRIMARY KEY CHECK (id ~ '^conn_[a-z0-9]{8,64}$'),
  organization_id      text NOT NULL REFERENCES organizations(id),
  project_id           text REFERENCES projects(id),
  integration_type     text NOT NULL CHECK (integration_type IN ('cli_process', 'local_companion', 'ide_extension',
                                            'provider_api', 'webhook', 'git', 'ci', 'custom')),
  provider_id          text NOT NULL CHECK (provider_id ~ '^[a-z][a-z0-9-]{1,63}$'),
  external_account_ref text NOT NULL,
  credential_ref       text,
  capabilities         jsonb NOT NULL,
  signing_secret       bytea NOT NULL,
  status               text NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'revoked')),
  created_by           text NOT NULL,
  created_at           timestamptz NOT NULL DEFAULT now(),
  revoked_at           timestamptz,
  CHECK ((status = 'revoked') = (revoked_at IS NOT NULL))
);
CREATE INDEX integration_connections_org_idx ON integration_connections (organization_id, status);

-- External sessions, namespaced by connection. Observed sessions are never controllable.
CREATE TABLE integration_sessions (
  id                  text PRIMARY KEY CHECK (id ~ '^ses_[a-z0-9]{8,64}$'),
  connection_id       text NOT NULL REFERENCES integration_connections(id),
  project_id          text NOT NULL REFERENCES projects(id),
  task_id             text NOT NULL REFERENCES tasks(id),
  external_session_id text,
  control_mode        text NOT NULL CHECK (control_mode IN ('observed', 'attached')),
  controls            jsonb NOT NULL,
  status              text NOT NULL DEFAULT 'registered'
                      CHECK (status IN ('registered', 'running', 'succeeded', 'failed', 'cancelled')),
  policy_snapshot     jsonb NOT NULL,
  last_sequence       bigint,
  last_event_at       timestamptz,
  termination_reason  text,
  created_by          text NOT NULL,
  created_at          timestamptz NOT NULL DEFAULT now(),
  ended_at            timestamptz,
  UNIQUE (connection_id, external_session_id)
);

CREATE TABLE integration_events (
  connection_id     text NOT NULL REFERENCES integration_connections(id),
  external_event_id text NOT NULL CHECK (length(external_event_id) BETWEEN 1 AND 200),
  session_id        text REFERENCES integration_sessions(id),
  event_type        text NOT NULL CHECK (event_type ~ '^[a-z][a-z0-9_.]*$'),
  sequence          bigint,
  occurred_at       timestamptz NOT NULL,
  received_at       timestamptz NOT NULL DEFAULT now(),
  payload           jsonb NOT NULL,
  payload_ref       text,
  applied           boolean NOT NULL,
  PRIMARY KEY (connection_id, external_event_id)
);
CREATE INDEX integration_events_session_idx ON integration_events (session_id, received_at);
CREATE FUNCTION integration_events_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'integration_events is append-only';
END $$;
CREATE TRIGGER integration_events_no_update BEFORE UPDATE OR DELETE ON integration_events
  FOR EACH ROW EXECUTE FUNCTION integration_events_immutable();
`,
  },
  {
    id: 8,
    name: "execution_policy_settings",
    sql: `
-- Limits and agent selection in force for the current attempt, stored next to its policy snapshot.
ALTER TABLE executions ADD COLUMN policy_settings jsonb;
`,
  },
];
