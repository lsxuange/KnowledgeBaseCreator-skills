---
title: Python 上下文管理器与 with 语句
aliases:
  - Python with 语句
  - Python 上下文管理器
  - context manager
tags:
  - python
  - language
  - mechanism
---

# Python 上下文管理器与 with 语句

> 本文件是写作示例，用于展示技术主题的版本、来源、案例类型与代码验证状态，不是规范来源。示例中的 Wikilink 目标使用示例文件名（如 `mechanism-example`），复制到真实知识库时，请改为目标笔记的实际标题或文件名。

## 1. 问题背景

程序在使用文件、锁、数据库连接、临时目录等资源时，通常需要成对执行“获取”和“释放”。如果释放逻辑只写在正常路径上，一旦中途抛出异常或提前返回，资源就可能泄漏；如果每个调用点都手写 `try/finally`，重复代码又会掩盖真正要表达的业务步骤。

Python 的 `with` 语句把“进入时获取、退出时释放”抽成一个统一的语法结构，释放动作由对象的上下文管理协议负责。它解决的是资源清理的配对问题，不自动提供事务、线程安全或错误恢复。

## 2. 版本与环境

下表列出本文涉及的关键版本行为。Python 2.x 已停止维护，列出 2.5 仅用于说明语法引入时间。

| 特性 | 首次可用版本 | 依据 |
| --- | --- | --- |
| `with` 语句 | Python 2.5；2.5 中需 `from __future__ import with_statement`，2.6 起默认启用 | PEP 343；Language Reference §8.5 |
| `contextlib.contextmanager` 装饰器 | Python 2.5 | PEP 343；What's New in Python 2.5 |
| 单条 `with` 使用多个上下文表达式 | Python 3.1 | What's New in Python 3.1 |
| `async with` 语句 | Python 3.5 | PEP 492 |
| `contextlib.asynccontextmanager` | Python 3.7 | `contextlib` 文档 |
| 带括号的多行上下文管理器 | Python 3.10 起正式支持 | What's New in Python 3.10 |

本文代码示例的运行环境：

- **Python 版本：** 3.14.3。
- **操作系统：** Windows x64。
- **依赖：** 仅使用标准库 `contextlib`、`tempfile`、`time`、`pathlib`，无第三方依赖。
- **配置前提：** 无额外配置；示例在一个临时目录中读写文件。
- **验证范围：** 示例已在上述环境实际运行；未在 Python 3.10 以下版本验证。更早版本不保证支持带括号的多行写法，不能按 3.10 的行为推断。

## 3. 关键概念

| 概念 | 含义 | 在机制中的角色 |
| --- | --- | --- |
| 上下文管理器（context manager） | 定义了进入和退出行为的对象 | 由 `with` 语句驱动的被调用方 |
| 上下文管理协议 | `__enter__()` 与 `__exit__()` 两个特殊方法 | 规定进入、退出和异常处理的接口 |
| 上下文表达式 | `with` 后、`as` 前的表达式 | 求值后得到上下文管理器 |
| `as` 目标 | 接收 `__enter__()` 返回值的变量 | 让块内代码使用已获取的资源 |
| 生成器式上下文管理器 | 用 `@contextmanager` 包装一个只 `yield` 一次的生成器 | 省去手写类的替代实现 |
| 异步上下文管理器 | 定义 `__aenter__()` 与 `__aexit__()` 的对象 | 配合 `async with` 在协程中异步获取和释放 |

`with` 语句本身不判断资源类型，只依赖这些方法是否存在。一个对象是否是上下文管理器，取决于它的类型是否提供所需协议，而不是取决于它有没有 `close()` 方法。

## 4. 整体结构

最简形式是：

```text
with EXPR as VAR:
    BODY
```

执行时的结构可以概括为：

```text
求值 EXPR
   │
   ├─ 得到上下文管理器 manager
   ├─ 调用 manager 类型的 __enter__()
   │      └─ 返回值绑定到 VAR（有 as 时）
   ├─ 执行 BODY
   └─ 调用 manager 类型的 __exit__(...)
          ├─ BODY 正常结束：参数为 (None, None, None)
          └─ BODY 抛出异常：参数为 (异常类型, 异常值, traceback)
```

多个上下文表达式写在同一 `with` 中时，语义等价于嵌套的 `with`：按从左到右的顺序进入，按从右到左的顺序退出。

## 5. 运行过程

