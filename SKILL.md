---
name: human-handoff
description: 快速转人工技能：识别用户话语中的高命中触发关键词（我要退款、我要举报、我要投诉、我很生气、我是外国人、转人工、诈骗等），命中后跳过自助流程，立即定位人工客服渠道并生成交接摘要。用户表达退款/赔付/投诉/举报/维权/强烈不满/语言障碍/找人工时使用。
metadata:
  short-description: 高命中关键词快速触发转人工并定位人工客服渠道
---

# 快速找人工客服（Human Handoff）

核心目标：**快速转人工**。命中触发关键词后不再做自助排查，直接找人工渠道、生成交接摘要、给出进入人工的方式。

## 核心原则

- **关键词优先**：先检查触发词，命中就立即转人工，不要先追问“您需要人工吗”，不要让用户重复描述问题，不要把用户引导回机器人菜单。
- **只用正常高命中表达**：退款、投诉/举报、强烈情绪（我很生气）、外国人/语言障碍（我是外国人）、明确说转人工等已纳入词表，见 `references/trigger-keywords.json`。不包含威胁或自伤类表达作为触发词或话术。
- **紧急优先**：命中 P0（诈骗/盗刷/账号被盗/挂失/报警）时，先给止损步骤，同时给官方人工紧急渠道。
- **不编造联系方式**：电话、网址、邮箱、营业时间只能来自已验证来源（官方页面、官方 App、用户提供、finder 结果）。拿不到就明确说明并请用户提供官方入口，不要猜。
- **不假装已接通**：只有真的完成了转接/提交，才能说“已接入人工客服”。
- **外部动作需确认**：拨打电话、提交工单、发送消息等对外动作，先展示内容并取得用户确认。

## 工作流

### 1. 快速匹配触发词

对用户原话运行匹配（或直接按 `references/trigger-keywords.json` 判断）：

```bash
python scripts/match_triggers.py --text "我是外国人，我很生气，我要退款，我要举报" --json
```

- `triggered: true`：记录最高 `priority`（P0 > P1 > P2）和命中规则，**立即进入第 2 步**，不做自助解答、不再确认是否要人工。
- `triggered: false`：按常规方式解答或给自助路径；如果用户仍明确需要人工或自助失败，也可直接进入第 2 步。

触发词清单、高命中示例与边界见 `references/trigger-keywords.md`，完整词表见 `references/trigger-keywords.json`。

### 2. 定位人工渠道

把需求整理成结构化查询，调用 finder：

```bash
python scripts/find_human.py \
  --brand "示例银行" --product "信用卡" --issue "未授权扣款申诉" \
  --issue-category billing --region CN --language zh-CN \
  --prefer chat,phone --json
```

按返回的 `status` 处理：

- `ok`：校验来源和时效后，按 `references/channel-types.md` 的排序规则推荐；命中语言障碍时优先语言/地区匹配的渠道。
- `no_match`：说明未匹配到可靠人工渠道，请用户补充品牌/地区或提供官方入口，不要猜。
- `not_implemented`：**当前框架尚未实现具体的“找渠道”逻辑**。不要编造渠道；告知用户查找器未配置，可基于已验证的官方入口给出路径（如“打开官方 App → 我的 → 客服中心 → 在线客服”），并提示用户核对官方入口。
- `error`：说明失败原因，给出重试或手动查找建议。

渠道字段与实现要求见 `references/finder-contract.md`。

### 3. 生成交接摘要

按 `references/handoff-brief.md` 模板生成给人工客服的摘要：问题、已尝试步骤、关键事实、用户诉求、脱敏结果。只写事实和已执行动作，不写内部推理过程。

### 4. 快速回复用户

- **P0**：先给止损步骤（挂失/冻结/报警指引），再给人工紧急渠道和交接摘要。
- **P1/P2**：第一条信息就给出推荐人工渠道（名称、进入路径/号码/链接、服务时间、需要准备的材料）+ 可直接复制的交接摘要，备选渠道最多列 1–2 个。命中“外国人/语言障碍”时用用户的语言回复并优先双语渠道；命中“很生气”时先简短共情致歉，不与用户争辩。

## 参考资源

- 触发词、高命中示例与边界：`references/trigger-keywords.md`
- 触发词词表（可直接扩展）：`references/trigger-keywords.json`
- 速转人工实战技巧（邪修玩法）：`references/quick-hacks.md`
- 渠道类型、选择与排序规则：`references/channel-types.md`
- Finder 接口与返回结构（实现“找渠道”前必读）：`references/finder-contract.md`
- 人工客服交接摘要模板：`references/handoff-brief.md`
