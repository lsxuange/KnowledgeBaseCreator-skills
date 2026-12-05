# 3 分钟上手

装两个 Skill，建一个知识库，写第一篇。每步只做一件事；完整说明见 [README.md](README.md)。

## 先看效果（30 秒）

不想先配置？打开 [examples/sample-kb/START-HERE.md](examples/sample-kb/START-HERE.md)，再看一篇 [认知失调](examples/sample-kb/notes/认知失调.md)。那是建库并写完几篇之后的成品快照，可以整个复制成自己的知识库。

## 1. 安装

1. 获取仓库：`git clone https://github.com/lsxuange/KnowledgeBaseCreator_skills.git`，或下载 ZIP 解压。
2. 把 `skills/` 下的两个目录复制到运行时的 skills 目录。以 Claude Code 为例：

```text
~/.claude/skills/knowledgebase-setup/
~/.claude/skills/knowledgebase-creator/
```

也可以放在项目内：

```text
项目/.claude/skills/knowledgebase-setup/
项目/.claude/skills/knowledgebase-creator/
```

目录名必须与各自 `SKILL.md` 里的 `name` 一致；这是安装失败最常见的原因。

- 预期结果：Agent 能发现 `knowledgebase-setup` 与 `knowledgebase-creator`。
- 出问题 → [README 的安装细节](README.md#安装细节)。

## 2. 建库

在一个空目录或已有笔记目录中打开 Agent，说：

```text
用 knowledgebase-setup 帮我建一个生活知识库，主要记录做饭、家庭健康、旅行和日常理财。
使用中文和 Obsidian。先给我目录方案和配置，不要直接写文件。
```

Agent 会先探测、提问，给出目录树与配置，再逐项确认。

- 预期结果：确认后出现 `START-HERE.md`、`kb-profile.yaml` 与笔记目录；没有确认就不写文件。
- 出问题 → [Profile 解析与目录路由](README.md#profile-解析与目录路由)。

### 不想被问太多：最小可用配置

`kb-profile.yaml` 只有 6 个字段必填。把下面这段放到知识库根目录即可：

```yaml
schema_version: 1
kb:
  name: "我的知识库"
  language: zh-CN
format:
  platform: plain
  link_style: markdown
structure:
  preset: standard
```

其余字段删除后使用默认值。用 Obsidian 时把 `platform` 改为 `obsidian`，链接可保持 `markdown`，也可以改成 `wikilink`。

## 3. 写第一篇

建库完成后，对 Agent 说：

```text
用 knowledgebase-creator 帮我写一篇“家庭常备药如何分类存放”。
先说明需要哪些资料；不要编造来源，不确定的地方要标注。
```

- 预期结果：`notes/` 下新增一篇 `.md`，含参考资料；不确定的地方有标注。
- 出问题 → [常见问题](README.md#常见问题)。

## 然后呢

- 临时想法先放进收件箱，再定期整理成独立笔记。
- 需要补充时，让 Creator 读取原笔记并生成新文档，保留原笔记不动。
- 需要检查时，让 Creator 做结构、证据和链接检查。
- 想了解全部规则，回到 [README](README.md)；想复制成品库，看 [示例说明](examples/README.md)。

## 卡住了

- **Agent 找不到 Skill**：确认复制的是整个 `knowledgebase-setup/`、`knowledgebase-creator/` 目录，而不是其中的文件；确认目录名与 `SKILL.md` 的 `name` 一致。
- **不知道选 Obsidian 还是普通 Markdown**：先用 `platform: plain`；以后要双链再改。
- **不想让 Agent 直接写文件**：在请求里加“先给我方案，不要直接写文件”。
