# 错误处理

acc 的输出同时被人和脚本读:人看 stderr 上的那一行消息,脚本看退出码。这份文档规定 acc 如何区分「编译的结论」「acc 干不下去」「acc 有 bug」「用户中断」,每一种对外说什么、退什么码。**单一事实来源是代码**——`acc/errors.py`、`acc/agent/errors.py`、`acc/pipeline/errors.py`、`acc/main.py`;本文引用的片段都取自这些文件,两者不一致时以代码为准,并修正本文。

## 四类情况

判据只有一句:**这一层能不能继续做下去。**

- **结果**:编译跑完了,结论是通过或没通过。没通过不是异常,是汇报给用户的输出——gcc 不会为「你的代码有语法错误」抛异常,它打印诊断并退 `1`。`pipeline.main` 返回结论,`main` 译成 `EXIT_SUCCESS` 或 `EXIT_FAILURE`。
- **失败**:acc 没法继续——claude 没装、plan 文件不在、目录写不进去。这是异常,抛 `AccError` 的某个子类,退出码在类上。
- **bug**:acc 的代码写错了——某个「必然成立」没成立。**不捕获,不包装**,由进程级钩子打印 traceback 后退 `70`。
- **信号**:Ctrl-C 不翻译成退出码。恢复默认处置后把 SIGINT 重新发给自己,进程真的死于信号,shell 看到 `130`。

两条硬规则:

1. **可恢复的东西不往上抛**。能就地重试、能换个做法继续的,在原地解决,外面看不见;agent 一轮没干成,调用方看 `run_prompt` 返回的 `AgentResult` 自行决定。**向上抛的异常按定义就是这一层解决不了的**,所以没有 `RecoverableError` 这种类型。
2. **结果不是异常**。「编译没通过」走返回值,不走 `raise`。

## 退出码

`0` 与 `1` 取自 C 的 `stdlib.h`,64–78 取自 BSD 的 `sysexits.h`(clang 借的同一套)。`sysexits.h` 之内不用的码(65 以外的保留位如 67、68、69、75、76)不声明。

| 码 | 名 | 含义 | 对应 |
|---|---|---|---|
| 0 | `EXIT_SUCCESS` | 编译通过 | 常量,`acc/errors.py` |
| 1 | `EXIT_FAILURE` | 编译跑完,没通过 | 常量,`acc/errors.py` |
| 64 | `EX_USAGE` | 命令行没法理解 | `UsageError` |
| 65 | `EX_DATAERR` | 输入在,但读不懂 | `DataError` |
| 66 | `EX_NOINPUT` | 要读的文件不在 | `NoInputError` |
| 70 | `EX_SOFTWARE` | **acc 的 bug** | `EXIT_INTERNAL_ERROR` 常量,无错误类 |
| 71 | `EX_OSERR` | 系统不肯干活(如 spawn 失败) | `SystemFailureError` |
| 72 | `EX_OSFILE` | acc 运行所需的东西没装 | `OSFileError` |
| 73 | `EX_CANTCREAT` | 输出建不出来 | `CantCreateError` |
| 74 | `EX_IOERR` | 读写中途失败 | `IOFailureError` |
| 77 | `EX_NOPERM` | 权限被拒 | `NoPermError` |
| 78 | `EX_CONFIG` | 配置没法执行 | `ConfigError` |

命名跟随 `sysexits.h` 宏名;71 与 74 因 `SystemError`、`IOError` 是 Python 内置异常而偏离。`70` 没有错误类——bug 不构造错误对象。`EXIT_FAILURE` 比 C 里的含义窄,只表示「编译未通过」:

```python
EXIT_FAILURE = 1
"""The compilation ran and did not pass.

Named as C's stdlib.h names it, but narrower: here it means only that the
compilation did not pass. When acc itself cannot go on, it answers with one of
the specific codes, 64 through 78.

C leaves the value of EXIT_FAILURE to the implementation; 1 is written here
because gcc, clang, ruff and pytest all answer failed work with 1.
"""
```

## 抛什么错误

层次共三层,全部在前述四个文件里:

```
AccError                        exit_code: ClassVar[int],建类时强制
├── UsageError (64) … ConfigError (78)     中间层:一码一类,acc/errors.py
│   ├── AgentNotInstalledError (72)        叶子:acc/agent/errors.py
│   ├── AgentSpawnError (71)               叶子:acc/agent/errors.py
│   ├── SpecificationMissingError (66)     叶子:acc/pipeline/errors.py
│   ├── ReportNotWritableError (73)        叶子:acc/pipeline/errors.py
│   └── UnknownAgentError (78)             叶子:acc/pipeline/errors.py
```

