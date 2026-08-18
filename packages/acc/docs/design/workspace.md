# Workspace 布局

workspace 是一次编译的全部状态：acc 从这里读 plan，把代码写进这里，把每一步的报告留在这里。**磁盘上的文件就是完整状态**——崩溃后重启的 acc 靠读 workspace 恢复进度，步骤之间不在内存里传任何东西（`TaskContext` 只持有路径与 agent，见 `acc/pipeline/step.py`）。

**单一事实来源是代码**——`acc/options.py`、`acc/pipeline/__init__.py`、`acc/pipeline/step.py`、`acc/pipeline/errors.py`；本文引用的片段都取自这些文件，两者不一致时以代码为准，并修正本文。

## 总览

```
<workspace>/
├── plan/          输入。plan.md 与它引用的一切
├── reports/       输出。每步一份 markdown 报告
├── src/           产物。被编译的代码
└── tmp/           草稿。agent 的测试与临时文件
```

四个目录按「谁写它」分开，这是阻止一个步骤悄悄越界的唯一屏障：

| 目录 | 谁写 | 谁读 | 生命周期 |
|---|---|---|---|
| `plan/` | 无人。对 acc 只读 | 所有步骤 | 编译前就位,编译中不变 |
| `reports/` | 每个步骤追加一份自己的报告,不改别人的 | 后续步骤、用户 | 只增不改,是编译的完整履历 |
| `src/` | implement、revise | review(只读——判卷人不许改卷) | 编译的交付物 |
| `tmp/` | 任何步骤随意 | 无人依赖 | 随时可清空,不算状态 |

## 路径解析

workspace 提供默认值，不是牢笼：输入（plan）与工作对象（src）可以各自指到 workspace 之外，acc 自己的状态（reports、tmp）永远留在 workspace 里——workspace 的存在意义就是收容它们。

| 路径 | 默认 | 覆盖 | 先例 |
|---|---|---|---|
| plan | `<workspace>/plan/plan.md` | `--plan FILE` | `make -f` 覆盖约定的 Makefile |
| src | `<workspace>/src` | `--src DIR` | `cmake -S` 指定源码目录 |
| reports | `<workspace>/reports` | 不可覆盖 | —— |
| tmp | `<workspace>/tmp` | 不可覆盖 | —— |

覆盖以本来面目传递：`options.parse` 只把用户给的路径转成绝对路径，没给的就是没给（`None`），不预先替换成默认值。组装编译时（`build_context`）才解析——有覆盖用覆盖，没有则取 workspace 的约定位置——并当场校验存在性：plan 不是文件抛 `SpecificationMissingError`(66)，src 不是目录抛 `SourceMissingError`(66)。步骤只见 `TaskContext` 里解析完的路径，不见「默认还是覆盖」的区别。

## 各目录

### `plan/` —— 输入

固定入口是 `plan/plan.md`。plan 引用的图片、附件、参考材料与它同目录，plan 内用相对路径引用，整个目录可以原样搬走。

对 acc 严格只读：spec 就是源代码，一个改写自己 spec 的编译器等于挪动了球门（同 `TaskContext` 原有约定）。`plan/plan.md` 不存在时抛 `SpecificationMissingError`(66)。

### `reports/` —— 输出

每个步骤结束时交付一份 markdown 报告。命名带序号，反映执行顺序：

```
reports/001-implement.md
reports/002-review.md
reports/003-revise.md
reports/004-review.md
```

序号是全局递增的执行序，不是阶段编号——revise 与 review 可以循环多轮。重入的 acc 读最大序号即知上次做到哪一步。报告只增不改：它是履历，改写履历的步骤在毁掉重入的依据。

目录由 acc 在编译开始时创建（不存在则建），建不出来抛 `ReportNotWritableError`(73)。

### `src/` —— 产物

被编译的代码所在，即 agent 实际动手的地方。implement 和 revise 在这里编辑，review 只读。编译前必须就位——acc 不负责造它，那是调用方（用户或舰队编排层）的事；不存在时抛错（`NoInputError` 的新叶子）。

合同只有一句：**`src/` 是这个项目的一棵可编辑的 working tree**。怎么造出来的是调用方的机制选择，布局不约定，常见的几种都满足合同：

| 机制 | 说明 |
|---|---|
| `git clone` | 独立一份,workspace 完全自包含 |
| `git worktree add` | 舰队里多 workspace 共享一份主 clone,省磁盘。`.git` 是指向主 clone 的文件,在其中跑 git 命令与 clone 无异;代价是 workspace 搬走或删除后主 clone 需要 `git worktree prune` |
| 纯拷贝 | 连 git 都没有。只要步骤实现不依赖 git,合同同样成立 |

目录因此不叫 `repo/` 也不叫 `worktree/`——那是两个机制的名字，按机制命名等于替调用方做了选择。`src` 按内容命名，且正是「容器目录 + 检出」这个形状的既有惯例：Chromium 的 `fetch` 在容器目录下生成 `.gclient` 与 `src/`，GOPATH workspace 是 `src/` + `bin/` + `pkg/`。名字取被编译项目自身的视角——agent 在里面看到的就是这个项目的源码树；acc 隐喻里的「源码」（plan）自有 `plan/` 一席，两者不争。

### `tmp/` —— 草稿

给 agent 跑测试、放中间产物的地方，约定给出它就不必用系统 `/tmp`（agent 的测试残骸留在 workspace 内，可审计、可整体删除）。内容不构成状态：重入的 acc 不读它，任何时刻清空都不影响编译。acc 在编译开始时创建（不存在则建）。
