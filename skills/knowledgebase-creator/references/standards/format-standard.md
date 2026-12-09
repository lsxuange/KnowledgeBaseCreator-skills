# Format Standard

## 1. 文档目的与适用范围

本文件定义 KnowledgeBaseCreator 如何确定一篇知识文档的**格式配置**，以及在不绑定 Obsidian 的情况下如何生成 Markdown 文档。

它负责：

- 读取并校验知识库根目录的 `kb-profile.yaml`；
- 在 profile、现有笔记约定和默认值之间确定优先级；
- 选择 `plain`、`obsidian` 或 `other` 平台规则；
- 定义 Frontmatter、内部链接、附件、命名和文件安全的一般规则；
- 指定何时加载 `obsidian-standard.md` 作为平台叠加层。

它不负责知识分析、文档结构、证据判断、领域专业规则或质量状态判定。

## 2. 权威与优先级

### 2.1 优先级

格式配置按以下顺序确定：

1. 用户在当前任务中的明确指令；
2. 知识库中已经形成的稳定约定；
3. 知识库根目录的 `kb-profile.yaml`；
4. 本文件的默认规则；
5. 模型自身的通用知识。

`kb-profile.yaml` 是配置，不是对现有笔记的强制改写。profile 与现有约定冲突时，以现有约定为准，并在报告中说明冲突；不要修改 profile；不要静默改写已有笔记，授权的原位修改按 `SKILL.md` §3.1 执行。

优先级按维度判断：

- 平台：用户明确指令 > `.obsidian/` 或稳定的 Obsidian 语法标记 > profile > 默认。
- 链接、Frontmatter、附件：用户明确指令 > 至少三篇同类笔记的稳定约定 > profile > 默认。

Frontmatter 字段中的标签策略以 §7.8 的 `tags: none` 限定为准。

`.obsidian/` 是平台强信号，即使目录为空也判定为 `obsidian`；空目录不自动决定链接、Frontmatter 或附件。profile 写 `plain` 或 `other` 但存在 `.obsidian/` 或稳定 Obsidian 语法时，平台改为 `obsidian` 并报告冲突。单篇笔记的偶然写法不覆盖 profile。如果最终平台仍为 `plain` 或 `other`，`wikilink` 链接或附件按平台约束回退：链接用 Markdown，附件用相对路径，不输出 Wikilink。

### 2.2 与 Obsidian 标准的关系

`obsidian-standard.md` 是 Obsidian 平台的叠加规范，只在解析结果为 `platform: obsidian` 时加载。

- 通用格式选择、profile 解析、平台判定、Frontmatter 策略、链接风格、附件策略、命名与文件安全：以本文件为准。
- Obsidian 特有表示与细化（Wikilink 语法、嵌入、Obsidian 标签语法与层级、Callout、块引用等）：以 `obsidian-standard.md` 为准。
- 文档级元数据字段的名称、类型与适用档位以本文件 §7 为准（`tags` 字段类型见 §7.1）；`tags` 的标签策略以 §10.3 为准；`obsidian-standard.md` 只描述这些字段在 Obsidian 中的平台行为。
- 两者冲突时，平台与通用策略以本文件为准；在 Obsidian 平台内部的具体语法细节以 `obsidian-standard.md` 为准。

`platform: plain` 或 `other` 时，不加载 `obsidian-standard.md`，也不要求 Obsidian 特有语法。

### 2.3 与用户现有知识库的关系

Creator 默认只新建；未经 `SKILL.md` §3.1 授权，不修改已有笔记。授权原位修改时，格式配置同样适用于被修改的文件。格式配置不授权批量转换、重命名或重构已有笔记。

## 3. 读取 kb-profile.yaml

### 3.1 定位

1. 优先在用户指定的知识库根目录查找 `kb-profile.yaml`。
2. 如果用户只给出子目录或单篇笔记，从该目录向上查找最近的 `kb-profile.yaml`。
3. 向上查找不得越过用户授权的工作目录或知识库根目录。
4. 不跟随指向授权范围之外的符号链接。
5. 如果找到多个 profile，使用最近的一个，并在报告中记录实际路径。

