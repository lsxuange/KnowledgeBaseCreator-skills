# Changelog

## 0.3.2 - 未发布

七大类默认方案与内容适配：

- 首次新建完整展示根目录七类及实用技能五子类，分类与辅助项逐项可见、确认后创建；可修改、精简或换方案。旧库沿用现状，不补分类、不迁移。结构与边界权威集中在Setup `structure-presets.md`，其他职业不是杂项兜底。
- 保持schema_version 1、四preset与六项最小字段；新方案为domain加显式notes_dir `.`，缺失字段默认仍notes。两份传统YAML示例保留standard/notes并加兼容注释。Creator按用途选已有一/两层分类；缺失、父子歧义和多候选询问，辅助目录不作分类；本次完整路径已确认则不重复问，主题请求仍需路径确认。
- 分类存放、Claim专业领域、文章组织三维独立；沿用九知识形态、六Claim类别和四案例类型。补充体验自述/原因解释/泛化、作品细节/解读/意图/评价及表达对照的规则，E0–E3不评价美丑或价值立场，个人经验不自动降级，纯日记与纯原创保持边界。两Skill继续自包含。
- 新增 `examples/seven-category-kb`：12个完整场景、可读合成输入与CSV、来源核验、六边界及版本/失效/冲突变体；保留 `examples/sample-kb` 原树，仅纠正番茄工作法Claim与经验表述并同步起始页。设备型号与作品明确教学假设；历史例限于已读辅助来源，专业史料缺口没有伪装成已解决。
- Creator新增复盘、赏析、表达三个精选运行时示例；同步README、QUICKSTART、Setup START-HERE、示例入口与打包说明。新增中文编号根分类、两层目录、跨类链接、附件、profile与场景一致性测试。
- 自动检查与真实独立会话验收分开记录于 `examples/acceptance/`；2026-12-07补记能力预检与本地CLI版本核查，当前验收上下文不提供独立任务启动能力，未启动外部模型调用，八项仍为NOT_RUN，逐项保留输入与阻碍。显式加载Skill的独立任务验收与原生安装、自动发现、自动触发分开，后者本轮未执行。资产测试不能代表模型行为通过，未进行真实Excel、设备操作或模型调用。

质量审查抽样、校验脚本与示例结构增强：

- `quality-review-workflow.md` 新增 §2.8 可复现抽样：按实质 `##` 章节抽样复核 Claim Type、Primary Domain、Source Type、证据对应与最终 E；技术事实按 `domain-standard.md` §4.9 至少 3 条，案例与示例 100% 核对类型标签、来源或假设声明、知识点对应与适用边界；记录章节、对象、位置和结果。阶段三、阶段五与 §7 报告模板补充抽样步骤和 `Sampling Record`；§4.2 补充 P3 不作为完整性缺口。
- Creator `SKILL.md` 的 §6 质量审查行注明“含 §2.8 可复现抽样”。
- `validate_markdown.py` 新增 `EMPTY_SECTION`、`CODE_NO_LANG`、`TEMPLATE_COMMENT` 三个 WARNING：叶子章节无可见内容、代码围栏缺少语言、HTML 注释残留写作提示；模板文件 `*-template.md` 跳过空章节与模板注释检查，代码围栏内的注释符号不参与判定。为全仓 60 处未标语言的代码围栏补充语言，脚本与文档检查恢复 0 ERROR / 0 WARNING。
- 在 Creator `SKILL.md` §11、`format-standard.md` §12.3 与 README 的检查结构中补充同一张“脚本自动检查 / 人工审查”对照表，并同步脚本能力描述（空章节、代码块缺语言、模板注释残留）。
- 四个模板补充统一的完成前检查注释，指向 `document-structure.md` §5.5，避免交付空章节。
- 将 `technical-example.md` 重命名为 `mechanism-example.md`，同步概念、比较、实践示例中的链接；新增 `technology-example.md`，以 Python 上下文管理器与 `with` 语句示范版本表、官方来源、假设示例标注和代码验证状态，代码已在 Python 3.14.3（Windows x64）实际运行。
- 统一 Setup 与 Creator 的最小字段表述为“六项最小字段：`schema_version` 与 5 项配置字段（`kb.name`、`kb.language`、`format.platform`、`format.link_style`、`structure.preset`）”，并同步各文档中的字段数量口径。
- README 版本更新为 0.3.2；补充 2026-12-05 维护者手工冒烟测试记录：Windows、Claude Code v2.1.337（Opus 5.5）、空工作区拉取 Skill、建库并完成两篇知识文档；未附运行日志，非仓库内自动化测试。示例说明改为概念、机制、比较、实践与技术五类，跨领域示例覆盖心理、生活、法律、历史、技术。
- 新增仓库级 `tests/`（Python 标准库 `unittest`）：`validate_markdown.py` 与 `check_internal_links.py` 的边界单测、CLI 退出码/`--strict`/`--json` 契约、两份 kb-profile 示例一致性，以及不依赖 LLM 的“空目录 → Setup 建库 → Creator 写文档”端到端冒烟。新增 `.github/workflows/tests.yml`，在 Ubuntu 3.9/3.13 与 Windows 3.13 上执行语法检查与测试。
- 新增根级 `QUICKSTART.md`（安装 → 建库 → 写第一篇，含 6 字段最小可用配置）与 `examples/sample-kb/`（Obsidian 双链示例库：起始页、profile、三篇知识文档、收件箱记录、SVG 附件与两篇可选证据记录）；两份 `kb-profile` 示例增加必填/可选注释；README、`spec/packaging.md` 与新增测试同步入口与检查。

