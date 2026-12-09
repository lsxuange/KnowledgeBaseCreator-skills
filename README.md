# Knowledge Base Skills

一套面向多知识领域的 Agent Skills，用来建立、生产和长期维护一个可追溯、可移植、可审查的 Markdown 知识库。

它不要求用户是程序员，也不要求先安装 Obsidian。生活常识、法律规则、历史阅读、心理学学习、科学科普、商业观察，都可以用同一套流程整理。

> 第一次使用？直接看 [QUICKSTART.md](QUICKSTART.md)，三步跑通。新默认成品见 [根目录七类示例库](examples/seven-category-kb/START-HERE.md)；旧 `notes/` 布局见 [兼容示例库](examples/sample-kb/)。

## 适合谁

- 第一次用 Agent 建知识库，不知道目录怎么放的人；
- 已经有一批 Markdown 笔记，但结构、链接和元数据不统一的人；
- 想把手头资料整理成独立知识文档，而不是继续堆积剪藏的人；
- 需要区分事实、观点、推测和来源，不希望 Agent 编造内容的人；
- 希望知识库能被长期维护、迁移和审查的人。

## 两个 Skill

| Skill | 负责什么 | 不负责什么 |
| --- | --- | --- |
| `knowledgebase-setup` | 建库、接管已有笔记、目录与链接约定、可选的 `kb-profile.yaml` | 研究、写作、质量审查、内容维护 |
| `knowledgebase-creator` | 知识分析、资料研究、文档写作、证据记录、质量审查 | 建库、批量迁移、覆盖原始笔记 |

两个 Skill 可以独立安装，也可以组合使用。组合使用时，唯一的数据契约是知识库根目录的 `kb-profile.yaml`；它们不互相调用，也不共享代码。

## 快速开始

> 只想跑通流程？[QUICKSTART.md](QUICKSTART.md) 是压缩版；本节保留完整说明。

### 1. 安装

1. 获取仓库：`git clone https://github.com/lsxuange/KnowledgeBaseCreator_skills.git`，或下载 ZIP 后解压，进入解压目录下的 `skills/`。
2. 把两个 Skill 目录复制到运行时的 skills 目录。以 Claude Code 为例：

```text
~/.claude/skills/knowledgebase-setup/
~/.claude/skills/knowledgebase-creator/
```

也可以放在项目内：

```text
项目/.claude/skills/knowledgebase-setup/
项目/.claude/skills/knowledgebase-creator/
```

目录名必须与各自 `SKILL.md` 中的 `name` 一致。

3. 安装后验证：启动 Claude Code，确认 `knowledgebase-setup` 与 `knowledgebase-creator` 可被发现并触发，例如输入建库或写作请求，检查 Agent 是否加载对应 Skill。

### 2. 建库

在一个空目录或已有笔记目录中打开 Agent，先说：

```text
用 knowledgebase-setup 帮我建一个生活知识库，主要记录做饭、家庭健康、旅行和日常理财。
使用中文和 Obsidian。先给我目录方案和配置，不要直接写文件。
```

Agent 会先探测、提问，首次新建完整展示根目录七大类及实用技能五子类，再逐项确认分类和辅助项。你可以增删改或选其他方案，也可同次确认已经逐项展示的全清单；确认前零写入。已有库沿用现状，不补分类、不自动迁移。

### 默认七大类与三维独立

根目录分类是 `1-实用技能`、`2-制度与规则`、`3-科学与自然`、`4-历史与社会`、`5-价值与思辨`、`6-日常经验`、`7-审美与表达`。实用技能下设 `1.1-IT与软件工程`、`1.2-生活操作`、`1.3-办公工具`、`1.4-其他职业`、`1.5-AI与大模型应用`。其他职业仅承接有明确职业与任务的实践，不作杂项兜底。完整边界的唯一权威是 [结构预设](skills/knowledgebase-setup/references/structure-presets.md)。

