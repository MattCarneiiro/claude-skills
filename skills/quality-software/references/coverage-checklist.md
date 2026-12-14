# Coverage checklist

Use this for each target unit (function, method, class, endpoint, component). The goal is to list **behaviors** to test — not lines. Not every item applies to every unit; skip what doesn't make sense, but skip it consciously.

## A. Map the unit

Before testing, answer (mentally or in the plan):
- What goes in? (parameters, state, external dependencies)
- What comes out? (return value, side effects, exceptions, events, writes to a database/file)
- What decisions does it make? (every `if`, `switch`, `?:`, `&&`/`||`, `try/catch`, early return, loop)
- Who depends on it? (heavily used units deserve more rigor)

## B. Behaviors to cover

### 1. Happy path
- [ ] Typical input produces the expected output (with an assertion on the value, not just "didn't fail").
- [ ] If there are side effects, check that they happened (call made, record saved, event emitted).

### 2. Branches and decisions
- [ ] Every branch of every `if`/`switch` has at least one test — including the implicit `else`.
- [ ] Compound conditions (`a && b`, `a || b`): test the cases where each part decides the outcome.
- [ ] Early returns / guard clauses.
- [ ] The default case of a `switch`/`match`.

### 3. Edge values
- [ ] Empty: string `""`, list `[]`, map `{}`, `null`/`None`/`undefined`/`nil`, zero.
- [ ] Limits: minimum, maximum, just below and just above each threshold (`>=` vs `>` is where the bug lives).
- [ ] One element vs. many.
- [ ] Numbers: negative, zero, decimal, very large, rounding (money!).
- [ ] Text: Unicode/accents, leading/trailing spaces, upper/lower case, very long.
- [ ] Dates: time zones, month/year rollover, leap years, daylight saving time.

### 4. Errors and invalid input
- [ ] Invalid input raises the right error (type and a relevant message), not a generic crash.
- [ ] Dependency failure (network, database, file, API) is handled as the code promises: retry, fallback, error propagated.
- [ ] A `catch` that swallows the error: is there a test showing what happens?
- [ ] Resources are released even on error (files, connections, locks).

### 5. State and order
- [ ] Calling twice (idempotency, when promised).
- [ ] Different order of operations, when the object holds state.
- [ ] Initial state vs. state after use.
- [ ] Concurrency, if the unit is used in parallel (race conditions, async without await).

### 6. Contracts and integrations
- [ ] Endpoints/handlers: success and error status codes, payload validation, authentication/authorization (access denied is a behavior!).
- [ ] Serialization round trip (object → JSON → object).
- [ ] UI components: render loading / empty / error / with-data states; main interactions.

### 7. Regression
- [ ] Bugs already fixed (see `git log --grep fix`) have a test that would stop them from coming back?

## C. Prioritization

When time is limited, in this order:
1. Business logic and calculations (money, permissions, rules).
2. Code that changed a lot recently (the `coverage_gaps.py` ranking already weighs this).
3. Error handling at boundaries (IO, network, user input).
4. Heavily reused utilities.
5. Last: getters/setters, glue, generated code — usually not worth it.

## D. Is the test good?

Before considering a test done:
- [ ] **Would it fail if the code broke?** Mentally flip a condition or swap a `+` for a `-` in the code: does any test catch it? If not, the assertion is weak. (Mutation testing automates this question.)
- [ ] Tests observable behavior, not implementation details (doesn't break on a legitimate refactor).
- [ ] One reason to fail per test; the name states the behavior (`returns_zero_when_cart_is_empty`, `"rejects expired token"`).
- [ ] Deterministic: no real clock, real network, unseeded randomness or order dependence.
- [ ] Mocks only at the boundary (network, clock, external database). Mocking the unit under test is a sign of a useless test.
- [ ] Arrange / Act / Assert are visible; test data is minimal and readable.
- [ ] Follows the conventions of the tests the project already has.
