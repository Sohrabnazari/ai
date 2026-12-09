import contract from "../contracts/task-state-machine.json" with { type: "json" };

/**
 * Task state machine, loaded from the kit's registry/task-state-machine.json (vendored and
 * pinned in contracts/). The Hub never defines its own transitions.
 */
export type TaskState = (typeof contract.states)[number];

export interface Transition {
  from: string;
  to: string;
  action: string;
  approval_required: boolean;
}

const transitions: readonly Transition[] = contract.transitions;
const states = new Set<string>(contract.states);
const terminal = new Set<string>(contract.terminal_states);

export const initialState = contract.initial_state;

export function isTerminal(state: string): boolean {
  return terminal.has(state);
}

export function isKnownState(state: string): boolean {
  return states.has(state);
}

export type TransitionCheck =
  | { ok: true; transition: Transition }
  | { ok: false; reason: "terminal_state" | "unknown_action" };

/** Resolves an action from the current state. Actions, not target states, drive the machine. */
export function resolveTransition(from: string, action: string): TransitionCheck {
  if (terminal.has(from)) {
    return { ok: false, reason: "terminal_state" };
  }
  const transition = transitions.find((item) => item.from === from && item.action === action);
  return transition ? { ok: true, transition } : { ok: false, reason: "unknown_action" };
}

export function allowedActions(from: string): string[] {
  return transitions.filter((item) => item.from === from).map((item) => item.action);
}

export function allowedTransitions(from: string): Transition[] {
  return transitions.filter((item) => item.from === from);
}
