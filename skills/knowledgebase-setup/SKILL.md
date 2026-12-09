---
name: knowledgebase-setup
description: 在用户指定目录中创建或接管一个 Markdown 知识库：澄清用途、领域、语言与格式，探测已有目录、链接与元数据约定，提出结构方案，并在用户逐项确认后创建目录骨架与可选的 kb-profile.yaml。适用于首次建库、整理已有笔记、为 KnowledgeBaseCreator 准备配置；不负责研究、写作、质量审查或内容维护。
---

# KnowledgeBaseSetup

## 1. 用途

本 Skill 面向第一次使用 Agent 建库的人，也面向已有 Markdown 笔记、希望补充约定的人。

它把一个空目录或已有笔记目录，变成一个**领域中立、约定明确、可被长期维护**的知识库。它只负责建库与配置，不生产知识内容。

建库完成后，写知识文档、丰富内容和质量审查由 `knowledgebase-creator` 负责。两个 Skill 可以独立安装，也可以组合使用。

## 2. 触发条件

- 用户第一次创建知识库，不知道该放哪些目录；
- 用户已有一批 Markdown 笔记，希望识别现有习惯并补一份配置；
- 用户准备使用 `KnowledgeBaseCreator`，需要先建立 `kb-profile.yaml`；
- 用户不确定应使用 Obsidian 还是普通 Markdown，需要建议与落地方式；
- 用户新增知识领域，需要在不移动旧笔记的前提下补充目录约定。

## 3. 边界

除非用户明确要求，否则不要：

- 研究主题、检索资料、撰写或改写知识文档；
- 执行质量审查或内容维护；
- 修改、移动、重命名、覆盖已有笔记；
- 创建 `.obsidian/` 目录（由 Obsidian 自己创建）；
- 初始化 Git、安装软件或修改项目配置；
- 为了“结构完整”而创建大量空目录或空笔记；
- 把技术、编程或 IT 当作默认知识领域。

文件安全优先：已有文件只读；任何创建或修改都必须在用户确认之后。

## 4. 核心原则

1. **先探测，再建议**：已有知识库的约定优先于默认结构。
2. **三维独立**：分类按文档主要用途，专业核验按具体论述，文章组织按认知目标；首次默认展示根目录七大类及实用技能五子类，名称与边界只在 `references/structure-presets.md` 定义。已有库沿用现状。
3. **先展示，再写入**：先展示目录树、文件清单与配置内容，用户逐项确认后才创建。
4. **逐项确认**：每一项写入都要先单独展示；可以同次确认已经逐项展示的全清单，不设置隐藏的默认批准。
5. **不写配置也能工作**：用户可以拒绝写入 `kb-profile.yaml`，约定仅在本次会话使用。
6. **最小创建**：只创建用户确认的目录与文件；不制造空目录森林。

## 5. 执行流程

1. **判定模式**：新建知识库，还是接管已有知识库。
2. **澄清需求**：用途、主要知识领域、语言、格式偏好（Obsidian / 普通 Markdown / 其他）、链接风格、结构偏好。
3. **探测约定**（接管时）：`.obsidian/`、Wikilink、Frontmatter 字段、目录层级、文件命名、附件位置、既有 profile。目录独立枚举或核验，不以文件搜索未命中或无 profile 判定没有分类；详见 `references/setup-workflow.md` §4.1。
4. **提出方案**：目录树、命名规则、链接风格、Frontmatter 档位（none / minimal / extended）、附件目录、`kb-profile` 字段；同时说明不会做什么。
5. **逐项确认**：展示将创建的每个目录与文件；用户确认后才执行。
6. **创建骨架**：创建确认项与 `START-HERE.md`；经同意后写入 `kb-profile.yaml`。
7. **验证与交接**：列出实际创建路径、检测到的既有约定、跳过项与未持久化约定，并说明如何继续使用 Creator。

接管已有知识库时，不移动、不重命名、不批量修改 Frontmatter；如果既有约定与建议冲突，记录冲突并按既有约定工作。

详细操作规则、冲突处理、路径安全、失败处理与示例见 `references/setup-workflow.md`。结构预设的选择与目录职责见 `references/structure-presets.md`。

## 6. 配置契约

`kb-profile.yaml` 放在知识库根目录。最小字段共六项：`schema_version` 与 5 项配置字段（`kb.name`、`kb.language`、`format.platform`、`format.link_style`、`structure.preset`）。

```yaml
schema_version: 1

kb:
  name: "知识库名称"
  language: zh-CN

format:
  platform: obsidian        # plain | obsidian | other
  link_style: wikilink      # markdown | wikilink

structure:
  preset: domain            # minimal | standard | domain | custom
  notes_dir: .              # 新默认方案显式指定；字段缺失默认仍为 notes
```

常用可选字段：

| 字段 | 默认值 | 说明 |
| --- | --- | --- |
| `kb.created_by` | `knowledgebase-setup` | 创建者标识 |
| `kb.created_at` | 空 | ISO 8601 日期，使用真实日期 |
| `format.frontmatter` | `minimal` | `none` / `minimal` / `extended` |
| `format.attachment_style` | `relative` | `relative` / `wikilink` |
| `structure.notes_dir` | `notes` | 知识文档目录；笔记在根目录时可用 `.` |
| `structure.attachment_dir` | `attachments` | 附件目录；`none` 表示不使用附件目录，其他值为知识库根目录内相对路径 |
| `conventions.tags` | `optional` | `none` / `optional` / `required` |
| `conventions.heading_numbering` | `false` | 标题是否带编号 |
| `review.default_volatility` | `slow` | `stable` / `slow` / `fast` |