没有 profile 时，进入现有约定探测流程，不创建 profile。

### 3.2 解析与校验

阅读 profile 后，检查：

- `schema_version` 是否存在；v1 应为整数 `1`。缺失时按 v1 解释并记录；非整数或小于 1 时按无效 profile 处理；数值高于 1 时按更高版本规则降级。
- 最小字段共六项：`schema_version` 与 5 项配置字段（`kb.name`、`kb.language`、`format.platform`、`format.link_style`、`structure.preset`）；版本另行校验。
- 可选字段是否在允许范围内。
- 如果提供 `structure.notes_dir` 或 `structure.attachment_dir` 的实际路径，其值必须是知识库根目录内的相对路径；`structure.attachment_dir: none` 表示不使用附件目录。拒绝绝对路径、含 `..` 的路径和指向根目录外的符号链接。
- 是否存在重复键、制表符缩进或明显 YAML 语法错误。

处理规则：

- 未知字段：忽略，不报错。
- 可选字段缺失：使用默认值，不视为错误。
- 重复键、制表符缩进或明显 YAML 语法错误：按 YAML 无法解析处理。

| 情况 | 处理 |
| --- | --- |
| `schema_version` 缺失 | 视为 `1`，在报告中记录警告，来源记为 `mixed` |
| `schema_version > 1` | 使用已知字段，警告并降级运行，来源记为 `mixed` |
| `schema_version` 非整数或小于 `1` | profile 不生效；按现有约定或默认解析，报告配置冲突 |
| 最小字段缺失 | 该字段使用探测结果或默认值；`structure.preset` 默认 `custom` |
| 字段值非法 | 使用探测结果或默认值，报告配置冲突 |
| 组合无效（例如 `plain + wikilink`、`other + wikilink`） | 按平台约束回退：链接用 Markdown，附件用相对路径；报告配置冲突 |
| YAML 无法解析 | 不猜测内容；改用现有约定探测，并报告 profile 未生效 |
| profile 不可读或权限不足 | 报告限制，按探测结果工作 |

### 3.3 字段映射

| 字段 | 影响 | 缺失或非法时的处理 |
| --- | --- | --- |
| `kb.name` | 报告中的知识库名称 | 使用目录名或“未命名知识库” |
| `kb.language` | 主要写作语言 | 跟随用户当前语言 |
| `format.platform` | 平台规则与叠加层 | 探测；默认 `plain` |
| `format.link_style` | 内部链接写法 | 按平台默认：Obsidian 用 `wikilink`，其他用 `markdown` |
| `format.frontmatter` | 是否写 YAML 及字段范围 | 探测；默认 `minimal` |
| `format.attachment_style` | 附件引用方式 | 默认 `relative` |
| `structure.preset` | 目录结构预设；`domain` 触发 §5.1 的分类目录路由，其他值只影响报告与目录核对 | 缺失或非法时按 `custom` 记录并报告 |
| `structure.notes_dir` | 新笔记输出根目录；`domain` 路由见 §5.1 | 使用目标目录或 `notes`；绝对路径、含 `..` 或越界路径不使用 |
| `structure.attachment_dir` | 新附件存放目录 | 使用现有附件目录或 `attachments`；`none` 表示不使用附件目录；绝对路径、含 `..` 或越界路径不使用 |
| `conventions.tags` | 标签策略 | 默认 `optional` |
| `conventions.heading_numbering` | 标题是否编号 | 默认 `false` |
| `review.default_volatility` | 复审节奏提示 | 默认 `slow` |

`structure.preset` 的允许值为 `minimal`、`standard`、`domain`、`custom`。Creator 验证并记录该字段，`preset: domain` 时按 §5.1 在已有一层或两层分类中选择；不修改 profile，不自动创建、移动或重命名目录。其他 preset 的写入目录仍以 `structure.notes_dir` 或用户指定目标为准。

