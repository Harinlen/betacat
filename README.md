# BetaCat

BetaCat 是一个面向事务的自动化代码编写系统。它的目标不是简单地生成代码片段，而是把“理解需求、修改代码、验证结果、沉淀经验”组织成可追踪、可回滚、可复用的事务。

名字中的 Cat 代表活力、好奇心和探索精神；BetaCat 也有意与 AlphaGo 形成呼应：如果 AlphaGo 象征在封闭规则中寻找最优策略，BetaCat 则希望在开放的软件工程环境中稳健探索、协作和交付。

## 技术约定

BetaCat 默认使用 Python 实现，目标兼容 Python 3.11 及以上版本。

这一选择优先服务于项目的核心目标：让自动化 Agent 编程舰队拥有简洁统一的运行环境、成熟的工程生态，以及足够现代的语言能力来支撑异步任务、类型标注、测试验证、命令行工具和服务端扩展。

## 新 clone 的一次性设置

```
git config core.hooksPath scripts/git-hooks
```

这一条把仓库自带的 git 钩子接上。此后每次 `git commit` 会自动运行 `.pre-commit-config.yaml` 里声明的检查（ruff format、ruff check、单文件 400 行上限）；钩子脚本本身在 `scripts/git-hooks/` 里随仓库分发，工具由 `uvx` 按需获取，除 [uv](https://docs.astral.sh/uv/) 外无需预装任何东西。不做这一步，提交不会被检查。
