import { createHash, timingSafeEqual } from "node:crypto";

export type ActorType = "user" | "agent" | "service";

export interface Principal {
  id: string;
  type: ActorType;
}

/**
 * Turns a request's credentials into a principal. The production implementation is OIDC; which
 * identity provider is an open H0-03 decision, so only the interface and a test double exist.
 */
export interface Authenticator {
  authenticate(authorization: string | undefined): Promise<Principal | null>;
}

/**
 * Static bearer tokens for local development and tests only. Refuses to start in production.
 * Tokens are compared by SHA-256 digest in constant time and never logged.
 */
export class StaticTokenAuthenticator implements Authenticator {
  private readonly entries: { digest: Buffer; principal: Principal }[];

  constructor(tokens: Record<string, Principal>, environment = process.env.NODE_ENV) {
    if (environment === "production") {
      throw new Error("StaticTokenAuthenticator is disabled in production; configure OIDC");
    }
    this.entries = Object.entries(tokens).map(([token, principal]) => {
      if (token.length < 24) {
        throw new Error("static tokens must be at least 24 characters");
      }
      return { digest: createHash("sha256").update(token).digest(), principal };
    });
  }

  async authenticate(authorization: string | undefined): Promise<Principal | null> {
    const match = /^Bearer ([^\s]+)$/.exec(authorization ?? "");
    if (!match?.[1]) {
      return null;
    }
    const digest = createHash("sha256").update(match[1]).digest();
    let found: Principal | null = null;
    for (const entry of this.entries) {
      if (timingSafeEqual(entry.digest, digest)) {
        found = entry.principal;
      }
    }
    return found;
  }
}
