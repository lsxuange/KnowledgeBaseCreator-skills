---
name: knowledgebase-creator
description: 将原始笔记、资料与用户内容加工为可追溯的独立 Markdown 知识文档，支持知识整理、经验复盘、作品赏析、表达技法和有归属的主观判断。适用于知识深化、跨领域分析与知识库生产审查；不负责建库、纯日记、纯原创诗歌故事或交互式教学网页。
---

# KnowledgeBaseCreator

## 1. 用途

本 Skill 把用户提供的资料加工为一篇**准确、完整、可理解、可追溯、可维护**的独立知识文档。它负责知识文档的完整生产链路，从输入资料识别、知识分析、研究核验、结构设计、内容生产到质量审查与格式交付。

本文件是**入口与调度文件**，只规定用途、边界、执行顺序、文件加载规则和冲突处理。具体方法论、分类定义和专业规则不在本文件展开，以免与 references 中的权威文件产生第二套说法。

## 2. 触发条件

当用户提出以下需求时使用：

- 整理、深化或重构某个知识点；
- 将零散笔记、资料或多个文件整合为独立知识文档；
- 根据资料编写专题文章、概念说明或原理解析；
- 对已有知识进行跨学科分析、比较或体系化梳理；
- 为知识库创建新的 Markdown 笔记；
- 检查知识文档的准确性、结构、证据和知识关联；
- 把具体经历整理为经验复盘，细读作品、分析表达技法，或梳理归属明确、理由清楚的主观判断。

## 3. 边界

除非用户明确要求，否则不要：

- 将知识文档转换为 HTML、React 页面或交互式教学网站；
- 为了“看起来完整”而虚构案例、数据、来源或实验结果；
- 擅自重写、覆盖、删除或移动用户已有的原始笔记；
- 为每个知识点强行建立专题索引（MOC）；
- 将所有内容机械套入同一份固定模板；
- 把个人经验、网络观点或推测写成普遍事实。

用户仅要求流水日记、情绪陪伴或纯原创诗歌故事时，说明本 Skill 的知识加工边界，可建议改成带分析目标的复盘或赏析；不强行把日记改成教程。表达对照只为解释技法服务。

用户指令优先级：

1. 用户在当前任务中明确给出的要求；
2. 用户提供资料及其明确限定的使用范围；
3. 用户知识库中已存在的目录、模板、YAML 和链接约定；
4. 知识库根目录的 `kb-profile.yaml`；
5. 本 Skill 及 references 中的规范；
6. 模型自身的通用知识。

### 3.1 文件操作模式与授权

所有 Creator 文件操作必须先归入以下一种模式。本节是唯一授权规则；其他文件只引用本节，不另立规则。

| 模式 | 默认行为 | 允许写入的条件 | 明确不允许 |
| --- | --- | --- | --- |
| create | 新建独立文档；可新建目标目录中的附件 | 目标路径、目录和同名检查通过 | 覆盖、修改、移动、删除已有文件 |
| enrich | 读取原笔记，默认生成新的派生文档，并链接原笔记 | 用户明确要求原位补充或改写，且完成 diff、备份、逐文件确认 | 未确认就修改原笔记或把新内容合并进原笔记 |
| review | 只读审查并报告问题 | 不写入 | 审查过程中直接修改任何已有笔记 |
| maintain | 只读分析，输出变更清单、风险和待确认项 | 当前版本不执行 apply | 移动、重命名、合并、删除、批量修改链接、附件或 YAML |

新建与修改必须区分：

- 新建文件：只要目标路径不冲突，按 create/enrich 的默认行为执行；新建本身不等于获得覆盖或修改已有文件的授权。
- 修改已有文件：只允许在 enrich 中进行，且必须逐文件取得明确授权。授权只对当次文件、当次变更有效。
- 新建文件时同名已存在：停止，不覆盖；改为新文件名、另存或请用户处理。按 enrich 原位修改流程确认的目标文件不受此条限制。
- maintain 的 apply 在当前版本不支持；不得以“维护”“整理”为名执行批量迁移。
- `kb-profile.yaml` 不由 Creator 写入：Creator 只读取并提出字段差异建议；创建或修改由 `knowledgebase-setup` 或用户完成。

