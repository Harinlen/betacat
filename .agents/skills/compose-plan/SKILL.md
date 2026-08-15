---
name: compose-plan
description: Turn the current conversation or a provided draft file into a plan written in this repo's six-section plan format (Objective, Context, Scope, Acceptance Criteria, Constraints, Verification) and saved in the correct place under docs/. Use when the user asks to compose or create a plan, wants a rough idea written up as a plan, or invokes compose-plan with an optional draft file path. This is for agent-executable plan flows; other docs need not use this structure.
---

# Compose Plan

Compose a plan for this repo by following the repo's plan-compose workflow, then save it to the correct location under `docs/`. The six-section structure is the format for agent-executable plan flows here — the workflow definitions (`docs/workflow/plan-check.md`, `docs/workflow/plan-compose.md`) are themselves such flows and use it too; other docs need not.

Use this when someone asks to compose or create a plan, wants a rough idea written up as a plan, or passes a draft file to turn into a plan.

## Steps

1. **Read the workflow first.** Read `docs/workflow/plan-compose.md` and follow it exactly — it defines *how* to compose the plan (what to gather, the six sections, the Markdown format, discussing gaps, and verifying against plan-check). Do not restate or diverge from it; this procedure only adds the input source, the output location, and the save.

2. **Take the input.** The raw material is either a draft file the user provides — read it as the draft to distill — or the current conversation, when no file is given.

3. **Compose per plan-compose.md.** Distill the six sections from the input. Where anything is unclear, missing, or too vague, **stop and discuss with the user before writing — never guess** (a hard rule from plan-compose.md and AGENTS.md).

4. **Propose the location, then confirm — do not write yet.** Infer a path and filename under `docs/` from the plan's topic and its Context (Project / Repo / subfolder): a kebab-case `.md` file in the matching `docs/…` subfolder, creating the subfolder if needed. Show the user the full proposed path and wait for approval. Adjust if they redirect. Write nothing until they confirm.

5. **Write the file** at the confirmed path.

6. **Verify.** Follow plan-compose.md's Verification: check the written file against `docs/workflow/plan-check.md` and confirm the verdict is **Pass**; if it fails, revise and re-check until it passes.

## Constraints

- The input (conversation or draft file) is read-only source material — do not implement anything, and do not edit files other than the one plan this procedure creates.
- The run produces exactly one plan, at the confirmed location under `docs/`; nothing else changes.
