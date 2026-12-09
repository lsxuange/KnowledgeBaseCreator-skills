# 示例知识库

## 两种布局

新默认成品是 [seven-category-kb](seven-category-kb/START-HERE.md)：根目录七类及五个技能子类，配置v1、domain、显式notes_dir为`.`，使用普通Markdown相对链接。12篇成品各含请求、可获得输入、实质内容、归档三维、处理重点与局限。五技能子类各一篇，其余六类各一篇，另有一篇跨类表达比较，只归档一次。

旧 [sample-kb](sample-kb/START-HERE.md) 保留 `standard`、`notes/`、Obsidian双链、三篇成品、收件箱与SVG附件，继续验证旧库兼容，不补七类、不迁移。它的起始页与Setup资产保持逐字一致，实际布局没有变。

## 材料性质与已知限制

新库 [教学输入](seven-category-kb/attachments/教学输入.md) 明确合成日志、内部制度、会议、电影镜头稿及模拟模型输出；S02是不存在市场型号的JX-01教学设备，不是真实品牌说明书。公开网页及失败项在 [来源核验记录](seven-category-kb/attachments/来源核验记录.md)。S08只有辅助百科，明确保留专业历史来源缺口，不冒充原典核验完成。

六个边界见 [边界案例](seven-category-kb/attachments/边界案例.md)，包括纯日记、纯原创、单句喜恶、健康因果泛化、不可访问作品、操作复盘混合；另覆盖版本不明、规则失效、分类冲突。这里的预期处理不是已经运行的会话结果。

## 查看或复制

可以复制任一示例库到自己的新位置，先修改kb.name并逐项替换教学内容。复制示例不是接管旧库的必要步骤；已有库不应被示例目录覆盖。sample-kb中的附件嵌入与两篇可选证据记录保留，笔记关联仅为导航示范。

## 自检与验收

在仓库根目录运行：

```bash
python skills/knowledgebase-creator/scripts/validate_markdown.py examples/sample-kb --strict
python skills/knowledgebase-creator/scripts/check_internal_links.py examples/sample-kb --strict
python skills/knowledgebase-creator/scripts/validate_markdown.py examples/seven-category-kb --strict
python skills/knowledgebase-creator/scripts/check_internal_links.py examples/seven-category-kb --strict
python -B -m unittest discover -s tests -t .
```

自动检查的实际结果见 [自动检查记录](acceptance/seven-category-automated.md)；八项 [独立会话验收](acceptance/seven-category-sessions.md) 当前未执行，附完整输入及检查点。脚本只检查结构和目标存在性，不证明专业内容正确、真实模型执行成功或会话行为符合要求。示例与验收材料均不随Skill打包，运行时仅保留少量精选示例。