`review.default_volatility` 只影响复审提示，不改变证据要求，也不参与 E0–E3。

### 3.4 来源记录

在开始写作前，明确记录格式配置的来源：

- `profile`：来自 `kb-profile.yaml`；
- `detected`：来自现有笔记的稳定约定；
- `default`：使用本文件默认值；
- `mixed`：部分来自 profile、部分来自探测或默认。

报告中应说明来源，避免用户误以为所有设置都已持久化。

## 4. 探测现有约定

### 4.1 探测内容

在目标知识库中抽样检查：

- 是否存在 `.obsidian/`；
- 内部链接以 `[[...]]` 为主，还是以 `[文本](路径.md)` 为主；
- Frontmatter 是否存在，常见字段是什么；
- 标签、标题编号、文件名命名习惯；
- 附件目录与附件引用方式；
- 笔记根目录、收件箱、领域文件夹和归档目录；
- 是否使用 Callout、块引用、嵌入等 Obsidian 扩展语法。

### 4.2 稳定约定

只有形成稳定模式时，才把观察结果当作约定：

- 至少三篇同类笔记呈现一致写法，或用户明确说明；
- 单篇笔记的偶然写法不覆盖 profile；
- 新旧笔记混用时，记录为混合约定，不强行统一；
- 空目录或没有 Markdown 文件时，不存在可观察的格式约定。

### 4.3 冲突处理

- 现有笔记稳定使用 Wikilink，而 profile 写 `markdown`：以现有笔记为准，报告冲突。
- 现有笔记稳定使用 Markdown 链接，而 profile 写 `wikilink`：以现有笔记为准，报告冲突。
- 现有笔记没有 Frontmatter，而 profile 写 `minimal`：如果这是稳定模式，以现有笔记为准；否则按 profile。
- 现有附件集中存放，而 profile 指向另一个目录：以现有目录为准，不移动附件。
- profile 写 `plain` 或 `other`，但存在 `.obsidian/` 或稳定的 Obsidian 语法：平台改为 `obsidian`（空 `.obsidian/` 也足够），报告冲突；链接、Frontmatter 和附件仍按 §2.1 的维度优先级解析，不自动切换为 Wikilink。

## 5. 解析结果

开始写作前，形成一个内部格式配置记录：

```text
format:
  source: profile | detected | default | mixed
  profile_path: <实际路径或 none>
  platform: plain | obsidian | other
  link_style: markdown | wikilink
  frontmatter: none | minimal | extended
  attachment_style: relative | wikilink
  preset: minimal | standard | domain | custom
  notes_dir: <相对路径或 .>
  target_dir: <本次实际输出目录>
  attachment_dir: <相对路径或 none>
  tags: none | optional | required
  heading_numbering: true | false
  volatility: stable | slow | fast
```

这个记录用于写作与审查，不需要写入知识库。Creator 不创建、不修改 `kb-profile.yaml`；如用户要求调整配置，只提出字段差异和建议，由 `knowledgebase-setup` 或用户写入。

### 5.1 输出目录路由

`target_dir` 是本次实际写入目录。默认使用 `structure.notes_dir` 或用户指定目录。

`preset: domain` 时，`target_dir` 应是 `notes_dir` 下已存在的一层或两层分类子目录，不静默写入 `notes_dir` 根目录。分类存放、专业领域、文章组织三维独立：按文档主要用途和既有分类职责选位置，不用 Claim 的专业领域名或文章形态机械匹配文件夹，更不能把七大类转成七个专业枚举。

选择顺序：