原位修改流程：

1. 列出目标文件、当前内容与拟议差异、受影响的链接和附件；
2. 备份原文件，或确认用户已有可恢复版本；
3. 取得用户对“该文件、该变更”的明确确认；
4. 只修改确认范围；
5. 报告实际改动和 diff。

无法备份、目标不明确或用户未逐文件确认时，停止写入。质量审查阶段八对当前任务新建草稿的返工，视为 create/enrich 的续作，不构成修改已有笔记的授权。

## 4. 唯一职责与权威文件

每个文件只有一个职责领域。遇到内容重叠时，以对应职责文件的权威定义为准；其他文件只能引用，不得另立一套定义。

| 文件 | 唯一职责 | 不负责 |
| --- | --- | --- |
| `SKILL.md`（本文件） | 入口、触发、边界、文件操作模式与授权、执行顺序、加载规则、冲突调度 | 不定义证据、领域、结构、格式或质量规则 |
| `references/architecture/knowledge-analysis-model.md` | 知识分析：主题、核心问题、模块、关系、边界 | 不判定证据等级，不定义 Claim 类型，不执行研究 |
| `references/architecture/document-structure.md` | 文档结构与内容呈现策略；章节完成标准（§5.5） | 不定义证据分类，不用 E 等级或来源类型作结构维度 |
| `references/standards/domain-standard.md` | 各领域专业判断要求；技术事实核验清单（§4.9） | 不定义领域归属规则，不判定证据等级 |
| `references/standards/evidence-standard.md` | 证据概念唯一权威：Input Role、Source Type、Claim 类型、E0–E3、来源可信度、Claim 级领域归属、Claim-Evidence 对应、证据记录 | 不负责具体研究执行，不判定整篇文档质量状态 |
| `references/workflows/research-workflow.md` | 研究执行：检索、核验、建立 Claim-Evidence 关系、提出初步 E 评估 | 不定义证据分类与等级，不做最终证据判定 |
| `references/workflows/content-production-workflow.md` | 内容生产：把研究结果写成文档；案例分类、标注与使用边界（§4 阶段六） | 不得提高证据等级，不得代替质量审查 |
| `references/workflows/quality-review-workflow.md` | 质量审查：八维检查、严重度判定、E0–E3 最终复核、PASS/CONDITIONAL/FAIL 最终判定 | 不重定义证据、领域、结构或格式标准 |
| `references/standards/format-standard.md` | 格式配置唯一权威：读取 `kb-profile.yaml`、平台判定、Frontmatter/链接/附件策略、通用 Markdown、命名与文件安全 | 不定义证据概念、领域规则、文档结构或质量状态 |
| `references/standards/obsidian-standard.md` | Obsidian 叠加层：仅在 `platform: obsidian` 时细化 Wikilink、YAML、嵌入、标签与正文格式 | 不定义平台选择、通用格式策略、证据概念、领域规则或质量状态 |

冲突处理顺序：

1. 用户明确指令优先。
2. 证据概念冲突：以 `evidence-standard.md` 为准。
3. 领域专业判断冲突：以 `domain-standard.md` 为准。
4. 文档结构冲突：以 `document-structure.md` 为准。
5. 章节完成标准、案例分类、技术事实核验冲突：分别以 `document-structure.md` §5.5、`content-production-workflow.md` §4 阶段六、`domain-standard.md` §4.9 为准。
6. 格式配置、平台选择、Frontmatter/链接/附件策略冲突：以 `format-standard.md` 为准；`platform: obsidian` 时，Obsidian 具体语法以 `obsidian-standard.md` 为准。
7. 质量结果与证据最终等级冲突：以 `quality-review-workflow.md` 为准。
8. 本文件与其他文件冲突：以其他职责文件为准，本文件只负责调度。

## 5. 标准执行流程

每个任务都按下述主链路推进。简单任务可以压缩步骤，但不能跳过事实核验与最终质量审查。

