# 3 分钟上手

装两个 Skill，建一个知识库，写第一篇。每步只做一件事；完整说明见 [README.md](README.md)。

## 先看效果（30 秒）

不想先配置？打开 [七大类示例库](examples/seven-category-kb/START-HERE.md)，查看12个场景、合成输入和六个边界案例。旧 [sample-kb](examples/sample-kb/START-HERE.md) 保留 `notes/` 布局，验证兼容而不迁移。教学型号、日志和电影稿均有明确假设标识，不能当真实操作或效果证据。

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

Agent 会先探测、提问，首次完整展示根目录七大类及实用技能五子类，再逐项确认分类与辅助项。你可以修改、精简或换方案，也可同次确认已逐项展示的全清单；确认前零写入。旧库沿用原状，不补分类、不迁移。

七类依次为实用技能、制度与规则、科学与自然、历史与社会、价值与思辨、日常经验、审美与表达；完整编号与边界见 [默认结构](skills/knowledgebase-setup/references/structure-presets.md)。归档用途、具体论述的专业核验、文章组织分别判断；其他职业不是杂项。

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

其余字段删除后使用默认值。这个六字段示例特意保留传统 `standard/notes`，不是新根目录方案；新默认用 `domain`，并须另加显式 `notes_dir: .`（缺失仍默认 `notes`）。见 [新库配置](examples/seven-category-kb/kb-profile.yaml)。用 Obsidian 时把 `platform` 改为 `obsidian`，链接可保持 `markdown`，也可以改成 `wikilink`。

## 3. 写第一篇

建库完成后，对 Agent 说：

```text
用 knowledgebase-creator 帮我写一篇“家庭常备药如何分类存放”。
先说明需要哪些资料；不要编造来源，不确定的地方要标注。
```

- 预期结果：已确认的分类下新增一篇 `.md`，含参考资料与限制；仅给主题时，根目录方案先确认拟写完整路径。本次已明确完整路径则不重复问；已有库继续使用其实际目录。
- 出问题 → [常见问题](README.md#常见问题)。

## 然后呢

- 临时想法先放进收件箱，再定期整理成独立笔记。
- 需要补充时，让 Creator 读取原笔记并生成新文档，保留原笔记不动。
- 需要检查时，让 Creator 做结构、证据和链接检查。
- 可整理经验复盘、作品赏析和有限表达对照；纯日记和纯原创诗歌故事保持职责边界。个人经验不自动降级，美丑与价值立场不由证据等级打分。
- 想了解全部规则，回到 [README](README.md)；想复制成品库，看 [示例说明](examples/README.md)。

## 卡住了

- **Agent 找不到 Skill**：确认复制的是整个 `knowledgebase-setup/`、`knowledgebase-creator/` 目录，而不是其中的文件；确认目录名与 `SKILL.md` 的 `name` 一致。
- **不知道选 Obsidian 还是普通 Markdown**：先用 `platform: plain`；以后要双链再改。
- **不想让 Agent 直接写文件**：在请求里加“先给我方案，不要直接写文件”。
