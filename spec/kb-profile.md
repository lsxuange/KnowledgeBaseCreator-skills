# kb-profile 契约 v1

## 1. 目的

`kb-profile` 是 `KnowledgeBaseSetup` 与 `KnowledgeBaseCreator` 之间唯一的数据契约。它记录一个知识库的格式、结构与复审约定，使两个 Skill 可以独立安装、独立运行，又能在组合使用时保持一致。

它不是知识内容，不是规范正文，也不替代知识库中已经存在的目录与链接约定。

## 2. 位置与文件名

- 默认位置：知识库根目录 `kb-profile.yaml`。
- 文件名固定；不使用 `.kb/profile.yaml` 作为 v1 默认，以免增加探测分支。
- 文件可选：没有它时，Creator 自动探测并使用会话内默认值。

## 3. 优先级

优先级按维度判断，不按整份配置一刀切：

- 平台：用户明确指令 > `.obsidian/` 或稳定的 Obsidian 语法标记 > `kb-profile.yaml` > 默认值。
- 链接、Frontmatter、附件：用户明确指令 > 至少三篇同类笔记的稳定约定 > `kb-profile.yaml` > 默认值。

`.obsidian/` 是平台强信号，即使目录为空也判定为 `obsidian`，但不单独决定链接、Frontmatter 或附件策略。单篇笔记的偶然写法不覆盖 profile。

如果 profile 与观察到的既有约定冲突，以既有约定为准，并向用户说明冲突；不要静默改写知识库，也不要修改 profile。运行时细节以 `skills/knowledgebase-creator/references/standards/format-standard.md` §2 为唯一权威。

## 4. 最小字段（Setup 至少写入）

最小字段共六项：`schema_version` 与 5 项配置字段（`kb.name`、`kb.language`、`format.platform`、`format.link_style`、`structure.preset`）。

| 字段 | 类型 | 允许值 | 说明 |
|---|---|---|---|
| `schema_version` | integer | `1` | 契约版本；v1 固定为 1 |
| `kb.name` | string | 任意 | 知识库名称，用于报告与提示 |
| `kb.language` | string | BCP 47，如 `zh-CN` | 主要写作语言 |
| `format.platform` | string | `plain` / `obsidian` / `other` | 格式平台 |
| `format.link_style` | string | `markdown` / `wikilink` | 内部链接风格 |
| `structure.preset` | string | `minimal` / `standard` / `domain` / `custom` | 目录结构预设 |

Setup 只写用户确认过的字段；不因“字段完整”而补写用户未同意的内容。

## 5. 可选字段

| 字段 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `kb.created_by` | string | `knowledgebase-setup` | 创建者标识 |
| `kb.created_at` | string | 空 | ISO 8601 日期 |
| `format.frontmatter` | string | `minimal` | `none` / `minimal` / `extended` |
| `format.attachment_style` | string | `relative` | `relative` / `wikilink` |
| `structure.notes_dir` | string | `notes` | 知识文档目录；笔记直接放在知识库根目录时使用 `.` |
| `structure.attachment_dir` | string | `attachments` | 附件目录；`none` 表示不使用附件目录，其他值必须是知识库根目录内的相对路径 |
| `conventions.tags` | string | `optional` | `none` / `optional` / `required` |
| `conventions.heading_numbering` | boolean | `false` | 标题是否带编号 |
| `review.default_volatility` | string | `slow` | `stable` / `slow` / `fast` |

Creator 对缺失字段使用默认值，不因字段缺失而失败。

`inbox/` 是结构预设中的使用约定，不是 v1 字段。Creator 不需要知道收件箱位置也能工作；只有在用户明确要求整理收件箱时才读取该目录。

### 5.1 组合约束

平台、链接与附件必须满足以下组合：

| `format.platform` | `format.link_style` | `format.attachment_style` |
|---|---|---|
| `plain` | 仅 `markdown` | 仅 `relative` |
| `obsidian` | `markdown` 或 `wikilink` | `relative` 或 `wikilink` |
| `other` | v1 保守使用 `markdown` | v1 保守使用 `relative` |

