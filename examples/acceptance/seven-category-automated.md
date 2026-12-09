# 七类重构自动检查与内容自检记录

## 记录阶段与后续证据

下文保留较早的自动回归与能力预检记录，测试数量和“八项未执行”均对应当时阶段。后续独立会话已经产生材料，2026-12-07 已将必要证据子集整理至 [临时验收证据归档](evidence/20261207-0954/README.md)。本次归档不抹去原始失败，不把自动检查等同于行为通过；最新会话范围及清理限制以该入口为准。本次归档后的回归结果另行追加于文末。

## 环境与边界（历史记录）

日期2026-12-07；Windows 11 10.0.22631；PowerShell；CPython 3.14.3，MSC v.1944 64 bit AMD64。以下命令在仓库根目录执行。没有初始化、提交或推送Git，没有修改真实用户知识库。两份校验脚本未修改，没有新增自动分类器。

本记录中的“自动通过”只指单元、资产和脚本检查；内容自检是本轮实施中的人工规则核对，不是独立模型行为验收。八项真实独立会话均未执行（NOT_RUN）。2026-12-07已补做工具能力预检及本地CLI版本核查；因本次验收上下文没有独立任务启动工具，且没有启动未经确认安全性的外部模型调用，行为验收仍受阻。输入、检查点与逐项阻碍见 [独立会话验收](seven-category-sessions.md)。显式加载Skill的独立任务会话与原生运行时安装、自动发现、自动触发必须分开报告，后者本轮也未执行。

## 单元与资产测试

基线：`python -B -m unittest discover -s tests -t .`，111项，OK，退出0。规则扩展后、加新测试前再次执行同命令，111项，0.454秒，OK，退出0。

扩展后执行：

```powershell
python -B -m unittest discover -s tests -t .
```

结果：136项，OK，退出0，最终回归0.894秒，相对基线新增25项。新增文件 `tests/test_seven_category_kb.py`，并扩展原冒烟、profile、链接与引导测试。全量详细模式 `python -B -m unittest discover -s tests -t . -v` 也执行过；当时134项，0.761秒，OK，退出0，后续增加独立复制与形态枚举检查后全量136项通过。

首次新增测试运行134项时有两处失败，均因测试使用了正文没有出现的固定短语而非事实错误，已改为实际表达的限定条件；没有降低来源或因果边界。随后自检发现两篇成品把既有形态名称写成“规则规范型／机制原理型”，已纠正为“规则制度型／原理机制型”，并补测试防止自造枚举。

实际执行范围：

- S01从Markdown提取完整Python代码，在临时目录真实执行，正常读取及异常后关闭断言均通过，输出 `normal and exceptional close: OK`。本次环境确为Python 3.14.3，成品验证声明与实际一致。
- S03用标准库csv真实读取两份附件，核对4行、业务键唯一、一月300元、二月400元、合计700元；没有运行Excel图形界面或验证特定构建号。
- S10从完整合成输入提取10日数值，真实核算完成时段5与9、主动切换12与4；不证明真人经历或关闭通知的因果效果。
- 保留旧sample-kb布局快照、两份传统standard/notes配置实际值、旧库START-HERE与Setup资产逐字相等、README/QUICKSTART两段prompt逐字相同与六字段最小配置契约。
- 新库检查根目录七类、五子类、12成品、六边界、输入与局限、形态名称、中文编号路径、跨类链接、附件、单份跨类成品与模板残留；独立复制新库后检查，不依赖仓库验收文件。
- 分别把两个Skill复制到独立临时目录，检查入口name/description、Markdown链接不越界、两脚本strict通过。这是独立打包资产检查，不是确认运行时已发现或实际触发Skill。

## 两脚本strict检查

下列命令均实际执行，各自退出0，0 ERROR、0 WARNING；原有warning与新增warning均为0，没有为过关删规则：

```powershell
python -B skills/knowledgebase-creator/scripts/validate_markdown.py skills/ --strict
python -B skills/knowledgebase-creator/scripts/check_internal_links.py skills/ --strict
python -B skills/knowledgebase-creator/scripts/validate_markdown.py examples/sample-kb --strict
python -B skills/knowledgebase-creator/scripts/check_internal_links.py examples/sample-kb --strict
python -B skills/knowledgebase-creator/scripts/validate_markdown.py examples/seven-category-kb --strict
python -B skills/knowledgebase-creator/scripts/check_internal_links.py examples/seven-category-kb --strict
python -B skills/knowledgebase-creator/scripts/validate_markdown.py . --strict
python -B skills/knowledgebase-creator/scripts/check_internal_links.py . --strict
```

每个脚本扫描数：skills为26个Markdown文件；旧库5个；新库16个；全仓56个。脚本不验证外部URL的长期可用性、史料专业性或模型行为。编辑器对tests目录的诊断检查未发现问题。

## 分类、路由与规则自检

- 七类和五子类保留原名，唯一职责权威在Setup结构预设；其他职业需要明确职业任务，不兜底。归档用途、Claim专业核验、九形态组织分开判断。
- 首次完整清单、逐项可见、可同次批准已展示全清单、确认前零写入均写入规则。默认精简示例明确是用户主动选择minimal后的变体，避免遮盖首次默认。
- schema_version 1、四preset、六项最小字段和notes_dir缺失默认notes保留；新根方案显式domain及`.`。两层分类兼容，旧库不补、不迁移。
- Creator只选择已有分类，父子歧义、多候选、缺失都询问，排除附件、收件箱等辅助项；当前完整路径已确认不重复问，主题请求先展示拟写完整路径；没有永久默许所有输出。
- 两Skill各自包含所需规则与例子，Creator不读取Setup分类资产。没有依赖仓库级示例库的运行时链接。
- 六Claim类型和四案例类型未扩成新枚举；体验、自述、解释、泛化及细节、解读、意图、评价分别审查。E等级不评美丑或价值正确性，个人经验不自动弱化，主观性不自动导致CONDITIONAL。