分类按文档主要用途选择；每条Claim（待核验的具体论述）的专业要求、文章组织方式分别判断。支持经验复盘、作品赏析与有限表达对照，纯日记和纯原创诗歌故事不在Creator职责内。个人经验不自动降级，E0–E3证据支持等级不评价美丑或价值立场正确性。

新根目录方案显式写 `preset: domain` 与 `notes_dir: .`。附件、收件箱、起始页和profile分别确认，不作为第八类。四种preset、六项最小字段与schema_version 1保持，缺失notes_dir的默认值仍为notes；传统YAML示例保留standard/notes以验证兼容。

### 3. 写第一篇

建库完成后，对 Agent 说：

```text
用 knowledgebase-creator 帮我写一篇“家庭常备药如何分类存放”。
先说明需要哪些资料；不要编造来源，不确定的地方要标注。
```

### 4. 持续使用

- 临时记录放进收件箱；
- 定期整理成独立笔记；
- 需要补充时，让 Creator 读取原笔记并生成新文档；
- 需要检查时，让 Creator 做结构、证据和链接检查。

## 使用示例

| 场景 | 可以这样对 Agent 说 |
| --- | --- |
| 生活知识 | “帮我整理一篇冰箱食物分区存放的说明，面向普通家庭，标注保存条件。” |
| 法律常识 | “帮我写租房押金退还的常见争议，区分法条、司法解释和实务观点，说明适用地域与时间。” |
| 历史阅读 | “帮我整理宋代城市夜生活的阅读笔记，区分史料、后世研究和推测。” |
| 心理学 | “帮我写拖延行为的常见心理机制，区分实验研究、理论解释和流行说法。” |
| 接管旧笔记 | “这个目录里已经有我的笔记，请先只读检查目录、链接和 Frontmatter，不要移动或改写。” |
| 维护检查 | “检查这篇笔记的结构和证据问题，先给问题清单，不要直接改写。” |

## 工作方式

```text
空目录 / 已有笔记
        │
        ▼
knowledgebase-setup
  探测 → 提问 → 方案 → 逐项确认 → 创建骨架
        │
        ▼
目录 + START-HERE.md + kb-profile.yaml（可选）
        │
        ▼
knowledgebase-creator
  输入识别 → 知识分析 → 研究核验 → 结构设计
        │
        ▼
独立知识文档 + 证据记录 + 质量审查
        │
        ▼
持续丰富与维护
```

Setup 只建立结构和约定；Creator 才生产知识内容。两者分开，是为了让建库保持轻量，也让 Creator 能独立用于已有知识库。

## Profile 解析与目录路由

`kb-profile.yaml` 是可选配置，不是强制规则。Creator 读取时按维度判断优先级：

| 维度 | 优先级（从高到低） |
| --- | --- |
| 平台 | 用户指令 → `.obsidian/` 或稳定 Obsidian 语法 → profile → 默认 |
| 链接、Frontmatter、附件 | 用户指令 → 至少三篇同类笔记的稳定约定 → profile → 默认 |

标签策略是例外：`conventions.tags: none` 时不添加 tags；现有笔记与该设置冲突时报告并等待用户裁决。详见 [format-standard.md](skills/knowledgebase-creator/references/standards/format-standard.md) §7.8 与 §10.3。

解析与降级规则：

- 最小字段共六项：`schema_version` 与 5 项配置字段（`kb.name`、`kb.language`、`format.platform`、`format.link_style`、`structure.preset`）；缺失的可选字段使用默认值。
- `schema_version` 缺失时按 `1` 解释并警告；非整数或小于 `1` 时 profile 不生效；更高版本降级运行。
- 无效组合回退而不失败，例如 `plain + wikilink` 改为 Markdown 链接、附件改用相对路径；`platform: other` 在 v1 中按保守规则处理，不直接生成 Wikilink。
- 没有 profile、YAML 无法解析或 profile 不可读时，Creator 探测现有笔记约定，不自动创建或修改 profile。

输出目录：

