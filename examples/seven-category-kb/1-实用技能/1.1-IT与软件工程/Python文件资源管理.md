---
title: Python文件资源管理
---

# Python文件资源管理

## 用户请求

“用 Python 读取 UTF-8 文本，异常后也关闭文件，整理为教程；只在临时目录验证，不改我的数据。”本例成品归入本文件，场景编号 S01。

## 可获得输入

Python 3.14 官方教程 §7.2（2026-12-07 实际访问）明确建议 `with`，说明代码块退出时即使有异常也关闭文件；`w` 会覆盖已有同名文件。来源：[Reading and Writing Files](https://docs.python.org/3.14/tutorial/inputoutput.html#reading-and-writing-files)。此处只需标准库。教学输入文字设为“知识库”，不是用户文件。案例类型：假设示例（非真实事件）；临时文件情境为教学构造，下面片段的实际测试不代表运行过真实业务任务。

## 成品：把文件生命周期限制在代码块内

文件对象占用外部资源，读取结束后应释放。把 `open` 放进 `with`，退出代码块时由上下文管理协议关闭文件，比依赖对象何时被回收更明确。这里讨论普通文件对象，不把行为推广到所有第三方上下文管理器。

下面是完整验证片段，适用 Python 3.14；创建和删除的范围均是 `TemporaryDirectory` 返回的临时目录。代码使用 `x` 独占新建，存在即失败，不覆盖。异常发生在打开成功之后；若打开本身失败，根本不会取得文件对象。

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "input.txt"
    with open(path, "x", encoding="utf-8") as output:
        output.write("知识库")
    with open(path, encoding="utf-8") as stream:
        assert stream.read() == "知识库"
    assert stream.closed

    try:
        with open(path, encoding="utf-8") as stream:
            raise RuntimeError("教学异常")
    except RuntimeError:
        pass
    assert stream.closed
print("normal and exceptional close: OK")
```

## 结果验证与失败处理

预期打印 `normal and exceptional close: OK`，两次 `stream.closed` 都为真。此完整片段已由仓库单元测试在 Python 3.14.3、Windows 临时目录实际执行；验证范围仅为文字读写和异常退出关闭，不是性能、断电持久性或任意文件系统测试。

真实文件不存在、权限不足或编码不匹配时，应分别处理 `FileNotFoundError`、`PermissionError`、`UnicodeDecodeError`，先确认路径和实际编码；本例不自动重试、不猜编码、不删原文件。`with` 保证退出时关闭，不保证每次读写成功，也不等于数据已安全持久化到物理介质。

## 归档理由与三维选择

主要目标是编程任务，归 `1-实用技能/1.1-IT与软件工程`；专业核验为 Python 文件接口与资源生命周期；组织使用方法实践型，不因是原理也改放科学目录。

## 处理重点与局限

把 `with` 的关闭保证、文件覆盖风险、验证状态分开核对。未检查 Python 其他版本或网络文件系统，不宣称所有环境已测试。用户只说“Python 文件”而未说明版本时，先补环境信息，不编造特定版本行为。资料整理流程的结果核对也可参考 [Excel月报合并核对](../1.3-办公工具/Excel月报合并核对.md)，两者共享“输出要验证”的原则，但不是同一工具实现。
