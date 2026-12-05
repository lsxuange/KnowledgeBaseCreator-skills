# 示例知识库

这里有一个可以直接打开的成品知识库：`sample-kb/`。它是“建库并写完几篇”之后的快照，用来先看效果，不是模板，也不随 Skill 安装。

## 30 秒看什么

1. `sample-kb/START-HERE.md`：建库时复制到知识库根目录的起始页。
2. `sample-kb/notes/`：三篇独立知识文档，末尾互相链接。
3. `sample-kb/kb-profile.yaml`：机器读取的配置，只有 6 个字段是必填。

## 复制成自己的知识库

在仓库根目录运行：

```bash
cp -r examples/sample-kb ~/我的知识库
```

Windows 下直接复制 `examples/sample-kb` 文件夹到目标位置即可。

然后修改 `kb-profile.yaml` 里的 `kb.name`，把示例内容替换成自己的笔记。

## 可选的示例用法

- `notes/冰箱为什么能保鲜.md` 嵌入了 `attachments/冰箱温区示意.svg`，演示附件引用。
- `notes/冰箱为什么能保鲜.md` 与 `notes/番茄工作法.md` 末尾有“证据记录（可选）”，演示如何保留主张、来源和支持程度；普通文档不要求这一节。
- 三篇笔记末尾的“相关笔记”只是导航示例，不表示主题之间存在强关联。
- `inbox/冷冻肉能放多久.md` 是收件箱里的原始记录，演示“先记录、后整理”。

## 自检

在仓库根目录运行：

```bash
python skills/knowledgebase-creator/scripts/validate_markdown.py examples/sample-kb --strict
python skills/knowledgebase-creator/scripts/check_internal_links.py examples/sample-kb --strict
```

两个命令都应以退出码 0 结束。示例库也会在仓库测试中自动检查。
