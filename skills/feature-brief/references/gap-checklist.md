# Gap checklist

Use this to find what is still undecided. Most items will already be answered by the request, the code, or common sense — those become recorded decisions, not questions.

## The filter

A gap becomes a **question** only if the plausible answers lead to a different:
- **behavior** — what users see or what the system does;
- **API contract** — what callers send, receive, or must handle;
- **data model** — what is stored, how, and for how long;
- **verification** — what the acceptance criteria are.

If every plausible answer leads to the same result, it's not a question. If the answer is cheap to change later (UI copy, a log message, an internal function name), it's an implementation detail: Claude settles it while building and lists it under "Claude's choices" in the handoff.

**Ask if** → the gap passes the filter **and** it can't be answered from the request, an earlier answer, or the code.

## Structural decisions — always the user's

These shape the project's architecture and are expensive to reverse. When one is open, it is always asked — never settled with a default:
- **Where code runs:** server, the user's device/app/browser, an edge function, a background worker.
- **Where data lives:** local storage, the existing database, a new store, a third-party service; what is cached and where.
- **Processing model:** synchronous in the request vs. background job/queue; real-time push vs. polling.
- **Build vs. buy:** implementing it vs. a third-party service or a new library that becomes part of the contract or the architecture.
- **Placement:** extending an existing component/service vs. creating a new one.
- **Connectivity:** online-only vs. offline support and sync.
- **Who owns the data:** per user, per account/tenant, global.

## 1. Behavior

- Who can use it? Which roles, plans, tenants — and what do the others see?
- What triggers it? A user action, a schedule, an event, an API call?
- The main flow, step by step — is any step ambiguous?
- Limits: maximum sizes, rates, quantities, time windows.
- Edge cases: empty states, duplicates, concurrent edits, partial failure, retries.
- What happens on failure — and what does the user see?
- Interaction with existing features: does it change, replace, or conflict with anything?
- Is it reversible? (undo, cancel, delete, refund)
- Notifications or side effects (emails, webhooks, audit logs).

## 2. API contract

- New or changed endpoints, events, commands, or public functions.
- Inputs: required vs. optional fields, formats, validation rules.
- Outputs: shape, pagination, sorting, what's included.
- Errors: which cases, which codes/types, what the caller can do about them.
- Sync or async? (immediate response vs. job + status/callback)
- Idempotency for retried requests.
- Backward compatibility: who calls the existing contract, and does this break them? Versioning?
- Auth: who may call it, and with which permission.

## 3. Data model

- New entities, or new fields on existing ones? Names and types.
- Constraints: uniqueness, required fields, valid ranges, relationships, cascade on delete.
- Source of truth: stored, computed on the fly, or cached?
- Migration of existing data: backfill, defaults for old rows, downtime.
- History: do we keep previous values or an audit trail?
- Retention and deletion: how long, and what happens on user/account deletion (privacy).
- Volume: does expected growth need an index or archival?

## 4. Verification

- What does "done" look like from the user's point of view?
- Which acceptance criteria prove each behavior rule? (Given / When / Then)
- Which edge cases must have tests?
- Non-functional requirements that are actually checked: performance targets, limits, accessibility, security.
- Rollout: feature flag, gradual release, metrics or logs that show it works in production.

## Ordering the gaps that pass the filter

Ask first about:
1. **structural decisions** (above);
2. what changes the **data model** or a **public contract** (expensive to change after release);
3. what changes the main flow;
4. what decides scope (a "yes" can double the work).

If more than about three gaps remain, the feature is probably too big — offer to split it, or ask the user whether to continue.

## Phrasing a question without bias

The user makes these decisions. The question's job is to make the choice clear, not to lead to an answer.

- One decision per question.
- Say what it decides, neutrally: "This decides where… and affects…".
- 2–4 options. Give **every** option the same structure — what it means, what it makes easier, what it costs — at similar length and detail.
- Order options by a neutral criterion (flow order, alphabetical), never by preference.
- No "recommended", "default", "standard", "best practice" labels. No evaluative words on one side only ("simple", "robust", "just", "modern", "overkill").
- Don't pre-fill the answer in the explanation ("since security matters, …").
- Leave room for a free-form answer.
- Use the domain's and the codebase's terms, not generic ones.
- Check before sending: if someone read only this question, could they tell which option you prefer? If yes, rewrite it.
