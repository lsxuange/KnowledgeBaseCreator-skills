# 版本与兼容策略

## 1. 契约版本

`kb-profile.yaml` 的 `schema_version` 是唯一的跨 Skill 契约版本。

- v1：当前版本，字段见 `spec/kb-profile.md`。
- v1 内保留已有字段、类型、默认值及四个 preset；可新增可选字段，或澄清兼容的结构用法。首次推荐从 standard/notes 改为 domain + 显式 notes_dir: . 是方案推荐变化，不改变缺失字段默认 notes，不迁移旧库。domain 支持已有一层或两层分类。
- 读取方必须忽略未知字段，不得因为未知字段而失败。

## 2. 两个 Skill 的版本关系

`KnowledgeBaseSetup` 与 `KnowledgeBaseCreator` 不要求版本号一致，也不互相调用。兼容性由 `schema_version` 决定，而不是由 Skill 版本号决定。

| Setup 写入 | Creator 读取 | 行为 |
|---|---|---|
| v1 最小字段 | 支持 v1 | 正常读取，缺失可选字段用默认值 |
| v1 含未知可选字段 | 支持 v1 | 忽略未知字段，正常读取 |
| `schema_version` 缺失 | 支持 v1 | 视为 v1，记录警告，来源记为 `mixed` |
| `schema_version` 非整数或小于 1 | 支持 v1 | profile 不生效；回退到现有约定或默认值，报告配置冲突 |
| YAML 无法解析 | 支持 v1 | profile 不生效；不猜测内容，改用现有约定探测并报告 |
| 更高版本 | 仅支持 v1 | 警告，使用已知字段，降级运行，不失败 |

整数版本从 `1` 开始，不存在合法的 `0` 版本；`0` 或非整数按无效 profile 处理。

## 3. 破坏性变更

以下变更视为破坏性，必须升级到 `schema_version: 2`：

- 删除或重命名字段；
- 改变字段类型；
- 改变字段语义；
- 改变必填/可选状态且无法用默认值兼容。

升级流程：

1. 在 `spec/kb-profile.md` 增加 v2 字段说明与迁移规则；
2. Setup 默认仍写 v1，除非用户明确选择 v2；
3. Creator 同时支持 v1 与 v2 一个发布周期；
4. 提供迁移脚本或人工迁移清单；
5. 迁移必须展示 diff 并取得授权。

## 4. 测试要求

- Setup 生成的 profile 必须能被 Creator 读取；
- 缺少全部可选字段时，Creator 仍可工作；
- 存在未知字段时，Creator 不报错；
- 更高 `schema_version` 时，Creator 发出警告并降级；
- 以上为验收测试清单；仓库级 `tests/` 已覆盖两份 kb-profile 示例的字段与组合一致性，以及脚本的机械检查契约。Creator 对 profile 的读取、缺失可选字段的默认值与更高版本的降级属于 Agent 行为，当前仍以人工/Agent 验收，脚本无法验证。测试不得随 Skill 安装。

## 5. 非目标

- 不保证跨大版本的自动迁移；
- 不要求两个 Skill 同时升级；
- 不把 Skill 版本号作为运行时依赖。