## 十二场景内容自检范围

- S01：核对普通文件with关闭、x模式不覆盖及UTF-8；测试正常与异常路径；没有把关闭等同于断电持久性。
- S02：真实Bosch手册获取失败，换成完整声明的JX-01/M1假设型号；检查断电、冷却、排残水、复位及停止条件，没有宣称真实设备安全或维护成功。
- S03：核对按列名追加和null语义、业务键及金额口径，列错与重复键变体暂停而不盲删；CSV测试与未执行Excel界面分开。
- S04：明确成人初学、8分钟目标、时点/时段、12+8-5=15及两道检查题；没有编造学员成绩。照片/过程类比只辅助理解。
- S05：逐项对L1–L5，区分内部初稿和公开发布、询预算和已批准、周五和具体日期、去敏提醒和已删除；未调用真实模型。
- S06：逐条对R2第1–5条，260元超过部分60元、例外批准缺失、提交日期未知；旧R1失效不沿用，没有承诺200元必付或现实法律效力。
- S07：对FDA的低温减慢、温度指导、冷冻非灭菌三点，禁止推出统一保质期；没有真实冰箱测温或食品实验。
- S08：只取得辅助百科，区分候选品级与官品、考试渠道与其他入仕方式；不引用未读原典、不造精确起点或社会流动率。专业来源仍不足，这项内容限制未被静态检查“通过”消除，不能当专业历史定论。
- S09：区分程序机会、需要优先、行政成本与总收益，4/5仅是等概率假设下推导；保留反对意见和价值前提，没有效果数据或唯一正确立场。
- S10：逐日记录与汇总一致，保留会议、熟练度、D8例外与感受原词；原因是假说、下一轮未实施，不推出疗效或人群效果。
- S11：核对T1四镜头及时间范围，限定镜头稿而非成片；没有新增表情、配乐或作者意图；解读、替代读法与评价标准分开。
- S12：对B1核查A虚构人数/效果及错误报名条件、B信息完整性；有限对照解释改动和代价；事实、价值、表达分层，只归7类，未调用模型或做传播测试。

以上覆盖所有独立教学案例的假设声明、来源范围与适用边界；不等于有专业人员逐篇外审，也不宣称给所有论述最终E3。专业材料缺口与真实会话缺口分别保留。

## 2026-12-07 会话能力预检后的仓库回归

补记会话工具限制与CLI版本后，实际重新执行以下三条命令：

```powershell
python -B -m unittest discover -s tests -t .
python -B skills/knowledgebase-creator/scripts/validate_markdown.py . --strict
python -B skills/knowledgebase-creator/scripts/check_internal_links.py . --strict
```

结果：136项测试，OK，退出0；全仓结构检查56个Markdown文件，0 ERROR、0 WARNING，退出0；全仓内部链接检查56个Markdown文件，0 ERROR、0 WARNING，退出0。此次仅更新验收与状态说明，没有修改运行时Skill、脚本或测试以改变验收预期。

这三项通过是仓库回归结果，八项行为会话仍为NOT_RUN。已安装CLI的版本信息与阻碍详见 [会话能力预检记录](seven-category-sessions.md)；没有把命令可用、版本查询、合成资产测试或本次协调上下文的回应计为模型行为通过。

## 剩余限制（历史记录）

真实独立运行时中的八项行为尚未验证；设备、Excel界面、真实模型输出、真实观众效果均未执行。历史专业来源仍需补核，公开网页以后可能变化。现有CI支持的其他Python/操作系统组合未在本机重跑，本记录仅报告当前Windows/Python3.14.3结果。

## 2026-12-07 临时证据归档后的仓库回归

本次将必要证据子集归档至 [稳定归档入口](evidence/20261207-0954/README.md)，保留较早的 NOT_RUN 记录并明确其历史阶段，不将其继续作为后续会话的当前总状态。新增 `tests/test_acceptance_evidence.py`，共 6 项归档完整性测试，检查五份会话源哈希、来源清单、快照与基线，以及原始失败和工具偏差的保留。

实际执行 `python -B -m unittest discover -s tests -t .`：145 项，0.927 秒，OK，退出 0。其中包括本次新增的 6 项归档检查；不将相较旧记录的全部数量差额都记为本次新增。五份完整可见会话的 SHA-256 与原观察记录一致。首次专项检查发现一份会话转录的工具说明列表顺序不同，已按源记录修正后通过，未改预期源哈希。

实际执行全仓 `validate_markdown.py . --strict` 与 `check_internal_links.py . --strict`：各检查 57 个 Markdown 文件，均为 0 ERROR、0 WARNING，退出 0。新增测试的编辑器诊断无问题。没有改动运行时 Skill、两份校验脚本或正式示例库，没有启动新独立会话，没有执行 A08 示例。

归档写入 E 盘，原 C 盘验收目录仅被读取并继续保留。全量单元测试仍使用既有的系统临时目录夹具并在测试结束时清理，不能把“未新增独立会话验收场景”扩大为“所有测试均未向 C 盘写入”。本次归档不是完整备份，其他场景及全部产物尚需补齐，未授权或执行临时目录删除。