1. 当前任务明确给出的完整输出路径或分类目录优先；检查其存在性、同名冲突及根目录范围。用户明确提供完整路径即构成本次目标确认，不重复询问。
2. 只提供主题时，依据用户约定、已有起始说明和实际分类职责，选择唯一适配的一层或两层目录；旧 `notes/领域/子类/` 与编号中文根分类均可用。
3. 若子类唯一适配，选子类；父子均可能承载、多个候选、不知道职责或分类缺失时，展示候选与原因并询问，不自动建目录，不静默退回根目录或其他杂项。
4. 排除附件、收件箱、模板、归档、配置和说明等辅助位置，不以“位于根目录”就认定为分类。没有分类目录时请用户补充方案或转交 Setup。
5. **独立核验目录，不以文件搜索推断目录不存在**：枚举 `notes_dir` 下的目录项，或直接核验候选完整路径的存在性与目录类型。Glob/文件搜索未命中只表示没有匹配文件，不能证明目录不存在；空分类目录仍然存在。缺少 `kb-profile.yaml` 也不等于没有分类。只有完成目录枚举或候选路径存在性核验后，才能报告分类缺失。
6. 跨类一篇只选一个主目录，链接真实已有笔记；独立目标可建议拆篇，不复制全文。

`notes_dir: .` 或实际拟写知识库根目录时，仍必须确认本次目标。当前任务明确完整路径已满足确认；仅主题时展示拟写完整路径并取得确认后写入。建库时确认分类骨架不等于永久授权任意输出。用户明确指定 `notes_dir` 之外但仍在授权知识库内的目录时，按指令执行并报告偏离；所有目标须通过 §10.4。Creator 仅选择现有分类，新增分类由 Setup 或用户另行确认处理，不跨 Skill 读取分类定义。

## 6. 平台规则

### 6.1 Obsidian

适用：`platform: obsidian`。

- 加载 `obsidian-standard.md` 作为具体表示细则。
- 内部链接按 `link_style`：
  - `wikilink`：使用 `[[笔记名]]`、`[[笔记名|显示文本]]`、`[[笔记名#标题]]`；
  - `markdown`：使用相对路径 Markdown 链接。
- Frontmatter 按第 7 节策略；字段定义见第 7 节，Obsidian 平台特有的 YAML 行为参考 `obsidian-standard.md`。
- 附件按第 9 节策略；`wikilink` 可使用 `![[文件]]`，`relative` 使用 `![](路径)`。
- 可以使用 Obsidian 扩展语法，但只在确有需要时使用；不假设插件、主题或第三方扩展存在。
- 不创建 `.obsidian/` 目录。

### 6.2 Plain Markdown

适用：`platform: plain`。

- 不加载 `obsidian-standard.md`。
- 不使用 Wikilink、`![[...]]` 嵌入、块引用、Callout 或 Obsidian 专属标签语法。
- 内部链接使用 Markdown 相对路径：`[文本](相对路径.md)`。
- 外部链接使用标准 Markdown：`[文本](https://example.com)`。
- 附件使用相对路径：`![说明](attachments/文件.png)`。
- Frontmatter 仅在策略为 `minimal` 或 `extended`，或现有笔记已经使用时添加。
- 标签只在 Frontmatter 中按约定记录；不使用 `#标签` 作为分类系统，除非现有笔记已经这样使用。
- Mermaid、数学公式和代码块使用标准 fenced code；渲染效果取决于阅读工具，不假设特定平台。
- `platform: plain` 与 `link_style: wikilink` 是无效组合；以平台约束为准，改用 Markdown 链接，并报告配置冲突。`platform: other` 也不直接生成 Wikilink；按 §6.3 确认平台归属，仍为 `other` 时使用 Markdown 链接。

### 6.3 Other

适用：`platform: other`。

- 先探测现有笔记和用户工具的实际能力；
- 无法判断时默认按 `plain` 处理；
- 不使用 Obsidian 专属语法（包括 Wikilink 和 `![[...]]` 嵌入）；如果现有笔记稳定使用，先确认是否应把平台判定为 `obsidian`，不要在 `other` 下直接生成 Wikilink；
- 仍为 `other` 时，链接和附件使用 Markdown 相对路径；
- 在报告中说明“平台能力未确认，按保守规则生成”。

## 7. Frontmatter 策略

本节是文档级元数据字段（名称、类型、适用档位）的唯一权威；`tags` 的标签策略归 §10.3，本节只定义 `tags` 字段类型，不定义其策略。`obsidian-standard.md` 只描述这些字段在 Obsidian 中的平台行为，不重新定义字段。模板、示例和工作流只引用本节，不另立字段规则。

