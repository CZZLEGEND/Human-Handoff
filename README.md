# Human-Handoff

一个“快速找人工客服”的 Agent Skill 框架：命中高命中触发关键词（我要退款、删号/卸载、我要举报、我很生气、我是外国人、投诉、转人工等）后跳过自助流程，直接定位人工客服渠道并生成人工客服交接摘要。

## Skill 结构

```text
Human-Handoff/
├── SKILL.md                      # Skill 入口：触发词快速匹配 → 找渠道 → 交接摘要 → 回复
├── agents/
│   └── openai.yaml               # UI 元数据与默认提示词
├── references/
│   ├── trigger-keywords.md       # 触发词优先级、高命中示例与边界
│   ├── trigger-keywords.json     # 触发词词表（P0/P1/P2，可直接扩展）
│   ├── quick-hacks.md            # 速转人工邪修玩法：关键词三连、升级暗号、连击法、电话暗号等
│   ├── channel-types.md          # 人工渠道类型、排序与展示要求
│   ├── finder-contract.md        # 渠道查找接口契约（实现前必读）
│   └── handoff-brief.md          # 交接摘要模板与脱敏规则
└── scripts/
    ├── match_triggers.py         # 快速触发词匹配（已实现）
    └── find_human.py             # 找渠道 CLI 框架 + 统一 JSON 返回结构
```

## 当前状态

- 触发词快速匹配已实现：`scripts/match_triggers.py`，覆盖退款、注销/删号/卸载/退订、投诉/举报、强烈情绪、外国人/语言障碍、明确要人工等高命中表达；诈骗/盗刷等资金安全为 P0。
- **唯一待实现的是 `scripts/find_human.py` 中的 `find_channels(query)`**——即具体的“找人工客服渠道”逻辑。当前调用会返回 `status: "not_implemented"`，不会编造联系方式。

实现 `find_channels(query)` 时遵循 `references/finder-contract.md` 的输入/输出契约，保证渠道来源可核实、不编造联系方式。

## 使用

```bash
# 1. 快速判断是否触发转人工
python scripts/match_triggers.py --text "我是外国人，我很生气，我要退款，我要举报" --json

# 2. 查找人工渠道
python scripts/find_human.py \
  --brand "示例银行" --product "信用卡" --issue "未授权扣款申诉" \
  --issue-category billing --region CN --language zh-CN \
  --prefer chat,phone --json
```

`find_human.py` 退出码：`0` 成功/无匹配，`2` 参数错误，`3` 查找器尚未实现，`4` 查找器异常。

## 邪修玩法

见 `references/quick-hacks.md`：关键词三连（退款+投诉+很生气）、升级暗号（要工号、找经理、12315）、注销/卸载暗号（删号、销户、不用了、换别家）、语言障碍触发双语人工、连击法、破坏理解、电话按 `0` 或沉默兜底等。

## 扩展触发词

编辑 `references/trigger-keywords.json`，在对应规则的 `keywords` 数组里加词即可；优先级 `P0` > `P1` > `P2`。

## 校验

```bash
python <skill-creator>/scripts/quick_validate.py .
```
