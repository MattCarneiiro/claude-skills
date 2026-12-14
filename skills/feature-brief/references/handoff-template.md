# Implementation handoff template

The handoff is written **for Claude**, not for the user: it is the spec Claude implements from, in this session or in a subagent. It must be complete enough that whoever reads it never has to guess a decision the user made.

Keep every section; write "None" / "No change" where it doesn't apply, so the implementer knows it was considered.

```markdown
## Implementation handoff: <feature name>

**Goal:** <1–2 sentences: what the feature does, for whom, and why.>

**Decisions (made by the user — do not change without asking):**
| # | Decision | Source |
|---|---|---|
| D1 | <decision, in the user's terms> | User request / User answer (Q1) / Existing code (`path`) / Decided by Claude at the user's request |

**Behavior rules:**
1. <Testable rule: who, when, what happens.>
2. <Edge case or failure rule.>

**API contract:** <Endpoints/events/functions: request, response, errors, auth. Or "No API change.">

**Data model:** <New/changed entities and fields, constraints, migration of existing data. Or "No data model change.">

**Out of scope:** <What not to build.>

**Acceptance criteria (→ tests):**
- AC1 (rule 1): Given <state>, when <action>, then <observable result>.
- AC2 (rule 2): …

**Code to touch:** <Files, models, modules found in step 1. Or "New module".>

**Claude's choices:** <What Claude settled without asking, each with a short reason. Mark minor behavior decisions left over after the questions as **behavior** (and mention them to the user when posting the handoff); the rest are implementation details (names, internal structure, non-contract libraries). Never structural, data-model or public-contract decisions. Fill in during implementation too.>

**Stop and ask if:** a new decision comes up that changes behavior, contract, data model or verification — especially where code runs, where data lives, sync vs. background, or adding a third-party service.
```

## Rules

- Every behavior rule has at least one acceptance criterion, and every criterion references the rule it proves.
- Acceptance criteria describe observable results (a response, a stored record, a message on screen), not implementation steps.
- Decisions keep their source, so it's clear which calls were the user's.
- Use real names from the codebase.

## Example

```markdown
## Implementation handoff: CSV import of customers

**Goal:** Let account admins import customers from a CSV file, so teams migrating from spreadsheets don't create customers one by one.

**Decisions (made by the user — do not change without asking):**
| # | Decision | Source |
|---|---|---|
| D1 | Only account admins can import | User request |
| D2 | Import runs synchronously in the request, limited to 5,000 rows per file | User answer (Q1) |
| D3 | Invalid rows: import the valid ones and return a report of the rejected rows | User answer (Q2) |
| D4 | Existing customer with the same email is updated, not duplicated | User answer (Q3) |
| D5 | Uses the existing `Customer` model and `requireRole('admin')` middleware | Existing code (`src/models/customer.ts`) |

**Behavior rules:**
1. An account admin uploads a CSV with columns `name`, `email`, `phone` (phone optional).
2. Rows with a missing name or an invalid email are rejected; all other rows are imported.
3. If a customer with the same email (case-insensitive) exists in the account, its name and phone are updated.
4. Files over 5,000 rows are rejected before any row is processed.
5. Non-admins cannot import.

**API contract:** `POST /api/customers/import` (multipart, field `file`), admin only.
- 200 → `{ "created": n, "updated": n, "rejected": [{ "row": 7, "reason": "invalid email" }] }`
- 400 `FILE_TOO_LARGE` (> 5,000 rows) · 400 `INVALID_CSV` (missing required columns) · 403 for non-admins.

**Data model:** No new entities. Unique index on `(account_id, lower(email))` on `customers`; the migration first reports existing duplicates.

**Out of scope:** Other entities; scheduled imports; Excel files.

**Acceptance criteria (→ tests):**
- AC1 (rules 1, 2): Given a CSV with 3 valid rows and 1 row with an invalid email, when an admin imports it, then 3 customers exist and the response lists the 4th data row as rejected with "invalid email".
- AC2 (rule 3): Given a customer `Ana@x.com`, when a row with `ana@x.com` and a new phone is imported, then there is still one customer and its phone is updated.
- AC3 (rule 4): Given a 5,001-row file, when imported, then the response is 400 `FILE_TOO_LARGE` and no customer is created.
- AC4 (rule 5): Given a non-admin user, when they call the endpoint, then the response is 403.

**Code to touch:** `src/routes/customers.ts`, `src/models/customer.ts`, new `src/services/customerImport.ts`, migration in `db/migrations/`.

**Claude's choices:** CSV parsing with the `csv-parse` package already in `package.json`; one database transaction per file.

**Stop and ask if:** a new decision comes up that changes behavior, contract, data model or verification.
```