### 7.1 基础字段集合

基础元数据是本节定义的最小范围，按档位与现有约定选用，不要求每篇文档全部包含：

| 字段 | 类型 | 适用档位 | 含义 | 使用条件 |
| --- | --- | --- | --- | --- |
| `title` | String | minimal、extended | 文档标题 | 推荐使用；与正文一级标题或文件名语义一致 |
| `description` | String | minimal；extended 仅当现有集合已包含或用户明确要求 | 文档主题与覆盖范围的简洁说明 | 可选，不设为必填；只在有真实内容可写时使用，不代替正文摘要 |
| `aliases` | List | minimal、extended | 同一知识主题的其他真实名称 | 可选；仅确有别名时使用，不把关联概念当作别名 |
| `tags` | List | minimal、extended | 分类与检索标签 | 按 `conventions.tags` 执行（见 §10.3） |
| `created` | Date | minimal、extended | 文档首次创建日期 | 仅在知识库已有日期字段习惯时使用 |
| `updated` | Date | minimal、extended | 最近一次实质性内容修改日期 | 仅在知识库已有日期字段习惯时使用 |

`source`、`status` 等扩展字段不属于基础字段，不因任一档位（minimal 或 extended）默认添加。只有现有知识库的字段集合已经包含同名或同义字段时才沿用；`minimal` 下可以沿用现有集合中的字段，但不主动新增。`source` 通常为 String 或 List，`status` 通常为 String；具体类型与字段命名沿用现有知识库约定。`source` 只是文档层面的资料来源，不替代 Claim 级证据记录（按 `evidence-standard.md`）；`status` 只反映已有状态管理，不用于表达质量状态或 E0–E3。

### 7.2 日期字段

- 日期统一使用 `YYYY-MM-DD`。
- `created` 表示首次创建日期，创建后不随内容修改改变。
- `updated` 表示最近一次实质性内容修改的日期；只在实际内容变化时更新，仅格式微调（例如调整空格、换行或链接显示文本）不更新。
- 不得根据文件系统修改时间推断文档创建日期。
- 无法确认真实日期时，省略该字段或向用户询问，不编造日期。
- 是否使用日期字段由知识库现有习惯决定；新增文档不强制添加。

### 7.3 标签与 aliases

`tags` 的使用由 `conventions.tags` 的 `none / optional / required` 策略决定，具体标签策略见 §10.3；不得为凑数编造标签。Obsidian 标签语法、层级和标签面板行为见 `obsidian-standard.md`。

`aliases`：

- 保留为可选字段，不因本次调整删除或改名。
- 只记录同一知识主题的真实别名（常见缩写、全称、译名等）。
- 不把相关概念、上位概念或标签当作别名。

### 7.4 none

- 不写 YAML Frontmatter。
- 如果模板包含 YAML，删除后再写入成稿。
- 如果现有笔记已经稳定使用 YAML，现有约定优先；报告冲突，不擅自删除已有字段。
- 缺少 YAML 不是格式问题。

### 7.5 minimal

- 推荐使用具有实际价值的基础字段，但不强制全部包含。
- `title` 推荐使用；`description`、`aliases` 按需使用；`tags` 按 `conventions.tags` 执行；`created`、`updated` 仅在知识库已有该习惯时使用。
- 不新增 `source`、`status`；仅当现有集合已包含时沿用；不为满足字段数量编造内容。
- 字段含义与使用条件见 §7.1–§7.3；`tags` 的标签策略见 §10.3。

### 7.6 extended

- 沿用现有知识库的字段集合与命名，不擅自引入新的元数据体系。
- 可以包含现有约定中的 `created`、`updated`、`source`、`status` 等字段；`description` 仅在现有集合已包含或用户明确要求时使用。
- 不虚构日期、来源或状态。
- 不在 YAML 中记录 Claim 级 E0–E3，也不把 E 等级作为标签或分类字段。
- `source` 只是文档层面的资料来源，不替代 Claim-Evidence 记录。