已知限制：

- 端到端冒烟按文档规则搭建 fixture，不执行真实 Agent；Creator 的读取、推理与写作质量仍以人工验收为主；
- 心理学等专门领域规范尚未单独成章。

## 0.3.1 - 2026-12-04

P0/P1/P2 修复与示例跨领域化：

- 清理质量审查工作流中的转义标记，改为纯文本 `PASS`。
- 明确 `structure.attachment_dir: none` 的语义：不使用附件目录；需要附件时先确认存放位置；不把其他目录当作默认附件目录。Setup 校验、结构预设、格式规范与示例配置同步。
- 修正兼容性文档中的版本表述矛盾；整数版本从 `1` 开始，不存在合法的 `0` 版本。
- 在文档结构中补充主知识形态与模板的 9 项映射；综合专题型说明改为按 §3.9 组合 §3.1–§3.8 骨架手写。
- 统一最小配置口径为“六项字段（`schema_version` + 5 项配置字段）”，Creator 侧说明五项配置字段、版本另行校验。
- 统一脚本“可选增强、未执行”措辞；`validate_markdown.py` 支持跨行 HTML 注释遮蔽，注释内的标题、表格、占位符和代码围栏不参与机械校验，未闭合注释仍报告 WARNING。
- 修正证据规范 §16 的清单格式，恢复 47 个条目。
- 修正 `tests/` 尚未建立的表述：当前以静态检查和人工验收执行，自动化测试目录后续补充，测试不得随 Skill 安装。
- 将 Creator 的 4 个技术主题示例替换为跨领域示例：认知失调（心理学）、冰箱为什么能保鲜（生活/科学）、租房押金退还的证据准备（法律）、科举制与九品中正制（历史）；保留文件名，更新交叉链接与真实公开参考资料。
- 两个 `kb-profile` 示例补充关于 `none` 的语义注释（示例值仍为 `attachments`）；`custom` 预设的附件默认值改为“用户指定或 `none`”。
- 修正脚本边界：`validate_markdown.py` 区分以水平线 `---` 开头的正文与未闭合 Frontmatter——无闭合分隔符时，仅在首行后的连续块（第一个标题或空行之前）出现顶层 YAML 键行才报 `FM_UNCLOSED`；`PLACEHOLDER` 扫描遮蔽行内代码，反引号内的 `TODO` 或双花括号占位符不再误报。
- `check_internal_links.py` 新增 Markdown 图片引用检查：相对路径图片缺失报 `IMAGE_MISSING`，外部 URL、锚点与空目标跳过；用法示例改为以知识库根目录为参数，并说明传入子目录会缩小索引范围、跨目录链接可能被报为缺失。
- 文档一致性：Creator `SKILL.md` 第 11 节、README 与脚本 docstring 同步链接检查范围（含 Markdown 图片引用）与根目录参数说明；Setup 配置表补充 `kb.created_by`；README 安装部分补充获取仓库与安装后验证步骤，并标注脚本为可选、需 Python 3.7+。
- 清理仓库根目录遗留的空 `assets/` 与 `references/` 目录；两个 Skill 内的 `assets/`、`references/` 保留。
- 修复可点击图片链接 `[![alt](img.png)](target.md)` 的重复计数与外层目标漏检：图片路径只报 `IMAGE_MISSING`，外层目标单独报 `MD_LINK_MISSING`；修正以水平线 `---` 开头的正文被误判为 Frontmatter 的问题（含 URL 行与后续闭合分隔符场景）。

已知限制：

- 心理学等专门领域规范尚未单独成章，通用流程可用；
- 自动化测试尚未建立，当前以静态检查与人工验收为主；
- 根目录回滚副本已移至仓库外归档。

## 0.3.0 - 2026-12-04

P3 阶段：Creator 读取 `kb-profile.yaml`，格式规则与 Obsidian 解绑。

