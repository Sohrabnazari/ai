# Decision Engine contract

## Responsibility

Provide typed, evidence-grounded signals to the existing deterministic task/model router. The decision engine does not own task state, model eligibility, permissions, execution, billing, or approval.

## Request contract

The first adapter targets AvalAI native System One: POST https://api.avalai.ir/v1/systemone. Authentication is a server-side Bearer token from AVALAI_API_KEY. Required fields are model, state, and a non-empty questions map. Jev primitives are choice, score, and noul.

Keep the Decisions API separate: its input field, question array, and response format are not interchangeable with System One.

## Input rules

- state is a string, object, or array; do not send a top-level number or boolean.
- Every question has a stable caller-owned ID and explicit instructions.
- Choice uses an allowlisted map of labels to descriptions.
- Score uses an ordered array of level descriptions. Positions are zero-based; returned score may be fractional.
- Noul evaluates one concrete proposition and returns a Jev value from 0 to 1.
- All questions in one request evaluate the same state independently. Dependent judgments require another request.
- Keep evidence compact, authorized, relevant, and versioned.

## Response validation

- Require a JSON object with an answers object and every expected answer ID.
- Require each answer type to match its request primitive.
- Choice: selected label must be one of the submitted keys. Validate returned confidence/probabilities as finite values in [0, 1]. Probability maps may be partial; never fill missing keys with zero or require partial maps to sum to one.
- Score: require a finite score in [0, number_of_levels - 1]. Validate optional legend and probability keys against the submitted rubric. Do not require exact equality between rounded score and displayed probabilities.
- Noul: require a finite value in [0, 1]. It is a proposition signal, not authorization.
- Reject unknown answer types, unknown labels, missing answers, NaN/infinity, and malformed payloads.
- Preserve request ID, requested alias, rubric version, usage, and estimated cost when returned.

## Decision record

Record decision/task/project IDs, timestamp, provider, endpoint, requested alias, catalog snapshot, schema/rubric versions, question IDs/types, scoped evidence references and hashes, typed answers, validation outcome, policy version, route candidates, selected route, reason codes, approval/budget references, AvalAI request ID, usage/cost/latency/retries/errors, execution run ID, actual runtime/model/transport, and final verification outcome.

## Fail-closed policy

Missing key, unavailable provider, timeout, HTTP error, malformed JSON, incomplete answers, unknown choice, invalid numeric values, stale catalog, budget denial, missing paid-API approval, or unresolved policy conflict must return blocked or human-review. Never silently switch provider, model, endpoint, transport, billing mode, or rubric version.

Jev answers never grant tools, write access, credentials, shell commands, repository operations, PR creation, merge, release, deployment, or budget increases.

## Orchestration

Claude Code remains the lead orchestrator. Existing subscription execution remains the default. AvalAI is an opt-in decision provider and may become an opt-in API worker only through a separately reviewed adapter. Existing two-writer maximum and isolated-worktree rules remain in force.

## Acceptance

- Request/response schemas parse as JSON Schema Draft 2020-12.
- Fixtures exercise choice, score, Noul, sparse probabilities, and invalid/missing answers.
- Offline validation requires no network or credentials.
- Live provider verification is operator-run and is not claimed by offline CI.