**码由类的层次决定,不在外部表里**——这是 LLVM `ErrorInfo<T>` 靠 `classID` 分派的对应物。基类在建类时强制每个子类声明码,漏声明在 import 时就炸,而不是等那条失败路径第一次被走到:

```python
class AccError(Exception):
    """A failure acc anticipated: this layer cannot go on.

    Subclasses render their message from structured arguments in `__init__`;
    a raise site hands over data, never prose. The message reads as clang's
    diagnostics do — what happened, a semicolon, what to do about it.
    """

    exit_code: ClassVar[int]

    def __init_subclass__(cls, **kwargs: object) -> None:
        ...
        if not hasattr(cls, "exit_code"):
            raise TypeError(f"{cls.__name__} declares no exit_code")
```

我该抛哪个:

| 遇到的事 | 抛 |
|---|---|
| 按名字找不到 agent 的二进制 / 给的路径不是可执行文件 | `AgentNotInstalledError` |
| 二进制在,`create_subprocess_exec` 抛了 `OSError` | `AgentSpawnError` |
| plan 文件不在 | `SpecificationMissingError` |
| 报告目录建不出来 | `ReportNotWritableError` |
| 配置点名了没注册的 agent | `UnknownAgentError` |
| 命令行参数没法理解 | `UsageError`(或其新叶子) |
| 文件在但内容解析不了 | `DataError`(或其新叶子) |
| agent 跑了但没干成 | **不抛**——那是结果,看 `AgentResult.succeeded` |
| 「必然成立」的事没成立 | **不抛**——`assert`,让它炸 |

## 写一个新错误

以 `AgentNotInstalledError` 为样板,四步:

1. **选中间类**:按退出码语义挑 `acc/errors.py` 里的一个中间类继承。都不合适再谈新码,新码必须出自 `sysexits.h` 的既有值。
2. **叶子类放在抛它的那一层**:agent 层的进 `acc/agent/errors.py`,pipeline 层的进 `acc/pipeline/errors.py`。**在产生处转换**:外来异常(`OSError` 等)在发生的那一层就地包成叶子类,别让它裸奔到上层。
3. **构造参数是结构化数据,消息在类里渲染**;字段留在实例上,日志和报告直接取,不解析字符串。
4. **补救办法由知道答案的那一层提供**。「怎么装 Claude Code」只有适配器知道,所以它是构造参数,来自适配器的类属性:

```python
class AgentNotInstalledError(OSFileError):
    """No executable binary was found for an agent."""

    def __init__(self, executable: str, remedy: str) -> None:
        """Renders what is missing together with what to do about it.

        Args:
            executable: The name that was looked for.
            remedy: How to obtain this particular agent, supplied by the
                adapter, which is the only layer that knows.
        """
        super().__init__(f"no executable {executable!r} on PATH; {remedy}")
        self.executable = executable
```

```python
class ClaudeCode(BaseAgent):
    DEFAULT_EXECUTABLE: ClassVar[str] = "claude"

    INSTALL_REMEDY: ClassVar[str] = (
        "install it with 'npm i -g @anthropic-ai/claude-code', "
        "or pass its path as executable="
    )
```

`BaseAgent` 声明这两个 `ClassVar` 并在 `__init_subclass__` 里强制,新适配器漏写任何一个都在 import 时报 `TypeError`。

## 消息怎么写

照 clang 的诊断:**「出了什么事」+ 分号 + 「怎么办」,一行说完**。`DiagnosticDriverKinds.td` 的原文:

```
no such file or directory: '%0'; did you mean '%1'?
provide its path via '--cuda-path', or pass '-nocudainc' to build without CUDA
use '-stdlib=libc++' on the command line to use the libc++ standard library instead
```

acc 的实际输出:

```
acc: error: no executable 'claude' on PATH; install it with 'npm i -g @anthropic-ai/claude-code', or pass its path as executable=
acc: error: unknown agent 'codex'; known agents are claude-code
```

三条规矩:

- **抛出点不拼消息**。抛出点只给结构化数据,措辞归错误类——LLVM 里错误自己 `log()`,同理。否则同一种失败在三处抛出会有三种随手写法。
- **建议必须引用具体值**(`npm i -g …`,不是「安装缺失的程序」),所以它在渲染时拼,不做成类属性或单独字段。
- **没有建议就不写**。凑不出真正的下一步动作时只说发生了什么;「请检查你的配置」是噪音。