- `target_dir` 是本次实际输出目录，默认取 `structure.notes_dir` 或用户指定目录。
- `structure.preset: domain` 时，按文档主要用途选择已存在的一层或两层分类，不按Claim专业领域名机械匹配；分类缺失、父子歧义或候选不唯一时询问，不自动创建、迁移或退回根目录。附件与收件箱不是分类。
- 根目录方案当次仍需目标确认；本次明确完整路径已确认，不重复询问；只有主题时先展示拟写完整路径取得确认。建库骨架获批不等于永久授权所有输出。
- `structure.preset` 缺失或非法时按 `custom` 处理，不阻塞写作。

质量审查开始时冻结第二阶段解析出的格式记录，后续检查不再重新探测平台或改写格式结论。字段与组合的完整定义见 [spec/kb-profile.md](spec/kb-profile.md)，运行时细节见 [format-standard.md](skills/knowledgebase-creator/references/standards/format-standard.md)。

## 安装细节

### 独立安装

每个 Skill 都是自包含目录：

```text
knowledgebase-setup/
├── SKILL.md
├── references/
└── assets/

knowledgebase-creator/
├── SKILL.md
├── references/
├── assets/
└── scripts/
```

不依赖仓库根目录的 `spec/`、`docs/` 或 `tests/`，也不要求另一个 Skill 先安装。

### 发布压缩包

发布时每个 Skill 单独打包，zip 内直接放 `SKILL.md`、`references/`、`assets/`、`scripts/`，不要再套一层 `skills/`。详细规则见 [spec/packaging.md](spec/packaging.md)。

### 组合安装

分别复制两个目录即可。Setup 写入的 `kb-profile.yaml` 位于知识库根目录，不是 Skill 目录；卸载 Skill 不会删除知识库。

## 目录与文件说明

```text
KnowledgeBaseCreator/
├── skills/
│   ├── knowledgebase-setup/          建库与配置（运行时）
│   └── knowledgebase-creator/        知识生产与审查（运行时）
├── spec/                             跨 Skill 契约与打包规则（不随 Skill 安装）
├── examples/                         示例知识库（不随 Skill 安装）
├── QUICKSTART.md
├── README.md
├── LICENSE
├── CHANGELOG.md
└── .gitignore
```

### Setup 文件

| 文件 | 作用 |
| --- | --- |
| [skills/knowledgebase-setup/SKILL.md](skills/knowledgebase-setup/SKILL.md) | 入口：用途、触发、边界、流程、配置契约与交接 |
| [references/setup-workflow.md](skills/knowledgebase-setup/references/setup-workflow.md) | 建库/接管的具体步骤、探测、逐项确认、路径安全、失败处理与示例 |
| [references/structure-presets.md](skills/knowledgebase-setup/references/structure-presets.md) | `minimal`、`standard`、`domain`、`custom` 四种结构及接管映射 |
| [assets/START-HERE.md](skills/knowledgebase-setup/assets/START-HERE.md) | 复制到知识库根目录的起始说明，面向普通使用者 |
| [assets/kb-profile.example.yaml](skills/knowledgebase-setup/assets/kb-profile.example.yaml) | 配置文件示例与字段注释 |

### Creator 文件

