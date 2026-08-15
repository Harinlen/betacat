# Skills

可复用的 agent 技能以 `.agents/skills/<skill-name>/SKILL.md` 为**单一事实来源**——每个技能一个目录，内含带 frontmatter 的 `SKILL.md`，完整流程写在其中，所有 agent 通用。使用某项技能时，读取对应文件并按其中步骤执行。

## 现有技能

- `.agents/skills/compose-plan/SKILL.md` — 把当前对话或一份草稿提炼成一份计划（遵循 `docs/workflow/plan-compose.md`），经确认后产出到 `docs/` 下正确位置。

## Agent 适配层

共享流程就放在 `.agents/skills/`，Codex 等原生读取该目录、无需额外适配。技能发现目录不同的 Agent，只放一个**指向共享流程的 wrapper**，不承载独立流程：

- Codex：直接读取 `.agents/skills/<skill-name>/SKILL.md`（即共享流程本身）。
- Claude Code：`.claude/skills/<skill-name>/SKILL.md` 带自己的触发 frontmatter，正文只写一句「Follow the procedure in `.agents/skills/<skill-name>/SKILL.md`」。
- 其他 Agent 如果需要自己的技能入口，也照此在对应目录创建 wrapper，指向 `.agents/skills/<skill-name>/SKILL.md`。

## 新增或修改技能

任何 Agent 都可以改这些文件，但必须遵守：

1. 先修改 `.agents/skills/<skill-name>/SKILL.md` 里的共享流程。
2. 再同步更新各 Agent 的 wrapper 描述和触发词。
3. wrapper 只能指向共享流程，不得复制或改写一份独立流程。
4. 如果某个 Agent 暂时没有专属技能机制，仍然通过 `AGENTS.md` 的导航找到本文档，再执行共享流程。