`format.frontmatter` 只选择档位；组合安装时，文档级字段定义与 `knowledgebase-creator` 的 `format-standard.md` §7 对齐；独立运行时按知识库现有字段约定与所选档位确认执行，不读取 Creator 文件。本 Skill 不重复定义字段规则。

完整示例见 `assets/kb-profile.example.yaml`。只写入用户确认过的字段；不因“字段完整”而补写用户未同意的内容。

### 6.1 写入前字段与组合校验

写入 `kb-profile.yaml` 前，必须同时通过以下检查：

1. `schema_version` 是整数 `1`；
2. 六项最小字段完整：`schema_version` 与 5 项配置字段（`kb.name`、`kb.language`、`format.platform`、`format.link_style`、`structure.preset`）；
3. `kb.name` 非空；`kb.language` 非空，使用 BCP 47 形式；其余字段值在允许范围内；
4. 平台、链接和附件组合合法；
5. 如果提供 `structure.notes_dir` 或 `structure.attachment_dir`，其值必须是知识库根目录内的相对路径，不含 `..`；`structure.attachment_dir` 可以是 `none`，表示不使用附件目录；
6. `structure.preset: domain` 时，必须确认至少一个分类子目录（可两层）；首次新库完整展示七类与五子类，并逐项确认后可建空骨架，禁止未确认空目录。未确认分类时停止写入，要求补充分类或重选预设；已有库只记录现状，不补默认分类。

组合规则：

| `format.platform` | `format.link_style` | `format.attachment_style` |
| --- | --- | --- |
| `plain` | 仅 `markdown` | 仅 `relative` |
| `obsidian` | `markdown` 或 `wikilink` | `relative` 或 `wikilink` |
| `other` | v1 保守使用 `markdown` | v1 保守使用 `relative` |

`format.frontmatter` 为 `none`、`minimal` 或 `extended`，不受平台组合限制。Wikilink 链接和 Wikilink 附件只在 `obsidian` 下有效。

如果用户选择的组合不合法：

- 先说明冲突和后果；
- 给出两到三个合法选项；
- 用户重新确认前，不写 `kb-profile.yaml`；
- 用户拒绝修正时，不写 profile，并在报告中说明“约定未持久化”。

修改已有 profile 时，按同一规则校验；先展示 diff，取得确认后再写入。

如果用户同意创建 profile，但拒绝其中某个最小字段，不要写入一个不完整的 profile；改为不写 profile，并在报告中说明。可选字段只在用户明确确认时写入。

用户拒绝写入配置时：不创建 `kb-profile.yaml`，在报告中说明本次会话采用的约定，并提示下次需要重新探测。

读取方遇到未知字段应忽略；遇到更高 `schema_version` 时使用已知字段并降级运行，不因版本更高而失败。

## 7. 文件与加载

| 文件 | 何时读取 | 用途 |
| --- | --- | --- |
| `references/setup-workflow.md` | 每次执行建库或接管 | 完整流程、探测、确认、创建、验证与交接 |
| `references/structure-presets.md` | 需要提出目录结构时 | 四种预设、目录职责、命名与接管映射 |
| `assets/START-HERE.md` | 用户确认创建起始页时 | 面向使用者的知识库说明，按实际情况调整后写入 |
| `assets/kb-profile.example.yaml` | 解释或写入配置时 | 字段含义、允许值与 YAML 示例 |

本 Skill 是自包含的：不依赖仓库级维护文档，也不要求 `knowledgebase-creator` 先安装。

## 8. 建库之后

### 8.1 写第一篇知识文档

建议用户使用 `knowledgebase-creator`，并给出具体主题和资料范围。例如：

```text
用 knowledgebase-creator 帮我写一篇“家庭常备药如何分类存放”。
先说明需要哪些资料；不要编造来源，不确定的地方要标注。
```

### 8.2 丰富已有内容

建议先读取原笔记，再补充、比较或重写为新文档，不覆盖原始笔记。例如：

```text
读取 notes/ 里的这篇笔记，帮我补充成一个独立的知识文档。
保留原笔记不动；引用我的资料时标注来源；资料不足的地方写清楚。
```

### 8.3 维护约定

- 修改 `kb-profile.yaml` 前先备份；
- 或重新运行 Setup 的接管模式，让 Agent 探测现状并提出差异，确认后再写入；
- 新增领域时，只提出新增目录，不移动旧笔记；
- 结构维护、批量重命名和孤立笔记检查属于后续能力，不在建库阶段承诺。

### 8.4 独立安装

Setup 可以单独安装：即使没有 Creator，也能完成建库、目录约定与配置。组合安装时，唯一的数据契约是知识库根目录的 `kb-profile.yaml`。

## 9. 交付报告

完成后至少报告：

- 已创建的目录与文件；
- 跳过或冲突的项目及原因；
- 检测到的既有约定（平台、链接、笔记目录、附件目录、元数据）；
- 是否写入 `kb-profile.yaml`；未写入时说明“约定未持久化”；
- 后续如何使用 Creator 写作、丰富与维护。

## 10. 总原则

**先探测，再建议；先展示，再写入；领域中立，文件安全；只创建用户确认的内容。**