| 文件 | 作用 |
| --- | --- |
| [skills/knowledgebase-creator/SKILL.md](skills/knowledgebase-creator/SKILL.md) | 入口：职责、执行顺序、加载规则、冲突处理与交付要求 |
| [references/architecture/knowledge-analysis-model.md](skills/knowledgebase-creator/references/architecture/knowledge-analysis-model.md) | 主题、核心问题、知识模块、关系与边界 |
| [references/architecture/document-structure.md](skills/knowledgebase-creator/references/architecture/document-structure.md) | 九类知识形态与章节结构设计 |
| [references/standards/evidence-standard.md](skills/knowledgebase-creator/references/standards/evidence-standard.md) | Input Role、Source Type、Claim 类型、E0–E3、领域归属与证据记录 |
| [references/standards/domain-standard.md](skills/knowledgebase-creator/references/standards/domain-standard.md) | 基础领域专业要求及社会分析、职业实践、设备安全、艺术表达和复盘的方法补足，不与目录等同 |
| [references/standards/format-standard.md](skills/knowledgebase-creator/references/standards/format-standard.md) | 格式配置唯一权威：读取 `kb-profile.yaml`、平台判定、Frontmatter/链接/附件策略与命名安全 |
| [references/standards/obsidian-standard.md](skills/knowledgebase-creator/references/standards/obsidian-standard.md) | Obsidian 叠加层：仅在 `platform: obsidian` 时细化 Wikilink、YAML 平台行为、嵌入、Obsidian 标签语法与正文格式 |
| [references/workflows/research-workflow.md](skills/knowledgebase-creator/references/workflows/research-workflow.md) | 检索、核验、Claim-Evidence 关系与初步 E 评估 |
| [references/workflows/content-production-workflow.md](skills/knowledgebase-creator/references/workflows/content-production-workflow.md) | 把研究结果写成文档 |
| [references/workflows/quality-review-workflow.md](skills/knowledgebase-creator/references/workflows/quality-review-workflow.md) | 八维审查、严重度判定、最终 E 等级与 PASS/CONDITIONAL/FAIL |
| [references/examples/](skills/knowledgebase-creator/references/examples/) | 概念、机制、比较、实践、技术及复盘/赏析/表达精选示例；不重复打包整个示例库 |
| [assets/templates/](skills/knowledgebase-creator/assets/templates/) | 四类文档骨架 |
| [scripts/validate_markdown.py](skills/knowledgebase-creator/scripts/validate_markdown.py) | Markdown 结构机械检查，含空章节、代码块缺语言与模板注释残留（可选，需 Python 3.7+，Python 标准库） |
| [scripts/check_internal_links.py](skills/knowledgebase-creator/scripts/check_internal_links.py) | Wikilink、相对路径链接与 Markdown 图片引用检查（可选，需 Python 3.7+，Python 标准库） |

### 仓库级文件

| 文件 | 作用 |
| --- | --- |
| [spec/kb-profile.md](spec/kb-profile.md) | `kb-profile` 契约 v1：字段、优先级、写入与版本策略 |
| [spec/compatibility.md](spec/compatibility.md) | 向后兼容与升级规则 |
| [spec/packaging.md](spec/packaging.md) | 运行时单元、自包含、安装与验收规则 |
| [spec/kb-profile.example.yaml](spec/kb-profile.example.yaml) | 契约级完整示例 |
| [QUICKSTART.md](QUICKSTART.md) | 三步上手：安装、建库、写第一篇，含最小可用配置 |
| [examples/README.md](examples/README.md) | 示例知识库说明：如何查看、复制与自检 |
| [examples/sample-kb/](examples/sample-kb/) | 旧布局成品示例（Obsidian双链、standard/notes），继续验证兼容 |
| [examples/seven-category-kb/](examples/seven-category-kb/START-HERE.md) | 根目录七类新默认，12场景、六边界、合成输入与来源记录 |
| [examples/acceptance/](examples/acceptance/) | 自动检查结果与八项独立会话材料分开记录 |
| [LICENSE](LICENSE) | MIT 许可证 |
| [CHANGELOG.md](CHANGELOG.md) | 版本变更记录 |
| [tests/](tests/) | 单元测试与端到端冒烟（仓库级，不随 Skill 安装） |
| [.github/workflows/tests.yml](.github/workflows/tests.yml) | CI：语法检查与测试（Ubuntu 3.9/3.13、Windows 3.13） |

这些仓库级文件服务于维护者、测试与发布，不属于任何 Skill 的运行时。

## 如何修改

### 修改默认目录结构

编辑 `skills/knowledgebase-setup/references/structure-presets.md`，同步更新 `assets/kb-profile.example.yaml` 中的 `notes_dir`、`attachment_dir` 与 `preset` 说明。不要只改文档而不改示例，否则用户会看到两套说法。

