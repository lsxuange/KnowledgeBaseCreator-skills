# 打包与独立安装规则

## 1. 运行时单元

一个 Skill 的运行时单元是**一个包含 `SKILL.md` 的目录**。目录名必须与 `SKILL.md` 的 `name` 一致，使用小写字母、数字与连字符。

本项目包含两个独立单元：

```text
skills/knowledgebase-setup/
skills/knowledgebase-creator/
```

## 2. 自包含规则

每个 Skill 必须能单独复制、单独安装、单独运行：

- Skill 内不得出现指向自身目录之外的 `../` 引用；
- 不得依赖仓库级 `spec/`、`docs/`、`tests/`；
- 不得要求另一个 Skill 先安装；
- 脚本只使用 Python 标准库，且为可选增强；
- 所有模板、示例、配置示例放在 Skill 自己的 `assets/` 或 `references/` 下。

两个 Skill 之间唯一允许的耦合是 `kb-profile.yaml` 的数据契约；它是数据，不是代码依赖。

## 3. 安装方式

### 3.1 复制目录（通用）

把目标 Skill 目录复制到运行时的 skills 目录，例如：

```text
~/.claude/skills/knowledgebase-creator/
项目/.claude/skills/knowledgebase-creator/
```

### 3.2 组合安装（可选）

如果运行时支持插件，可在仓库根提供 `.claude-plugin/plugin.json`，一次安装两个 Skill。插件不是独立安装的前提；没有插件时，复制单个目录仍然有效。

### 3.3 发布压缩包

发布时为每个 Skill 生成独立 zip：

```text
knowledgebase-creator.zip
└── SKILL.md
    references/
    assets/
    scripts/
```

zip 内不要包含外层 `skills/`，否则用户解压后多一层目录，可能导致 `name` 与目录名不一致。

## 4. 脚本调用

- 脚本命令默认相对于 Skill 目录执行；
- 文档中写“在本 Skill 目录下运行 `python scripts/...`”；
- 不假设当前工作目录是仓库根；
- 不假设 Python 一定存在；脚本失败时记录“未执行”，不阻断交付。

## 5. 仓库级文件

以下路径只服务于维护者、测试与发布，不属于任何 Skill 的运行时：

```text
spec/
docs/
tests/
.github/
QUICKSTART.md
examples/
README.md
LICENSE
CHANGELOG.md
.gitignore
```

其中 `docs/` 仍为预留路径；`tests/` 与 `.github/` 已建立，分别存放仓库级自动化测试与 CI 配置。它们不随 Skill 发布，Skill 也不得反向引用。`QUICKSTART.md` 与 `examples/` 是新手引导与示例知识库，同样不随 Skill 发布；示例库需通过两个脚本的 `--strict` 检查（仓库测试已覆盖）。

它们可以引用两个 Skill，但两个 Skill 不得反向引用它们。

## 6. 验收检查

- `grep` 检查 Skill 内是否存在 `../` 运行时引用；
- 分别复制每个 Skill 到临时 skills 目录，确认可加载；
- 确认 `SKILL.md` 的 `name` 与目录名一致；
- 确认脚本在 Skill 目录下可运行，或在无 Python 时有降级说明；
- 确认没有从 Skill 指向 `spec/`、`docs/`、`tests/` 的链接；
- 在仓库根目录运行 `python -m unittest discover -s tests -t . -v`，确认脚本契约与资产冒烟通过；
- 确认 `examples/sample-kb` 与 `examples/seven-category-kb` 分别通过两个脚本的 `--strict` 检查（仓库测试覆盖）；旧库继续保留原树，新库使用v1、domain与显式notes_dir为`.`。
- Creator新增的复盘、赏析和表达精选示例仅引用本Skill内规范，不依赖示例库；Setup的分类权威文件不被Creator跨Skill读取。
- 根目录两层资产冒烟只验证fixture与脚本契约；真实独立会话的零写入、确认与内容边界验收在 `examples/acceptance/` 单独记录，未执行项如实保留。