`format.frontmatter` 不受平台组合限制。Wikilink 链接和 Wikilink 附件只在 `obsidian` 下有效。

- Setup 发现组合不合法时，说明冲突并给出合法选项；用户重新确认前不写 profile。
- Creator 遇到不合法组合时按平台约束回退：链接用 Markdown、附件用相对路径，并报告配置冲突；不修改 profile。
- `platform: other` 不直接生成 Wikilink 或 Obsidian 专属语法；无法确认工具能力时按保守规则处理。

### 5.2 `structure.preset` 语义

| 预设 | 含义 |
|---|---|
| `minimal` | 只有知识文档与附件 |
| `standard` | 在 `minimal` 基础上增加收件箱等使用约定 |
| `domain` | 知识文档按用途分类组织，支持一层或两层已有分类；Creator不自动创建目录 |
| `custom` | 按用户现有目录习惯，不套用固定结构 |

`preset: domain` 时，Creator 在 `notes_dir` 下已存在的一层或两层分类中，按文档主要用途和既有分类职责选输出目录，不按专业领域名机械匹配；分类、专业核验、文章组织三维独立。辅助目录排除在分类之外。分类缺失、父子均可能适配或多个候选时询问，不自动创建、移动、重命名或退回根目录。`notes_dir: .` 仍需本次目标确认；当前任务给出的明确完整路径即确认，仅主题则展示拟写路径并取得确认。建库确认不构成后续任意写入授权。运行时权威见 Creator `format-standard.md` §5.1。

首次新库默认展示七类和五技能子类（权威定义在 Setup `structure-presets.md`），确认后用 `domain` 与显式 `notes_dir: .`；已有库不补目录、不自动迁移。字段缺失默认 `notes` 不变，四个 preset 与六项最小字段不变。两份传统 YAML 示例保留 `standard`、`notes`，通过注释及独立根分类示例展示新方案。

`structure.preset` 缺失或值非法时，Creator 按 `custom` 记录并报告，不因此失败。这是运行时降级，与 Setup 首次展示默认方案不同。

`target_dir` 不是 profile 字段。它是 Creator 解析 profile 与用户指令后得到的本次实际输出目录，默认取 `structure.notes_dir` 或用户指定目录。

## 6. 写入与拒绝

- Setup 必须逐项展示目录树与 YAML，用户确认后才写入。
- 用户拒绝写入时：不创建文件；本次会话使用探测结果或用户口述约定；报告中明确说明“约定未持久化”。
- Creator 可以在用户明确要求时提议创建或更新 profile，但不得自行写入。
- 任何对已有 profile 的修改都必须展示 diff 并取得授权。

## 7. 版本与兼容

- `schema_version: 1` 内只做向后兼容的增量字段；未知字段由读取方忽略。
- `schema_version` 缺失时视为 `1`，在报告中记录警告，来源记为 `mixed`。
- `schema_version` 非整数或小于 `1` 时，profile 不生效；回退到现有约定探测或默认值，并报告配置冲突。
- 读取方遇到更高版本时：使用已知字段、发出警告、降级运行，不失败。
- 破坏性变更升级为 `schema_version: 2`，并提供迁移说明；迁移需要用户确认。
- 详细策略见 `spec/compatibility.md`。

## 8. 示例

```yaml
schema_version: 1
kb:
  name: "个人知识库"
  language: zh-CN
  created_by: knowledgebase-setup
  created_at: "2026-12-04"
format:
  platform: obsidian
  link_style: wikilink
  frontmatter: minimal
  attachment_style: wikilink
structure:
  preset: standard
  notes_dir: notes
  attachment_dir: attachments
conventions:
  tags: optional
  heading_numbering: false
review:
  default_volatility: slow
```

## 9. 非目标

- 不记录具体笔记内容；
- 不定义证据等级、领域规则或质量状态；
- 不替代知识库的目录与链接约定；
- 不要求所有知识库都必须有 profile。