### 修改起始页

编辑 `skills/knowledgebase-setup/assets/START-HERE.md`。它是复制到用户知识库的说明，不是机器配置；修改后应保持：

- 只有一个一级标题；
- 不包含模板占位符；
- 不引用知识库中不存在的笔记；
- 不把某一种目录结构写成唯一正确做法。

### 维护示例知识库

示例库位于 `examples/sample-kb/`（旧布局）与 `examples/seven-category-kb/`（新默认），均不随 Skill 安装，也不得被 Skill 反向引用。新库含12场景与六边界，材料性质和核验限制见各篇与附件；独立会话未执行项见 [验收材料](examples/acceptance/seven-category-sessions.md)。

- 仅对旧示例 `examples/sample-kb/`：`START-HERE.md` 必须与 `skills/knowledgebase-setup/assets/START-HERE.md` 逐字一致，`kb-profile.yaml` 的共享字段值必须与两份示例配置一致；
- 新示例 `examples/seven-category-kb/` 保留自身的 `START-HERE.md` 场景索引及配置：`schema_version: 1`、`format.platform: plain`、`format.link_style: markdown`、`structure.preset: domain`、`structure.notes_dir: .`；不套用旧示例的一致性约束；
- 修改 README 的建库或写作 prompt 时，同步修改 `QUICKSTART.md`；
- 提交前运行：

```bash
python skills/knowledgebase-creator/scripts/validate_markdown.py examples/sample-kb --strict
python skills/knowledgebase-creator/scripts/check_internal_links.py examples/sample-kb --strict
python skills/knowledgebase-creator/scripts/validate_markdown.py examples/seven-category-kb --strict
python skills/knowledgebase-creator/scripts/check_internal_links.py examples/seven-category-kb --strict
python -m unittest discover -s tests -t . -v
```

### 增加领域规范

1. 在 `skills/knowledgebase-creator/references/standards/domain-standard.md` 增加领域章节，写明领域特征、分析维度、资料要求、时效性与常见错误；
2. 在 `evidence-standard.md` 的领域归属与证据适配部分补充该领域的证据要求；
3. 在 `references/examples/` 增加至少一个面向其他领域的写作示例；
4. 不要只在 README 中声称支持某领域，却没有任何规则或示例。

当前已有技术、法律、历史、科学、哲学、日常生活六个基础领域章节，并按论述需要补足社会分析、职业实践、组织制度、设备安全、艺术文学与表达及经验复盘的方法要求；它们不是七类目录的专业枚举，也不承诺覆盖全职业。心理学、医学、商业等领域的独立专门规范仍未建立，使用通用流程时需按实际问题补资料，不应假装已有完整专业标准。

### 增加文档模板

1. 在 `skills/knowledgebase-creator/assets/templates/` 新增模板；
2. 模板可以自带最小 Frontmatter 作为占位，但模板注释必须说明：`frontmatter: none` 时删除 YAML 后再交付，`minimal` 或 `extended` 时按知识库字段约定调整；
3. 在 `document-structure.md` §3 的知识形态与模板映射表中登记；没有专用模板时登记为“无专用模板”并说明采用的骨架；
4. 模板只提供章节提示，不把提示文字写入成稿；
5. 不要为每个细分主题各建一个模板。

### 修改配置字段

修改字段属于契约变更：

1. 更新 `spec/kb-profile.md`；
2. 更新两个示例 YAML；
3. 在 `spec/compatibility.md` 说明是否向后兼容；
4. 破坏性变更升级 `schema_version`；
5. 更新 `CHANGELOG.md`。

### 修改脚本

脚本只使用 Python 标准库，且是可选增强（需 Python 3.7+）。修改后至少运行：

```bash
python skills/knowledgebase-creator/scripts/validate_markdown.py skills/
python skills/knowledgebase-creator/scripts/check_internal_links.py skills/
python -m unittest discover -s tests -t . -v
```

