import { createCipheriv, createDecipheriv, createHmac, randomBytes, timingSafeEqual } from "node:crypto";

/**
 * Integration types from docs/external-agent-integration.md. The Hub implements no external control
 * channel yet, so every type is observation-only here: an attached session gets no controls until an
 * adapter for that provider implements them (H0-01 decides which CLIs can be attached at all).
 */
export const INTEGRATION_TYPES = [
  { type: "cli_process", description: "Starts and monitors a CLI (managed runs use workflow runs instead)" },
  {
    type: "local_companion",
    description: "Reports permitted session metadata from a registered local repository",
  },
  { type: "ide_extension", description: "Registers sessions and forwards user-approved events" },
  { type: "provider_api", description: "Connects to a remote agent API" },
  { type: "webhook", description: "Receives provider, Git, issue-tracker or CI events" },
  { type: "git", description: "Branches, commits, pull requests, checks and review status" },
  { type: "ci", description: "CI results and test evidence" },
  { type: "custom", description: "Implements the versioned capability and event contracts" },
] as const;
export type IntegrationType = (typeof INTEGRATION_TYPES)[number]["type"];

export const CAPABILITY_KEYS = [
  "start",
  "stream_events",
  "resume",
  "cancel",
  "structured_output",
  "patch_export",
  "usage_reporting",
  "permission_callbacks",
  "workspace_binding",
] as const;
export type Capabilities = Record<(typeof CAPABILITY_KEYS)[number], boolean>;

/** Controls the Hub can actually exercise on an external session today: none. */
export const HUB_EXTERNAL_CONTROLS: readonly string[] = [];

export function sessionControls(capabilities: Capabilities, controlMode: "observed" | "attached"): string[] {
  if (controlMode === "observed") return [];
  return (["cancel", "resume"] as const).filter(
    (control) => capabilities[control] && HUB_EXTERNAL_CONTROLS.includes(control),
  );
}

// -------------------------------------------------------------- signing secrets

/** AES-256-GCM, bound to the connection id. Layout: iv (12) | tag (16) | ciphertext. */
export function sealSecret(key: Buffer, connectionId: string, secret: Buffer): Buffer {
  const iv = randomBytes(12);
  const cipher = createCipheriv("aes-256-gcm", key, iv);
  cipher.setAAD(Buffer.from(connectionId));
  const body = Buffer.concat([cipher.update(secret), cipher.final()]);
  return Buffer.concat([iv, cipher.getAuthTag(), body]);
}

export function openSecret(key: Buffer, connectionId: string, sealed: Buffer): Buffer {
  const decipher = createDecipheriv("aes-256-gcm", key, sealed.subarray(0, 12));
  decipher.setAAD(Buffer.from(connectionId));
  decipher.setAuthTag(sealed.subarray(12, 28));
  return Buffer.concat([decipher.update(sealed.subarray(28)), decipher.final()]);
}

export const SIGNATURE_WINDOW_SECONDS = 300;

export function sign(secret: Buffer, timestamp: string, rawBody: string): string {
  return `v1=${createHmac("sha256", secret).update(`${timestamp}.${rawBody}`).digest("hex")}`;
}

/** Constant-time check of `v1=<hex>` over `<timestamp>.<raw body>`, inside the replay window. */
export function verifySignature(
  secret: Buffer,
  timestamp: string | undefined,
  signature: string | undefined,
  rawBody: string,
  now = Date.now(),
): "ok" | "missing" | "stale" | "mismatch" {
  if (!timestamp || !signature || !/^\d{1,12}$/.test(timestamp)) return "missing";
  if (Math.abs(now / 1000 - Number(timestamp)) > SIGNATURE_WINDOW_SECONDS) return "stale";
  const expected = Buffer.from(sign(secret, timestamp, rawBody));
  const given = Buffer.from(signature);
  return given.length === expected.length && timingSafeEqual(given, expected) ? "ok" : "mismatch";
}

// -------------------------------------------------------------- event handling

const SENSITIVE_KEY =
  /token|secret|password|passwd|authorization|cookie|api[_-]?key|credential|private[_-]?key/i;

/** Event payloads are untrusted: sensitive-looking keys are replaced before anything is stored. */
export function redact(value: unknown, depth = 0): unknown {
  if (depth > 8) return "[truncated]";
  if (Array.isArray(value)) return value.map((item) => redact(item, depth + 1));
  if (value && typeof value === "object") {
    return Object.fromEntries(
      Object.entries(value).map(([key, item]) => [
        key,
        SENSITIVE_KEY.test(key) ? "[redacted]" : redact(item, depth + 1),
      ]),
    );
  }
  return value;
}

export type SessionStatus = "registered" | "running" | "succeeded" | "failed" | "cancelled";
const TERMINAL: Record<string, SessionStatus> = {
  "execution.completed": "succeeded",
  "execution.failed": "failed",
  "execution.cancelled": "cancelled",
};
const STARTED = new Set(["session.started", "execution.started", "execution.progress"]);

/**
 * The status an event moves a session to, or null when it changes nothing. Terminal states are
 * final, so late or replayed events can never move a session backward. External events never touch
 * the task itself: completion still needs verification, review and approvals.
 */
export function nextSessionStatus(current: SessionStatus, eventType: string): SessionStatus | null {
  if (current === "succeeded" || current === "failed" || current === "cancelled") return null;
  const terminal = TERMINAL[eventType];
  if (terminal) return terminal;
  if (current === "registered" && STARTED.has(eventType)) return "running";
  return null;
}