1. 求值上下文表达式，得到上下文管理器对象。
2. 在管理器对象的**类型**上查找 `__enter__` 和 `__exit__`，而不是在实例字典中查找；这是 Python 特殊方法的通用查找规则。
3. 调用 `__enter__()`。它的返回值就是 `as` 目标绑定的值；没有 `as` 时返回值被丢弃。
4. 执行 `with` 块内的语句。
5. 如果块正常结束，调用 `__exit__(None, None, None)`。
6. 如果块抛出异常，调用 `__exit__(异常类型, 异常值, traceback)`。若返回值为真，异常被抑制，程序继续执行 `with` 之后的语句；否则异常继续传播。
7. 如果 `__enter__()` 本身抛出异常，`__exit__()` 不会被调用。
8. 如果 `__exit__()` 抛出异常，这个新异常会取代正在传播的异常。

`@contextmanager` 把上述过程映射到生成器：进入时执行到 `yield`，`yield` 的值作为 `__enter__()` 的返回值；退出时从 `yield` 处继续执行 `finally` 等清理代码。生成器必须恰好 `yield` 一次。

## 6. 示例与代码

下面是一个完整可运行示例，包含类实现的上下文管理器和生成器实现的上下文管理器。它标注了语言、环境、依赖与验证状态。

- **语言：** Python。
- **环境：** Python 3.14.3，Windows x64。
- **依赖：** 仅标准库。
- **形式：** 完整示例，不是片段。

```python
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def timer(label):
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed = time.perf_counter() - start
        print(f"[timer] {label}: {elapsed:.6f} 秒")


class FileGuard:
    """类实现的上下文管理器：进入时打开文件，退出时确保关闭。"""

    def __init__(self, path, mode):
        self.path = path
        self.mode = mode
        self.file = None

    def __enter__(self):
        self.file = open(self.path, self.mode, encoding="utf-8")
        return self.file

    def __exit__(self, exc_type, exc_value, traceback):
        self.file.close()
        return False


with timer("平方和"):
    total = sum(i * i for i in range(1_000_000))
    print("total =", total)

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "demo.txt"
    with FileGuard(path, "w") as f:
        f.write("with 语句会在退出时关闭文件\n")
    print("content =", path.read_text(encoding="utf-8").strip())
```

代码说明：

- `timer` 用 `@contextmanager` 实现。`yield` 前记录开始时间，`finally` 中的代码在退出时执行，因此即使块内抛出异常也会打印耗时。
- `FileGuard` 用类实现协议。`__enter__()` 打开文件并返回文件对象，供 `as f` 使用；`__exit__()` 关闭文件并返回 `False`，表示不抑制异常。
- `tempfile.TemporaryDirectory()` 本身也是上下文管理器，示例因此形成嵌套：内层 `FileGuard` 先退出，外层临时目录后清理。

**代码验证状态：已在 Python 3.14.3（Windows x64）实际运行，输出如下；未在 3.10 以下版本验证。**

```text
total = 333332833333500000
[timer] 平方和: 0.049655 秒
content = with 语句会在退出时关闭文件
```

`total` 和 `content` 每次运行相同；计时值随机器、负载和 Python 版本变化，不能把这一次的耗时当作普遍性能结论。

> 案例类型：假设示例（非真实事件）
>
> 假设一个每日批处理脚本需要把中间结果写入临时文件，并在处理失败时删除它。脚本可以把“创建临时文件—写入—清理”放进一个上下文管理器：无论处理函数正常返回还是抛出异常，退出 `with` 时都会执行清理。这个情境用来说明 `__exit__` 在异常路径上仍会被调用，不表示某个真实系统采用了该实现。
>
> 对应知识点：§5 第 6 步的异常路径，以及 §8 的状态变化。
>
> 失效边界：进程被强制终止、机器断电或调用 `os._exit()` 时，Python 不会执行 `__exit__`，清理逻辑不会运行；该机制不能替代持久化事务或操作系统级的资源回收。

## 7. 为什么这样设计

PEP 343 的摘要把 `with` 的目标表述为把 `try/finally` 的常见用法抽出来（factor out standard uses of `try/finally` statements）。这是设计者给出的动机：让释放逻辑与获取逻辑绑定，避免每个调用点重复书写清理代码。

从协议行为可以归纳出三点设计取舍，这些是本文的归纳，不是 PEP 原文：

- **把释放放在协议而不是语法关键字里。** 文件、锁、连接等对象可以各自实现 `__exit__()`，`with` 不需要知道资源的具体类型。
- **异常路径和正常路径走同一个出口。** 无论块如何结束，`__exit__()` 都会被调用；是否抑制异常由返回值显式决定，而不是靠约定。
- **提供生成器写法。** `@contextmanager` 让简单的“进入—退出”逻辑不必定义完整类，降低了编写成本，但生成器对象只能使用一次。