输出只有一行,没有第二行类别说明、没有退出码回显——LLVM 的 `logAllUnhandledErrors` 就是 banner + `log()` + 换行,该说的话全在那一句里;码给脚本,`echo $?` 一直都在。

## 谁捕获,谁不捕获

| 层 | 捕获 | 禁止 |
|---|---|---|
| agent 适配器 | spawn 处精确的 `except OSError`,当场转 `AgentSpawnError` | 兜底任何东西 |
| pipeline | 无——失败靠先检查避免,agent 的失败是返回值 | `except AccError`、`except Exception` |
| `main` | `AccError`、`KeyboardInterrupt` | 其余一律不接 |
| `_report_bug` 钩子 | 不捕获,只报告 | —— |

写法上的四条姿势:

1. **能先验的先验**。读之前查存在,写之前查可建;查不过抛类型化错误,不包 `try` 等它炸。
2. **`try` 只用于真正的竞态**(TOCTOU):构造时验过的二进制到 spawn 时可能已不在,所以 `create_subprocess_exec` 那一处 `except OSError` 是正当的——它是转换,不是兜底。
3. **「必然成立」优先用类型正确的 API 表达,其次才是 `assert`**。例:读子进程退出码用 `await process.wait()`(返回 `int`),而不是读 `returncode` 属性(`int | None`)再断言非空——API 自己保证的事,不需要向检查器保证一遍。只有没有这种 API 可用时才写 `assert`。
4. **不存在 `except Exception`**。捕获一切等于宣布「我不知道这里会出什么事」,那正是需要先查清楚的信号。

入口(`acc/main.py`)把结果和失败译成码,它不分类、不措辞:

```python
def main() -> int:
    sys.excepthook = _report_bug
    try:
        passed = asyncio.run(pipeline.main())
    except AccError as error:
        print(f"acc: error: {error}", file=sys.stderr)
        return error.exit_code
    except KeyboardInterrupt:
        # As LLVM's SignalHandler does: restore the default disposition and
        # send the signal again, so the process really dies of SIGINT. A
        # returned code would tell the shell something else happened.
        signal.signal(signal.SIGINT, signal.SIG_DFL)
        signal.raise_signal(signal.SIGINT)
        raise  # Unreachable; the line above does not return.
    return EXIT_SUCCESS if passed else EXIT_FAILURE
```

bug 由 `sys.excepthook` 报告,对应 LLVM 的 `install_fatal_error_handler`。**钩子里的 `sys.exit(EXIT_INTERNAL_ERROR)` 是承重的**:解释器对未捕获异常一律退 `1`,和「编译未通过」撞车,bug 必须退 `70`;`sys.exit` 让 traceback 照常输出、解释器正常关闭,而 `os._exit` 会跳过 flush 与 `atexit`:

```python
def _report_bug(
    exception_type: type[BaseException],
    exception: BaseException,
    traceback_object: types.TracebackType | None,
) -> None:
    ...
    traceback.print_exception(exception_type, exception, traceback_object)
    print(
        "acc: error: this is a bug in acc, please report it", file=sys.stderr
    )
    sys.exit(EXIT_INTERNAL_ERROR)
```

一处已知的依赖方向妥协:`UnknownAgentError` 住在 `acc/pipeline/errors.py`,而抛它的 `Agent()` 工厂在 `acc/agent/__init__.py`;pipeline 包顶部又 import agent 包,顶部互引会成环。因此工厂在**函数体内** import 这个错误类——调用时两个包都已初始化完毕,环不成立。

## 出处

- LLVM `llvm/lib/Support/Error.cpp` — `logAllUnhandledErrors`:banner + `log()` + 换行
- LLVM `llvm/include/llvm/Support/Error.h` — `ErrorInfo<T>`、`ExitOnError`
- LLVM `llvm/lib/Support/Unix/Signals.inc` — 恢复默认处置后重发信号
- clang `clang/tools/driver/cc1_main.cpp` — `Process::Exit(GenCrashDiag ? 70 : 1)`
- clang `clang/tools/driver/driver.cpp` — `IsCrash = CommandRes < 0 || CommandRes == 70`
- clang `clang/include/clang/Basic/DiagnosticDriverKinds.td` — 消息内嵌建议的诊断格式
- BSD `sysexits.h`(本机 `/usr/include/sysexits.h`)— 64–78 的取值与含义
- C `stdlib.h` — `EXIT_SUCCESS` / `EXIT_FAILURE`