- 新增 `skills/knowledgebase-creator/references/standards/format-standard.md`，作为格式配置唯一权威：
  - 定义 `kb-profile.yaml` 的读取、校验、字段映射与来源记录；
  - 按维度确定优先级：平台为 user > `.obsidian/` 或稳定 Obsidian 语法 > profile > 默认；链接、Frontmatter、附件为 user > 至少三篇同类笔记的稳定约定 > profile > 默认；
  - 定义 `obsidian` / `plain` / `other` 三类平台及 Frontmatter、链接、附件策略与非法组合；
  - 无 profile 时探测现有约定，并区分 `profile`/`detected`/`default`/`mixed` 来源。
- `obsidian-standard.md` 降为 Obsidian 叠加层，仅在 `platform: obsidian` 时加载；新增其在格式体系中的位置说明。
- Creator `SKILL.md`：改为先解析格式配置，再按平台条件加载叠加层；补充冲突处理、阶段加载、交付报告与自检。
- 内容生产、质量审查、文档结构、知识分析、研究与证据规范改为使用 `link_style` / `frontmatter` / `attachment_style`，不再默认 Wikilink 或 YAML。
- 四个模板注明按 `link_style` 关联，`frontmatter: none` 时删除模板 YAML。
- Setup 写入前校验与 Creator 解析对齐：六项最小字段、平台组合约束、`domain` 需已有领域子目录、`structure.preset` 缺失或非法时由 Creator 按 `custom` 降级。
- `obsidian-standard.md` 的 Frontmatter 与附件语法改为按解析出的策略条件生效；`platform: other` 统一为不使用 Wikilink、嵌入、块引用或 Callout。
- `preset: domain` 的输出目录路由使用文档主导知识领域，只在已存在子目录中选择；质量审查冻结阶段二的格式解析记录，不重新探测平台。
- README 与 `spec/kb-profile.md` 同步上述规则，并修正模板 Frontmatter 的说明；`kb-profile` 契约仍为 v1，无破坏性字段变更。

已知限制：

- Creator 的示例与部分领域说明仍偏技术主题，跨领域替换尚未完成；
- 结构维护（批量重命名、孤立笔记、链接修复）尚未实现；
- 心理学等专门领域规范尚未单独成章，通用流程可用；
- 未在真实 Claude Code 会话中完成安装加载测试。

## 0.2.0 - 2026-12-04

P2 阶段：Setup v1 与面向开源的使用文档。

- 补齐 `skills/knowledgebase-setup/` 的建库 v1：
  - 新增 `references/setup-workflow.md`，覆盖新建/接管判定、约定探测、逐项确认、路径安全、失败处理与交接；
  - 新增 `references/structure-presets.md`，定义 `minimal`、`standard`、`domain`、`custom` 四种结构；
  - 新增 `assets/START-HERE.md`，作为复制到知识库根目录的起始说明；
  - 新增 `assets/kb-profile.example.yaml`，字段与契约 v1 对齐；
  - 重写 `SKILL.md`，移除阶段占位，补充建库后的写作、丰富与维护交接。
- 重写仓库 `README.md`：安装、快速开始、跨领域示例、文件说明、自定义指南、兼容性、FAQ 与当前限制。
- Setup 文档改为领域中立，示例覆盖生活、法律、历史、心理等场景，不预设 IT 主题。
- `kb-profile` 契约仍为 v1，未引入破坏性字段变更。

已知限制：

- Creator 尚未读取 `kb-profile.yaml`，当前按现有约定探测；接入计划在后续阶段；
- Creator 的示例与部分结构说明仍偏技术主题，跨领域替换尚未完成；
- 结构维护（批量重命名、孤立笔记、链接修复）尚未实现；
- 心理学等专门领域规范尚未单独成章，通用流程可用；
- 未在真实 Claude Code 会话中完成安装加载测试。

## 0.1.0 - 2026-12-04

P1 基础与打包阶段：

- 新增 `skills/knowledgebase-creator/`，复制现有 Creator 的 19 个文件，并将 `name` 对齐为 `knowledgebase-creator`；
- 新增 `skills/knowledgebase-setup/` P1 骨架，定义建库与配置的边界、流程和最小配置字段；
- 新增 `spec/kb-profile.md`、`spec/compatibility.md`、`spec/packaging.md` 与 `spec/kb-profile.example.yaml`；
- 新增仓库级 `README.md`、`LICENSE`（MIT）、`CHANGELOG.md`、`.gitignore`；
- 旧根目录文件保留不删除，作为 copy-first 迁移的回滚副本。

已知限制：

- Creator 仍使用迁移前的 Obsidian 绑定流程，P3 起解绑；
- Setup 尚未实现完整工作流；
- 维护能力尚未实现。
