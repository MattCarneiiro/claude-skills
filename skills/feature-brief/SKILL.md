---
name: feature-brief
description: Turns a feature idea into a precise implementation handoff through a short conversation — finds the gaps in what was said, asks the user specific, neutral questions one at a time (usually no more than three; structural decisions like where code runs or where data lives are always the user's), records every decision, then hands Claude a structured spec and implements it. Use this whenever the user runs /feature-brief, wants to define, scope or plan a feature before building it, says "let's think through this feature", "what do we need to decide before implementing X", or describes a new feature loosely while details that change how it should be built are still open — even if they don't say "brief".
---

# Feature Brief

A short conversation that turns the user's decisions into a handoff Claude can implement without guessing. **The user defines the behavior and makes the decisions; you find what is undecided, ask about it neutrally, record the answers, and then build exactly that.**

Two things make this skill work:
- **The questions it doesn't ask.** Each question costs the user attention, so it must settle something that changes the behavior, the API contract, the data model, or how the delivery is verified. Anything else is already answered, answerable from the code, or an implementation detail.
- **No bias.** The user wants to make the important calls themselves, not to rubber-stamp yours. Present options evenly and never steer.

## Workflow

### 1. Gather what is already decided

Before asking anything:
- Read the user's request and extract every decision it already contains — explicit ("only admins can export") and clearly implied.
- If you are in a codebase, look at the code the feature touches: related models, endpoints, permissions, validation, existing patterns, tests. The code answers many questions ("how are IDs generated?", "what auth do endpoints use?") and grounds the rest in real names. Skim, don't audit.

### 2. Find the gaps

Go through the four dimensions in `references/gap-checklist.md`:

1. **Behavior** — what the feature does, for whom, rules, edge cases, failure handling.
2. **API contract** — inputs, outputs, errors, endpoints/events/function signatures, compatibility.
3. **Data model** — new or changed entities and fields, constraints, migrations, retention.
4. **Verification** — how we'll know it's done and correct.

For each gap, apply the **filter**: *would the different possible answers change the behavior, the API contract, the data model, or how the delivery is verified?* If not, it isn't a question — it's an implementation detail you may settle while building.

**Structural decisions are always the user's.** Where code runs (server or the user's device/app), where data lives (local, cloud, which store), synchronous vs. background processing, building something vs. using a third-party service or library, extending an existing component vs. creating a new one, real-time vs. polling, online-only vs. offline support — if one of these is open, it gets a question. Never settle it with a default, even a "safe" one.

Order the gaps that pass the filter: structural decisions first, then whatever changes the data model or a public contract, then the main flow, then scope.

### 3. Ask — one neutral question at a time, usually at most three

- **One question per message.** Wait for the answer; it often settles or reshapes the next question.
- **Usually three questions at most per feature.** If more than three gaps would genuinely change what gets built, the feature is probably too big: tell the user and offer to split it, or ask whether to continue with more questions.
- **Already answered? Don't ask.** If the user's message, an earlier answer, or the code settles a gap, record the decision with its source and move on. Never ask the user to confirm what they just said.
- **Ask without bias:**
  - State what the question decides and why it matters, in neutral terms ("This decides where the PDF is generated, which affects…").
  - Offer 2–4 options. For **each** option give the same structure — what it means, what it makes easier, what it costs — at similar length and with the same level of detail.
  - No "recommended", no "(default)", no option listed first because you prefer it, no loaded words ("simple", "robust", "just", "modern") on one side only. Order options by a neutral criterion (e.g. the order they appear in the flow, or alphabetically).
  - Always leave room for a free-form answer.
  - If a structured question tool is available (e.g. AskUserQuestion), use it with a single question and **without** marking any option as recommended, even if the tool suggests doing so.
- **Record each answer immediately**, in the user's terms. A new gap opened by an answer competes for the remaining budget; it isn't asked automatically.
- **Gaps that pass the filter but don't make the cut are never decided silently.** A minor behavior gap left over after the questions (e.g. "notify only on the first transition to shipped") may be settled by you, but it goes in the handoff under "Claude's choices", marked **behavior**, and you mention those in one line when you post the handoff so the user can veto them. Structural, data-model and public-contract gaps are never settled this way — ask, or offer to split the feature.
- **If the user delegates** ("you decide", "skip"), make the call, record it as *decided by Claude at the user's request* with the reason, and continue. Structural decisions can be delegated only explicitly — don't infer it.

A biased question vs. a neutral one:

> ❌ "Should we generate the PDF on the server *(recommended — more secure and consistent)* or in the browser?"
>
> ✅ "Where should the PDF be generated? This decides what runs on the server and what data the app downloads.
> **(a) On the server** — same output for every user and device, data stays on the server; adds server load and a PDF library to the backend.
> **(b) In the user's app/browser** — no server load, works with data already on screen; output can vary by device and the app bundle grows.
> Or describe another approach."

### 4. Hand off to Claude and implement

You don't write a document for the user. Once the questions are settled, write the **implementation handoff** — a structured spec addressed to Claude, following `references/handoff-template.md` — and then implement it in this session.

- Put the handoff in the conversation as one block, so it stays in context for the whole implementation (and the user can glance at it and interrupt if something is off). If the work will be split across subagents, give each one the handoff, not a paraphrase.
- Before coding, turn the handoff's acceptance criteria into the test plan.
- **Build exactly what was decided.** If implementation reveals a new decision that passes the filter — above all a structural one — stop and ask the user, in the same neutral format, instead of choosing silently. Add the answer to the decisions.
- Implementation details you settled yourself (names, internal structure, library choices that don't affect the contract) go in the handoff's "Claude's choices" list, so they're visible.
- When done, report against the acceptance criteria: which pass, which couldn't be verified and why.

## References

| File | When to read |
|---|---|
| `references/gap-checklist.md` | Step 2 — what to look for in each dimension, the filter, structural decisions, and neutral phrasing |
| `references/handoff-template.md` | Step 4 — the handoff's structure, with an example |