脚本通过只代表机械检查通过，不代表内容质量通过。自动化测试位于仓库级 `tests/`，只用 Python 标准库，不随 Skill 安装；CI 在 Ubuntu 3.9/3.13 与 Windows 3.13 上运行语法检查与测试。

### 修改语言

当前文档以中文为主，但知识库本身可以使用任何语言：

- 保留 `SKILL.md` 的 `name` 不变；
- 通过 `kb.language` 记录知识库主要语言；
- 文件夹与文件名可以使用用户熟悉的语言；
- 翻译文档时，不要改变规则含义，也不要引入第二套定义。

## 兼容性

- **Obsidian**：支持 Wikilink、Frontmatter、附件嵌入；不创建 `.obsidian/`。
- **普通 Markdown**：使用 `platform: plain`、`link_style: markdown`，不依赖 Obsidian 特有语法。
- **其他工具**：只要能把 Markdown 文件放在目录中即可；`platform: other` 表示不假设特定能力，不直接使用 Wikilink 或 Obsidian 专属语法，链接与附件使用 Markdown 相对路径。
- **没有 `kb-profile.yaml`**：Creator 会根据现有笔记探测约定；配置文件是可选的。
- **没有 Python**：脚本不运行，Agent 仍可人工检查结构和链接。
- **跨平台**：路径与文件名避免 Windows 非法字符；文档使用 UTF-8。

## 维护与升级

### 新增领域

重新运行 Setup 的接管模式，让它读取现有结构和 profile，只提出新增目录。不要移动旧笔记。

### 丰富内容

用 Creator 读取原笔记或新资料，生成独立文档。默认保留原始笔记；需要改写时先展示变更。

### 检查结构

- 用 `validate_markdown.py` 检查空文件、编码、Frontmatter、标题层级、空标题、空章节、占位符、模板注释残留、代码块闭合与语言标注、表格列数；
- 用 `check_internal_links.py` 检查 Wikilink、相对路径与 Markdown 图片引用；脚本应以知识库根目录为参数，传入子目录时扫描范围缩小，目录外链接可能被报为缺失；
- 脚本无法解析的 Wikilink 记为警告，因为目标笔记可能尚未创建。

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

### 升级 Skill

替换 Skill 目录即可，知识库与 `kb-profile.yaml` 保留。升级前阅读 [CHANGELOG.md](CHANGELOG.md) 与 [spec/compatibility.md](spec/compatibility.md)；更高 `schema_version` 的配置应降级运行，不因版本更高而失败。

### 备份

建议使用 Git 或定期备份整个知识库。Setup 不会自动初始化 Git，也不会替你提交。

## 设计原则

- Markdown 为基础，Obsidian 优先但不绑定；
- 通用方法论与领域专业规范分离；
- 默认只读，修改已有文档前必须展示变更并取得明确授权；
- 保留 Claim-Evidence 证据体系、研究流程、质量审查和文件安全机制；
- 不默认用户是程序员或研究者；
- 领域中立，不把技术示例当作所有领域的默认表达；
- 不为功能数量过度拆分文件、模板或脚本；
- 两个 Skill 独立安装，只用 `kb-profile.yaml` 做数据契约。

## 当前状态与限制

当前版本为开发中的 `0.3.2`：