### 7.7 通用 YAML 要求

- YAML 位于文件最前面，使用 `---` 包裹；
- 字段名与现有约定一致；
- 使用两个空格缩进，不使用制表符；
- 不出现重复字段；
- 字符串引号完整；
- 不把正文写入 Frontmatter。

### 7.8 冲突裁决

Frontmatter 字段按以下顺序裁决：

1. 用户在当前任务中的明确指令；
2. 知识库中已经形成的稳定字段约定；
3. `kb-profile.yaml`（profile 只能选择档位和标签策略，不单独定义字段集合）；
4. 本节的默认规则。

现有约定与 profile 冲突时，以现有约定为准，并在报告中说明；不修改 profile，不静默改写已有笔记。不得为了满足字段数量、标签数量或形式统一而编造内容。

`conventions.tags: none` 是对第 2–3 项的限定：标签策略为 `none` 时不添加 `tags`，即使现有笔记稳定使用标签；此时将 profile 与现有约定的冲突报告给用户并等待裁决，不静默添加。用户在当前任务中明确要求添加标签的，按第 1 项执行。

## 8. 内部链接策略

### 8.1 通用原则

- 内部链接只指向真实存在或明确说明“待创建”的笔记；
- 不为了增加链接数量而堆积链接；
- 不在链接中伪造目标；
- 外部网页使用普通 URL，不使用 Wikilink；
- 附件链接按第 9 节处理，不与知识笔记链接混用；
- 已有笔记的链接风格不因本次新建而被批量转换。

### 8.2 markdown

- 使用相对当前文件的路径：`[文本](相对路径.md)`；
- 可以带标题锚点：`[文本](相对路径.md#标题)`；
- 不使用绝对文件系统路径；
- 不在正文中使用 `file://`；
- Markdown 相对路径目标缺失属于错误，应在交付前修复或报告；
- 路径中的空格按目标工具的兼容方式处理，优先使用不含空格的稳定文件名。

### 8.3 wikilink

仅在 `platform: obsidian` 且 `link_style: wikilink` 时使用：

- `[[笔记名]]`；
- `[[笔记名|显示文本]]`；
- `[[笔记名#标题]]`；
- 不使用 `.md` 后缀；
- 同名笔记会造成解析歧义，创建前检查重名；
- 目标尚不存在时，明确说明“尚未创建”，不要假装链接有效；
- 外部网页不使用 Wikilink。

### 8.4 混合约定

如果现有知识库同时使用两种链接：

- 新文档选择一种主要风格，优先跟随同类笔记；
- 不批量改写旧笔记；确需修改时按 `SKILL.md` §3.1 逐文件授权；
- 在报告中说明混合状态；
- 链接检查脚本会把无法解析的 Wikilink 记为警告，把缺失的 Markdown 相对路径记为错误。

## 9. 附件策略

### 9.1 relative

- 附件放在 `attachment_dir` 下；`attachment_dir: none` 时按 §9.4 处理。
- 使用相对路径引用：`![说明](attachments/文件.png)`；
- 不移动已有附件；
- 新附件使用稳定、可读的文件名；
- 不在多个目录重复保存同一附件。

### 9.2 wikilink

仅在 `platform: obsidian` 时使用：

- 使用 `![[文件.png]]` 或带说明的嵌入方式；
- 仍遵循 `attachment_dir` 与现有附件目录约定；`none` 时按 §9.4 处理。
- 不假设 Obsidian 的附件自动整理功能；
- 不擅自修改附件存储结构。

### 9.3 无效组合

`platform: plain` 与 `attachment_style: wikilink` 是无效组合；改用相对路径，并报告配置冲突。`platform: other` 同样不直接使用 Wikilink 附件；按 §6.3 处理，仍为 `other` 时使用相对路径。

### 9.4 none

`structure.attachment_dir: none` 表示不使用附件目录。此时：

