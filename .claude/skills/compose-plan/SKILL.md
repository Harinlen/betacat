---
name: compose-plan
description: Turn the current conversation or a provided draft file into a plan written in this repo's six-section plan format (Objective, Context, Scope, Acceptance Criteria, Constraints, Verification) and saved in the correct place under docs/. Use when the user asks to compose or create a plan, wants a rough idea written up as a plan, or invokes /compose-plan (optionally with a draft file path). This is for agent-executable plan flows — other docs need not use this structure.
---

# Compose Plan

Follow the procedure in `.agents/skills/compose-plan/SKILL.md` — the single source for this flow, shared by every agent (not just Claude). Read that file and do exactly what it says: compose a plan from the current conversation or a provided draft file per `docs/workflow/plan-compose.md`, propose a location under `docs/` and confirm it, write the plan, then verify it passes `docs/workflow/plan-check.md`.