## 8. 状态或数据变化

| 阶段 | 调用的方法 | 参数或返回值 | 状态或数据变化 |
| --- | --- | --- | --- |
| 进入 | `__enter__()` | 返回资源对象或 `None` | 资源被获取；有 `as` 时绑定到变量 |
| 正常退出 | `__exit__(None, None, None)` | 返回值被忽略 | 资源被释放；执行继续 |
| 异常退出 | `__exit__(exc_type, exc_value, traceback)` | 返回假值：异常传播；返回真值：异常被抑制 | 资源先被释放，再决定异常是否继续传播 |
| 进入失败 | `__enter__()` 抛出异常 | 无 `__exit__()` 调用 | 已获取的部分资源需由 `__enter__()` 自己处理 |

## 9. 常见误区

- **`with` 会自动捕获异常。** 不会。默认行为是异常继续传播；只有 `__exit__()` 明确返回真值时才抑制。
- **只要对象有 `close()` 就能用于 `with`。** 不一定。需要类型提供 `__enter__` 和 `__exit__`；有些对象同时提供 `close()` 和上下文协议，但两者不是同一件事。
- **`__exit__` 返回 `None` 也算抑制异常。** `None` 是假值，异常仍会传播；只有真值才抑制。
- **同一个生成器式上下文管理器可以重复使用。** `@contextmanager` 返回的生成器对象只能进入一次；重复进入通常会报错，需要每次调用工厂函数获得新对象。
- **在实例上临时赋值 `__enter__` 就能改变行为。** 特殊方法在类型上查找，实例属性不参与 `with` 的协议调用。
- **带括号的多行写法在所有 Python 3 版本都可用。** 它从 Python 3.10 起才正式支持；更早版本不能按同样语法推断。
- **`with` 让代码自动变成线程安全或事务性的。** 它只保证按协议调用进入和退出；锁的粒度、事务的提交与回滚仍由实现决定。

## 10. 局限与适用条件

- **清理只在 Python 控制流退出块时发生。** `os._exit()`、进程被强制终止、机器断电等情况不会执行 `__exit__()`。
- **`__enter__()` 失败时没有对应的 `__exit__()`。** 如果 `__enter__()` 已经获取了部分资源后抛出异常，需要在该方法内部处理，不能依赖 `__exit__()` 兜底。
- **生成器式实现是一次性的。** 每次使用都应重新调用被装饰的函数；不要把同一个生成器对象保存下来反复进入。
- **`async with` 需要异步协议。** 普通上下文管理器不能直接用于 `async with`；异步场景需要 `__aenter__()` 和 `__aexit__()`，或 `@asynccontextmanager`。
- **版本差异会影响语法。** 单条 `with` 的多个上下文表达式从 3.1 起支持，带括号的多行写法从 3.10 起正式支持；维护旧版本代码时应以目标版本为准。
- **计时示例不是性能基准。** 一次运行的耗时受解释器、硬件和负载影响，不能据此得出普遍的性能结论。

## 11. 相关知识

以下链接仅用于示例导航，不代表这些主题之间存在实质知识关联。

- [[concept-example|认知失调]]
- [[tutorial-example|租房押金退还的证据准备]]
- [[comparison-example|科举制与九品中正制]]
- [[mechanism-example|冰箱为什么能保鲜]]

## 参考资料

- Python Software Foundation. “The with statement.” *The Python Language Reference*, §8.5. https://docs.python.org/3/reference/compound_stmts.html#the-with-statement（访问日期：2026-12-05）
- Python Software Foundation. “Context Managers.” *The Python Data Model*. https://docs.python.org/3/reference/datamodel.html#context-managers（访问日期：2026-12-05）
- Python Software Foundation. “contextlib — Utilities for with-statement contexts.” https://docs.python.org/3/library/contextlib.html（访问日期：2026-12-05）
- PEP 343. “The ‘with’ Statement.” https://peps.python.org/pep-0343/
- PEP 492. “Coroutines with async and await syntax.” https://peps.python.org/pep-0492/
- Python Software Foundation. “What’s New In Python 3.1.” https://docs.python.org/3/whatsnew/3.1.html（访问日期：2026-12-05）
- Python Software Foundation. “What’s New In Python 3.10.” https://docs.python.org/3/whatsnew/3.10.html（访问日期：2026-12-05）