- 不创建附件目录；
- 需要写图片或附件时，先向用户确认存放位置；
- 用户未确认时，不写入附件，并在交付报告中说明；
- 不把 `notes_dir` 或其他目录当作默认附件目录。

## 10. 命名与文件安全

### 10.1 文件命名

- 文件名表达知识主题，不使用“学习笔记”“资料整理”“其他”等含糊名称；
- 不使用日期或序号作为主要名称，除非现有知识库已经这样使用；
- 避免 `< > : " / \ | ? *` 等文件系统特殊字符；
- 避免结尾空格或点；
- 创建前检查同名文件；
- 文件名语言跟随知识库主要语言，不强制翻译。

### 10.2 标题编号

- `heading_numbering: true`：按知识库约定给章节编号，保持一致；
- `heading_numbering: false`：不使用编号；
- 不因模板带编号就默认保留。

### 10.3 标签

字段类型与适用档位见 §7.1；本节定义标签策略，不定义字段类型。

- `tags: none`：不添加标签；
- `tags: optional`：只在有实际分类价值时添加；
- `tags: required`：每篇文档应有有意义的标签，但不得为了满足数量而编造分类；无法合理归类时，向用户说明，不强行添加。

在需要添加标签时（`optional` 或 `required`），标签治理遵循：

- 优先沿用已有标签；
- 使用具有稳定分类价值的标签；
- 避免过度细分；
- 避免同义标签重复；
- 避免创建仅适用于单篇文档的临时标签；
- 不要将所有正文关键词都转化为标签。

### 10.4 文件安全

文件操作模式、新建与修改的授权边界，统一以 `SKILL.md` §3.1 为准；本节不另立授权规则。

本节只检查格式写入安全：

- 写入前确认目标路径、目录存在性和同名冲突；
- 写入目标和附件目录必须解析在知识库根目录内；不跟随指向根目录外的符号链接；
- 目标不可写或权限不足时，明确报告，不假装成功；
- 用户提供的原始资料保持只读。

## 11. 正文格式

所有平台共同要求：

- 一个文档通常只有一个一级标题；
- 标题层级连续，不随意跳级；
- 段落、列表、表格结构完整；
- 代码块使用 fenced code 并标注语言；
- 数学公式语法完整；
- 图片有来源或说明；
- 不为视觉效果牺牲可读性；
- 不把模板提示文字写入成稿。

平台差异：

- `obsidian`：可以使用 Callout、块引用、嵌入等扩展语法，但不得假设插件存在；
- `plain`：只使用标准 Markdown 和常见扩展；Obsidian 专属语法视为不兼容；
- `other`：按探测结果，无法判断时使用保守的 CommonMark 子集。

## 12. 审查与交付

### 12.1 写作前

在内容生产开始时记录格式配置来源与解析结果。若配置冲突，先说明采用哪一种，再开始写作。

### 12.2 写作后

按解析结果检查：

- `frontmatter: none`：不因缺少 YAML 扣分；出现 YAML 时检查是否为既有约定。
- `frontmatter: minimal`：检查字段是否少而有效；`description`、`created`、`updated` 是否有真实依据（`description` 不代替正文摘要，`created` 不从文件修改时间推断）；日期字段是否符合 `YYYY-MM-DD`。
- `frontmatter: extended`：检查字段是否符合现有约定，是否存在虚构元数据；日期字段是否符合 `YYYY-MM-DD`，`description` 是否仅在现有集合已包含或用户明确要求时出现。
- `link_style: markdown`：检查相对路径、目标存在性和锚点；不要求 Wikilink。
- `link_style: wikilink`：检查 Wikilink 语法、重名和目标；不把未创建目标当作已存在。
- `platform: plain` 或 `other`：出现 `[[...]]`、`![[...]]`、块引用或 Callout 时，标记为平台不兼容。
- `platform: obsidian`：按 `obsidian-standard.md` 检查 Obsidian 语法。
- `attachment_style`：按相对路径或 Wikilink 规则检查附件引用。

### 12.3 脚本