1. **用户输入与格式识别**：接收主题、资料、目标目录与限制条件；读取 `kb-profile.yaml`（如存在）并探测现有约定，按 `format-standard.md` 确定平台、链接风格、Frontmatter、附件策略、笔记目录、`target_dir` 与配置来源。
2. **输入资料识别**：按 `evidence-standard.md` 识别每份资料的 Input Role 与 Source Type，区分事实、观点、线索与缺口。
3. **知识分析**：按 `knowledge-analysis-model.md` 明确研究对象、核心问题、知识模块、关系与边界。
4. **领域识别**：按 `evidence-standard.md` §7 为重要 Claim 确定 Primary Domain / Supporting Domains，再按 `domain-standard.md` 调用对应专业要求。
5. **资料研究与证据核验**：按 `research-workflow.md` 执行检索、核验、Claim-Evidence 建立和初步 E0–E3 评估。
6. **文档结构设计**：按 `document-structure.md` 选择文章骨架与章节职责。
7. **内容生产**：按 `content-production-workflow.md`，使用研究交接包完成写作。
8. **质量审查**：按 `quality-review-workflow.md` 进行八维审查，最终判定 E0–E3 与质量状态。
9. **返工或通过**：未通过时按审查意见返回到对应阶段；通过后进入交付。
10. **格式交付**：按 §3.1 的文件操作模式写入文档；按 `format-standard.md` 与 `content-production-workflow.md` 的交付要求报告；`platform: obsidian` 时再按 `obsidian-standard.md` 检查 Obsidian 语法。

## 6. 按阶段加载文件

| 阶段 | 必读 | 按需加载 | 主要输出 |
| --- | --- | --- | --- |
| 输入资料识别 | `evidence-standard.md` §4 | — | Input Role、Source Type、资料清单 |
| 格式与配置 | `format-standard.md` | `obsidian-standard.md`（仅 `platform: obsidian`） | 平台、链接、Frontmatter、附件、目录与配置来源 |
| 知识分析 | `knowledge-analysis-model.md` | `domain-standard.md`（领域初判） | 知识模块、关系、边界、Claim 候选 |
| 领域识别 | `evidence-standard.md` §7、`domain-standard.md` | — | Claim 级领域归属 |
| 资料研究 | `research-workflow.md`、`evidence-standard.md` | `domain-standard.md` | 研究交接包、初步 E、证据与缺口 |
| 结构设计 | `document-structure.md`（含 §5.5 章节完成标准） | `domain-standard.md` | 章节骨架、职责与完成标准 |
| 内容生产 | `content-production-workflow.md`（含 §4 阶段六案例规范）、`format-standard.md`、研究交接包 | `obsidian-standard.md`（仅 `platform: obsidian`）、`references/examples/`、`assets/templates/` | 知识文档草稿 |
| 质量审查 | `quality-review-workflow.md`（含 §2.8 可复现抽样）、`format-standard.md`、`document-structure.md` §5.5 | `evidence-standard.md`、`domain-standard.md`（含 §4.9 技术事实核验）、`content-production-workflow.md` §4 阶段六（案例）、`obsidian-standard.md`（仅 `platform: obsidian`） | 八维结果、最终 E、质量状态 |
| 交付 | `format-standard.md`、`content-production-workflow.md` §11 | `obsidian-standard.md`（仅 `platform: obsidian`）、`scripts/`（结构检查、内部链接检查） | 成稿、路径与报告 |

## 7. 场景加载规则