| 能力 | 状态 |
| --- | --- |
| Setup 建库、接管、结构预设、起始页 | 可用 |
| `kb-profile.yaml` 写入与示例 | 可用 |
| 新手引导（`QUICKSTART.md` + 示例知识库） | 旧notes布局与根目录七类并存；两库均纳入strict结构与链接回归 |
| Creator 知识生产、证据记录、质量审查 | 可用 |
| Creator 读取 `kb-profile.yaml` | 可用；校验最小字段、按维度应用优先级、无效组合回退；无 profile 时探测现有约定 |
| `domain` 目录路由与 `target_dir` | 可用；按用途选已有一/两层分类，缺失或歧义时确认；当次完整路径不重复询问，主题请求仍先确认路径 |
| 纯 Markdown 交付（`platform: plain`） | 可用；不使用 Wikilink 或 Obsidian 专属语法 |
| 跨领域示例 | 可用；示例覆盖心理、生活、法律、历史、技术主题 |
| Claude Code 安装与触发 | 已实测（2026-12-05，Windows，v2.1.337，Opus 5.5） |
| 结构维护（批量重命名、孤立笔记、链接修复） | 后续版本 |
| 心理学等专门领域规范 | 通用流程可用；专门规则后续补充 |
| 自动化测试（单元 + 端到端冒烟） | 可用；`tests/` 覆盖脚本边界、CLI 契约、kb-profile 示例一致性与“建库 → 写文档”的资产冒烟 |
| 插件清单 | 后续版本 |

已知限制：

- 手工验收记录（2026-12-05）：Windows；Claude Code v2.1.337（Opus 5.5）；空工作区拉取 Skill、创建知识库并完成两篇知识文档；基础流程可用。该记录不附运行日志。仓库内已有不依赖 LLM 的自动冒烟测试，但它只验证资产与脚本契约，不替代真实 Agent 会话验收。
- 本轮七类重构自动回归为145项通过；两个Skill、两种布局示例库及全仓均通过strict结构与链接检查。独立会话验收已归档 A01–A04 的部分检查点，A05–A08、完整过程及原生安装、自动发现与自动触发仍未执行；不能用资产测试替代。输入、阻碍与逐项状态见 [会话验收材料](examples/acceptance/seven-category-sessions.md)。S08历史例的专业来源缺口、教学设备与作品的假设属性见 [来源核验记录](examples/seven-category-kb/attachments/来源核验记录.md)。
- 插件清单尚未建立；心理学等专门领域规范尚未单独成章。自动测试不验证 Creator 的推理、证据判断与写作质量。

## 常见问题

**必须使用 Obsidian 吗？**

不必须。普通 Markdown 编辑器也能读写；Obsidian 只是提供双链、标签和图谱等便利。

**必须安装 Python 吗？**

不必须。两个脚本是可选增强；没有 Python 时，Agent 仍可人工检查。

**它会覆盖我的笔记吗？**

Setup 不移动、不重命名、不覆盖已有笔记。Creator 默认创建新文档；修改已有文档前应展示变更并取得确认。

**可以同时记录生活、法律、历史、心理吗？**

可以。选择 `domain` 预设，或使用 `standard` 加标签与链接。领域文件夹只用于稳定分区，不用于证据等级或来源分类。

**我是小白，能直接用吗？**

可以。按“快速开始”三步走：安装、建库、写第一篇；想更快，先看 [QUICKSTART.md](QUICKSTART.md)。Setup 会用普通语言解释选项，不需要先学 Markdown 或目录设计。

**数据会上传到云端吗？**

知识库保存在本地 Markdown 文件中。Creator 在做资料研究时可能访问外部来源；是否联网、访问哪些来源，应在任务中明确。

**如何卸载？**

删除对应的 Skill 目录即可。知识库和 `kb-profile.yaml` 不会被删除。

**如何更新？**

用新版本替换 Skill 目录，保留知识库。阅读 `CHANGELOG.md` 和兼容性说明；配置版本更高时应降级运行，不阻塞使用。

## 贡献

欢迎提交问题、示例和改进建议。贡献时请保持：

- 两个 Skill 自包含，不引用仓库级 `spec/`、`docs/`、`tests/`；
- 示例覆盖多个知识领域，不把技术场景当作默认；
- 重要规则只有一个权威文件，其他文件引用而不重复定义；
- 修改后运行结构和链接检查；
- 不提交真实个人隐私、账号凭证或未授权资料。

## 许可证

代码与文档统一采用 [MIT License](LICENSE)。

---

**总原则：先识别输入，再分析知识；先核验证据，再形成结论；先保护原始文件，再创建独立文档；建库与写作分离，领域中立，文件安全。**
