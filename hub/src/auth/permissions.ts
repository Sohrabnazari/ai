/**
 * Role to permission mapping. Role names come from the kit's H1 identity schema; the mapping
 * itself is proposed here (the kit leaves it open) and needs owner sign-off.
 */
export const roles = ["viewer", "member", "maintainer", "admin", "owner"] as const;
export type Role = (typeof roles)[number];

export const permissions = [
  "project.read",
  "approval.read",
  "task.write",
  "task.plan",
  "execution.request_permission",
  "project.write",
  "agent.dispatch",
  "workspace.exec_allowlisted",
  "integration.manage",
  "integration.ingest",
  "project.create",
  "policy.modify",
  "approval.decide",
] as const;
export type Permission = (typeof permissions)[number];

const grants: Record<Role, readonly Permission[]> = {
  viewer: ["project.read", "approval.read"],
  member: ["task.write", "task.plan", "execution.request_permission"],
  maintainer: ["project.write", "agent.dispatch", "workspace.exec_allowlisted", "integration.manage"],
  admin: ["project.create", "policy.modify", "approval.decide", "integration.ingest"],
  owner: [],
};

/** Each role includes every permission of the roles below it. */
export function permissionsFor(role: Role): Set<Permission> {
  const result = new Set<Permission>();
  for (const candidate of roles) {
    for (const permission of grants[candidate]) {
      result.add(permission);
    }
    if (candidate === role) {
      break;
    }
  }
  return result;
}

export function roleAllows(role: Role, permission: Permission): boolean {
  return permissionsFor(role).has(permission);
}