- **用户只提供资料、要求仅依据资料**：执行 `research-workflow.md` §8.6，不引入外部事实；仍按 `evidence-standard.md` 记录限制与不确定性。
- **简单概念整理、资料充分**：可使用 Level 1 研究与简化结构，但重要事实仍需核验。
- **默认任务**：使用 Level 2 研究；不得因某个问题困难而自动升级到 Level 3。
- **用户明确要求深入研究**：才使用 Level 3，并按 `research-workflow.md` 控制范围。
- **多领域主题**：不得只给文档贴一个领域标签，必须为重要 Claim 分别确定领域并调用相应规范。
- **时效性内容**（法律、政策、软件版本、价格等）：按 `research-workflow.md` §8.4 核验当前有效状态。
- **存在 `kb-profile.yaml`**：先读取并校验，按 `format-standard.md` 解析平台、链接、Frontmatter、附件与目录；profile 与现有约定冲突时，以现有约定为准并报告。
- **没有 `kb-profile.yaml`**：探测现有笔记并独立核验目录，目录可观察性按 `format-standard.md` §5.1，不因无 profile 或无匹配文件认定没有分类；存在 `.obsidian/` 或稳定使用 Obsidian 语法时按 `obsidian` 处理，否则按 `plain` 处理，并记录配置来源为 `detected` 或 `default`。
- **`structure.preset: domain`**：按 `format-standard.md` §5.1 独立核验目录，基于主要用途选择已有一层或两层分类；不按专业领域名机械路由。根目录方案仍需本次目标确认，明确完整路径即已确认；主题请求先展示拟写路径。分类缺失或冲突时询问，不创建或迁移分类；不跨 Skill 读取 Setup 分类资产。
- **经验、赏析与表达**：证据按 `evidence-standard.md` §3.5、§4.3.1、§6.9；方法适配按 `domain-standard.md` §11.5–§11.7；分析与结构使用既有九形态的变体。生产与审查分别按各工作流执行，不因主观自动降级。按需读取 `references/examples/reflection-example.md`、`appreciation-example.md` 或 `expression-example.md`。
- **`platform: obsidian`**：加载 `obsidian-standard.md` 检查 Obsidian 具体语法；内部链接、Frontmatter 与附件仍按解析出的配置执行。
- **`platform: plain`**：不加载 `obsidian-standard.md`；内部链接使用 Markdown 相对路径，不使用 Wikilink、嵌入、块引用或 Callout；`frontmatter: none` 时不写 YAML。
- **`platform: other`**：先探测现有工具与笔记约定；无法确认时按 `plain` 的保守规则生成；仍为 `other` 时不使用 Wikilink 或 `![[...]]`，并在报告中说明能力未确认。

## 8. 关键概念摘要（不重定义）

以下概念只作导航，完整定义以对应权威文件为准：

- **格式配置（Format Profile）**：由 `kb-profile.yaml`、现有约定和默认值解析；记录来源、平台、链接风格、Frontmatter、附件策略与目录。profile 与现有约定冲突时，以现有约定为准。见 `format-standard.md` §5。
- **Input Role（4 类）**：研究对象、指定参考资料、补充资料、待核实线索。只描述材料用途，不等于来源类型，不参与 E0–E3。见 `evidence-standard.md` §4.1。
- **Source Type（3 类）**：原始资料、二手资料、辅助资料。描述材料本身性质，与用户是否提供无关。见 `evidence-standard.md` §4.3。
- **Claim 类型（6 类）**：事实、理论观点、解释性结论、分析推断、争议性判断、未证实信息。见 `evidence-standard.md` §2–3。
- **E0–E3**：只用于单个 Claim 的证据支持等级，不用于 Source 评级，不作为章节或标签。Research 给出初步评估，`quality-review-workflow.md` 最终判定。见 `evidence-standard.md` §6、§14。
- **Claim 级领域归属**：以 Claim 为单位确定 Primary Domain / Supporting Domains，不以文档主题替代。见 `evidence-standard.md` §7。
- **章节完成标准**：按章节类型判断是否完成了解释任务，不是固定章节清单或模板。见 `document-structure.md` §5.5。
- **案例类型（4 类）**：真实案例、简化真实案例、假设示例、思想类比。类型只描述真实性与表达用途，不等于证据等级。见 `content-production-workflow.md` §4 阶段六。
- **技术事实核验**：API、方法签名、访问修饰符、版本行为、配置、命令、限制、性能数据与代码验证状态。未核实须标注，不得写成确定结论。见 `domain-standard.md` §4.9。
- **三类标记不可混用**：E0–E3（证据等级）、Critical/Major/Minor/Cosmetic（问题严重度）、PASS/CONDITIONAL/FAIL（交付状态）。后两者由 `quality-review-workflow.md` 定义。

## 9. 研究深度摘要

研究深度分为 Level 1 基础核实、Level 2 定向补充、Level 3 深度研究，默认 Level 2。具体适用场景、执行要求和升级规则以 `research-workflow.md` 为准，本文件不重复。

## 10. 交付要求

完成文档后，至少报告：