- `validate_markdown.py` 检查 Markdown 结构，包括空文件、编码、Frontmatter、标题层级、空标题、空章节、占位符、模板注释残留、代码块闭合与语言标注、表格列数；它不解析 profile，不判断平台。
- `check_internal_links.py` 同时支持 Wikilink、Markdown 相对路径链接与 Markdown 图片引用；Wikilink 无法解析记为警告，相对路径链接或图片缺失记为错误。
- 脚本通过不等于质量审查通过；PASS / CONDITIONAL / FAIL 仍由 `quality-review-workflow.md` 判定。

自动可检与必须人工的边界：

| 检查项 | 自动可检（脚本） | 必须人工 |
| --- | --- | --- |
| 空文件/编码/Frontmatter 未闭合、重复键、制表符 | `validate_markdown.py` | — |
| 标题层级/多个 H1/空标题/空章节 | `validate_markdown.py` | 章节是否承担解释任务（`document-structure.md` §5.5） |
| 代码块未闭合/代码块缺语言/表格列数 | `validate_markdown.py` | 代码可运行性、版本与环境正确性 |
| 占位符/模板注释残留 | `validate_markdown.py` | 残留内容是否影响语义 |
| Wikilink/相对链接/图片目标存在性 | `check_internal_links.py` | 链接必要性、语义、目标是否应存在 |
| 知识准确性、证据充分性、Claim 类型与 E0–E3 | 不检查 | 全部人工 |
| 案例类型/来源或假设声明/案例与知识点对应 | 不检查 | 100% 人工 |
| 版本、环境、命令与代码验证状态 | 不检查 | 按 `domain-standard.md` §4.9 人工抽查 |
| 平台语义（plain/other 下误用 Obsidian 语法） | 不检查 | 按 `format-standard.md` 人工判断 |
| PASS/CONDITIONAL/FAIL | 不检查 | 仅 `quality-review-workflow.md` 判定 |

模板文件 `*-template.md` 跳过空章节与模板注释检查；脚本是可选增强，通过不等于质量审查通过。

### 12.4 交付报告

至少报告：

- 格式配置来源（profile / detected / default / mixed）；
- 实际输出目录（`target_dir`）；
- 实际平台与链接风格；
- Frontmatter 策略；
- 附件策略；
- 因 profile 与现有约定冲突而采用的实际规则；
- 未持久化的配置或无法确认的平台能力。

## 13. 示例

### 13.1 Obsidian 知识库

```yaml
schema_version: 1
kb:
  name: "生活知识库"
  language: zh-CN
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

解析结果：加载 `obsidian-standard.md`；新笔记写入 `notes/`；内部链接用 Wikilink；附件用 Obsidian 嵌入；Frontmatter 只写有价值的字段。

### 13.2 普通 Markdown 知识库

```yaml
schema_version: 1
kb:
  name: "研究笔记"
  language: zh-CN
format:
  platform: plain
  link_style: markdown
  frontmatter: minimal
  attachment_style: relative
structure:
  preset: custom
  notes_dir: .
  attachment_dir: assets
conventions:
  tags: optional
  heading_numbering: true
review:
  default_volatility: slow
```

解析结果：不加载 `obsidian-standard.md`；新笔记写入根目录；内部链接用相对路径 Markdown；附件用 `assets/` 相对路径；标题带编号；不使用 Wikilink、嵌入或 Callout。

### 13.3 没有 profile

知识库没有 `kb-profile.yaml`，但抽样发现 20 篇笔记都使用 Markdown 相对链接和 Frontmatter 的 `title`、`tags`，没有 `.obsidian/`。

解析结果：`source: detected`；`platform: plain`；`link_style: markdown`；`frontmatter: minimal`；`attachment_style: relative`。报告中说明“未找到 profile，按现有笔记约定工作”。

## 14. 非目标

- 不定义证据概念、Claim 类型或 E0–E3；
- 不定义领域专业判断；
- 不定义文章结构；
- 不判定质量状态；
- 不负责迁移、批量重命名或重构已有知识库；
- 不要求所有知识库都使用同一种格式。
