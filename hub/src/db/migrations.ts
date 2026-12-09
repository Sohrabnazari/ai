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
];
