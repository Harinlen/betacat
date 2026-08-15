Plan Check decides whether a plan is specified enough to implement against, before any code is written.

# Objective

Return a binary verdict — **Pass** or **Fail** — on whether an input plan is complete and specific enough to implement against without further discovery, judged section by section against the standard a plan must meet. On Fail, hand back the exact gaps so the plan can be revised. A finished run leaves a verdict and, if failed, a gap report — nothing else changes.

# Context

- Project: betacat
- Repo(s): docs
- Load first:
  - the plan under review — one file authored to the six-section structure this workflow enforces.

# Scope

## In Scope
- Read the plan and evaluate it against every check in Acceptance Criteria — one per section of the plan, plus Structure. Where a check names the plan's own section, it says "the plan's *Scope* section" so the check's sections and the plan's never blur.
- Emit one verdict (Pass / Fail), and on Fail name every failing check and the specific detail it lacks.

## Out of Scope
- Editing, completing, or reformatting the plan — the check reports gaps, it does not close them.
- Any implementation, or preparation to implement.
- Judging whether the plan's *approach* is good. The only question is whether it is *specified enough to build without further discovery*.

# Acceptance Criteria

A plan passes only if **every** check below is `yes`. Each check is named for the plan section it judges, except **Structure**, which spans all sections. Work through all of them in the order listed — do not stop at the first `no`. A complete gap report needs every failure, so record each check's yes/no and, on any `no`, return Fail (see Constraints).

**Structure** — passes when:
- all six sections are present, in order: Objective, Context, Scope, Acceptance Criteria, Constraints, Verification;
- the plan uses only `#` and `##` headings — no `###` or deeper. In Scope / Out of Scope are its only subsections.
- *Reject:* a missing or reordered section, or any level-3 heading.

**Objective** — passes when:
- it names the concrete deliverable(s) and why they exist, in one or two sentences;
- it states the finished state — what will exist at the end that does not exist now — not an activity.
- *Reject:* aspirational framing ("improve", "explore", "make better") with no definite end state.

**Context** — passes when it contains these three required items:
- **Project** — the working path the change lives under.
- **Repo(s)** — the specific project's repo, or the name of its subfolder. The whole project is built as a mono-repo, so this is normally a subdirectory within it, not a separate repository.
- **Load first** — the specific files, entry points, and patterns to read before coding, each with a one-line reason it matters (the pattern to mirror, the constraint to respect).
- Any further items (tracker/story links, discussion threads, design docs, etc.) are allowed and treated as supporting references — not judged for completeness, and never a cause of failure.
- *Reject:* any of the three required items missing; a load-first list that is absent, or that points at a whole directory instead of named files/patterns.

**Scope** — passes when both hold:
- *In Scope* — every deliverable is specified concretely enough that any implementer builds the same thing without guessing: its observable contract (names, inputs, outputs, shapes, values, error and edge behavior) and where each piece of logic lives. This holds whatever the deliverable is — an API, a function or library, a CLI, a data model, a config, a UI — the point is that everything its callers depend on is fixed here, not left open.
- *Out of Scope* — lists the specific adjacent work a reader might reasonably assume is included but isn't.
- *Reject:* a deliverable whose contract, shapes, names, or values are left to the implementer to guess; an Out-of-Scope that is absent, or a generic "nothing else" that excludes nothing specific.

**Acceptance Criteria** — passes when:
- every In-Scope deliverable maps to at least one strictly yes/no condition;
- the conditions cover more than the happy path — failure and error handling, boundary and edge cases, and preconditions such as permission or missing configuration — wherever those apply to the deliverable.
- *Reject:* any condition that needs interpretation ("works well", "fast enough"), or any In-Scope deliverable with no condition pointing at it.

**Constraints** — passes when it pins down those that apply:
- the specific existing patterns or components to reuse, and the named ones to avoid;
- any literal external-contract values that must stay verbatim;
- placement rules — where specific logic must live, and where it must not;
- a decision policy for headless/fork runs: every open decision named with a default, the condition to deviate, and an instruction to note the choice in the PR.
- *Reject:* an open decision with no default, or "reuse existing patterns" without naming which.

**Verification** — passes when it gives:
- a concrete manual or automated check for every acceptance criterion;
- named tests for the tricky or error-prone logic;
- the exact command that matches CI for the changed area — or an instruction to derive it from the repo's CI config — plus confirmation it passes.
- *Reject:* "test it" with no command named, an omitted CI command, or any acceptance criterion with no matching verification step.

# Constraints

- **Read-only.** The plan file is immutable during the check. Never edit, fix, or fill in the plan — report the gap and request a revised plan.
- **Evaluate all, in order.** Work through every check in the order listed and record each one's yes/no; do not cherry-pick, skip ahead, or stop at the first failure.
- **Any failure means Fail.** A single check answered `no` makes the whole verdict Fail — but only after all checks are recorded, so the gap report is complete.
- **Binary verdict.** Output exactly Pass or Fail. There is no "conditional pass" or "mostly passes."
- **Absence is failure, not benefit of the doubt.** A missing, empty, or vague section — or a required item within one — fails; do not charitably infer what the author "probably meant."

# Verification

Confirm the check itself ran correctly:
- All checks in Acceptance Criteria received an explicit yes/no — none skipped.
- The output is exactly one of Pass / Fail.
- On Fail, the report names each failing check and the specific missing item, phrased so the author knows what to add — never a bare "needs more detail."
- On Pass, every In-Scope deliverable was traced to at least one of the plan's acceptance criteria and one verification step.
- The plan file is byte-for-byte unchanged after the check — the read-only constraint held.