- 本次文件操作模式（create / enrich / review / maintain）；
- 新建文档的实际路径，或实际修改的已有文件路径；
- 本次新建、修改、移动或删除了哪些文件；已有文件是否发生变化；
- 格式配置来源（profile / detected / default / mixed）、实际输出目录（`target_dir`）与实际平台、链接风格、Frontmatter、附件策略；
- 文档主题与对应的 Claim 级领域概况；
- 是否进行外部研究及研究范围；
- 关联了哪些真实存在的笔记；
- 是否纠正了用户输入资料中的错误或过时信息；
- 尚存的证据缺口、争议或限制；
- `quality-review-workflow.md` 给出的最终质量状态。

交付前自检：

- 重要 Claim 有明确依据，或已标注不确定性；
- 没有虚构来源、数据、案例或内部链接；
- 结构与知识目标匹配，而非模板填充；
- 每个核心章节达到 `document-structure.md` §5.5 的完成标志；
- 案例类型、来源或假设声明符合 `content-production-workflow.md` §4 阶段六；
- 技术事实的版本、环境与验证状态符合 `domain-standard.md` §4.9；
- 格式配置与平台规则一致：`plain` 或 `other` 不使用 Wikilink、嵌入、块引用或 Callout；`frontmatter: none` 不写 YAML；内部链接风格与解析结果一致；
- 输出目录符合 `target_dir` 路由结果；`preset: domain` 未静默写入 `notes_dir` 根目录；
- Claim、来源类型与 E 等级未被混用；
- 用户文件与已有笔记未被擅自修改；
- 已通过质量审查，而非仅完成生产自检；
- 已尝试运行 `scripts/` 下的结构检查与内部链接检查；脚本是可选增强。若本机没有 Python 或脚本无法运行，记录“未执行”，不阻断交付；若已运行，ERROR 已处理，WARNING 已确认并记录。

## 11. 资源调用规则

`references/examples/`、`assets/templates/` 与 `scripts/` 是辅助资源，不定义规范。与核心职责文件冲突时，按 §4 的职责与冲突顺序处理。

- **格式配置**：写作前读取 `format-standard.md`，记录平台、链接、Frontmatter、附件策略与来源；只有 `platform: obsidian` 时才加载 `obsidian-standard.md`。
- **参考示例**：需要判断章节取舍、比较不同知识形态的写法，或查看 Claim 表达、引用与不确定性处理方式时，读取 `references/examples/` 中对应示例。示例展示的是一种可行写法，不是唯一结构，也不构成新的规则来源。
- **选择模板**：结构设计完成后，按主知识形态选用 `assets/templates/` 中对应模板作为骨架。模板只提供章节提示，可按知识需要增删；章节是否完成按 `document-structure.md` §5.5 判断，不按模板是否填满判断；不得把模板提示文字写入成稿，也不得用模板替代结构判断。
- **Markdown 结构检查**：内容生产完成、提交质量审查前，在本 Skill 目录下尝试运行 `python scripts/validate_markdown.py <文件或目录>`。检查项包括空文件、编码、Frontmatter 未闭合/重复键/制表符、标题层级、多个 H1、空标题、空章节、占位符、模板注释残留、代码块未闭合或缺少语言、表格列数。ERROR 必须修复；WARNING 需人工确认并在交付报告中说明。脚本是可选增强，Python 不可用或脚本无法运行时记录“未执行”，不阻断交付。
- **内部链接检查**：交付前或批量整理知识库后，在本 Skill 目录下尝试运行 `python scripts/check_internal_links.py <知识库根目录>`。检查 Wikilink、Markdown 相对路径链接与 Markdown 图片引用；无法解析的 Wikilink 默认记为 WARNING，因为目标笔记可能尚未创建；相对路径链接或图片缺失记为 ERROR。传入子目录时扫描与索引范围缩小，指向目录外笔记或附件的链接可能被报为缺失，需要完整解析时传知识库根目录。Python 不可用或脚本无法运行时记录“未执行”，不阻断交付。
- **脚本失败的边界**：脚本只做机械检查，不判断知识正确性、证据充分性或链接语义。脚本通过不等于质量审查通过，PASS/CONDITIONAL/FAIL 仍只由 `quality-review-workflow.md` 判定。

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

---

**总原则：先识别输入，再分析知识；先核验证据，再形成结论；先保护原始文件，再按 §3.1 写入文档；最终质量以质量审查为准。**
