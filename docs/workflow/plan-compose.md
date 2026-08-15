Plan Compose turns a rough, under-specified request into a plan that is specified enough to implement.

# Objective

Produce a clear, precise plan — a Markdown document, following Markdown syntax — that specifies one part of the project well enough to both explain it to a reader and guide its implementation without further discovery. Passing [plan check](plan-check.md) is the bar it must clear, not the purpose of the work. A finished run leaves one such plan; nothing is implemented yet.

# Context

- Project: betacat
- Repo(s): docs
- Load first:
  - a conversation history between the user and an agent, or a designated draft file (a rough, possibly irregular plan); the raw material to distill the plan from.

# Scope

## In Scope

- Distill the plan from the input — pull everything in the conversation or draft that maps to a plan section, organize it into the six sections below, and where the input is missing or too vague, discuss with the user to complete it; never guess.
- Write the plan as a Markdown file: its six sections are level-1 (`#`) headings in the fixed order below, and file paths, identifiers, and commands go in backticks. Each section below gives its purpose, format, required content, and what to gather.
- **Objective** (`# Objective`) — what the work delivers and the end-state it leaves.
  - *Format:* one or two sentences of prose under the heading; no list.
  - *Must contain:* the concrete deliverable(s), and the finished state — what will exist at the end that does not now.
  - *Gather:* from the input, what must exist when this is done and the root need behind it; push past activities ("improve X") to a definite end state.
- **Context** (`# Context`) — everything an implementer needs to start without further discovery.
  - *Format:* a bullet list. `Project:` and `Repo(s):` as one `- Label: value` line each; `Load first:` as a line with nested bullets under it — one per entry, a file path in backticks or a named pattern, followed by a one-line reason. Any tracker, thread, or design-doc references as extra `- Label: value` lines (the value a link or a bare id).
  - *Must contain:* Project, Repo(s), and a Load-first list (each entry with a reason it matters). References are optional.
  - *Gather:* which project path the work lives under; which repo or subfolder (the project is a mono-repo, so usually a subdirectory); which existing files, entry points, and patterns to read first, and why each matters.
- **Scope** (`# Scope`) — the concrete deliverables, and what is explicitly excluded.
  - *Format:* two level-2 subsections, `## In Scope` and `## Out of Scope`, each a bullet list. Put each deliverable in **bold** (identifiers in backticks) with nested sub-bullets for its fields or shape.
  - *Must contain:* In Scope — every deliverable pinned to its full contract (interface, inputs, outputs, values, behavior); Out of Scope — the specific adjacent work a reader might assume is included but isn't.
  - *Gather:* each deliverable and the contract that fixes it; then the neighbouring work to rule out.
- **Acceptance Criteria** (`# Acceptance Criteria`) — the yes/no conditions that prove each deliverable is done right.
  - *Format:* a bullet list; one strictly binary condition per bullet — each answerable by a single yes/no, never bundling conditions for multiple deliverables into one bullet; identifiers in backticks.
  - *Must contain:* at least one yes/no condition for every In-Scope deliverable, covering failure handling, edge cases, and preconditions such as permission or missing config.
  - *Gather:* for each deliverable, what would make it pass or fail — the happy path plus the failure, edge, and precondition cases.
- **Constraints** (`# Constraints`) — the rules the implementation must respect, and how to decide what the input left open.
  - *Format:* a bullet list; reused patterns and literal values in backticks. Give the decision policy as a bolded label line (`- **Decision policy (headless forks):**`) with one nested bullet per decision — the decision in **bold**, its default, and the condition to deviate.
  - *Must contain:* the patterns to reuse and to avoid, any verbatim values, placement rules, and — for every open decision — a default plus a deviation condition so a headless run never blocks.
  - *Gather:* which existing patterns to reuse or avoid; values that must stay verbatim; where logic must and must not live; and every decision still open.
- **Verification** (`# Verification`) — the concrete checks that prove the acceptance criteria are met.
  - *Format:* a bullet list; commands in backticks.
  - *Must contain:* a check for every acceptance criterion, named tests for error-prone logic, and the exact command that matches CI for the changed area.
  - *Gather:* how each criterion will be proven (manual or automated), which logic needs tests, and the CI-matching command.

## Out of Scope
- Implementing, or preparing to implement, the plan.
- Inventing content the input doesn't support and the user hasn't confirmed — gather it or ask, never assume.
- Restating or redefining check's pass/fail bar; that lives in [plan check](plan-check.md).

# Acceptance Criteria

- The produced plan passes **every** check in [plan check](plan-check.md).
- Every section is drawn from the input or from what the user stated or approved — not an assumption made on their behalf.
- Every gap the input left is either resolved with the user, or carried into the plan's Constraints as a default plus a deviation condition.

# Constraints

- **Work from the root need, not a template.** Distill from why the user wants this; do not fill the six sections mechanically. (AGENTS.md)
- **Any unclear point → stop and discuss before writing.** Whenever anything about the plan is unclear or under-specified — not just the objective or motive — stop and discuss with the user first; never write the doc on a guess or an assumption. (AGENTS.md)
- **One plan, one coherent unit of work.** If the input splits into independent deliverables, say so and compose them as separate plans rather than forcing them into one.
- **Read before you write.** Read the files the plan's Context will cite before writing, so its Load-first entries are real, specific, and correctly reasoned.
- **Structure.** The plan is a Markdown file following Markdown syntax: the six sections in order, only `#`/`##` headings, In Scope / Out of Scope as the only subsections — so check's Structure check passes.

# Verification

- Run [plan check](plan-check.md) against the plan and confirm the verdict is **Pass** before declaring it done; if it fails, revise and re-run until it passes.
- Confirm each of the plan's six sections traces to the input or to something the user said or approved.
- Confirm the run produced only the plan — nothing was implemented.
