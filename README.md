# Human-Handoff 🧨 找人工客服：用魔法打败魔法，AI 打败 AI

> **简体中文** | [English](README.en.md)

[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-human--handoff-ff6b6b)](#)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue)](#)
[![Trigger](https://img.shields.io/badge/Trigger-P0%20%7C%20P1%20%7C%20P2-orange)](#)
[![Status](https://img.shields.io/badge/find__channels-TODO-yellow)](#)

一个让 AI Agent 学会**快速转人工**的技能：你说“我要退款”“我要删号”“我要举报”“我是外国人”“我很生气”的下一秒，它已经跳过机器人菜单，开始帮你找**真人客服**了。

客服墙是 AI 建的，那就派 AI 去拆。机器人拿一堆“人工兜底规则”把你挡在门外，这个 Skill 就把它们自己的规则当钥匙用——你不是一个人在跟机器人拉扯，你身后的 Agent 比它更懂它的玩法。**用魔法打败魔法，用 AI 打败 AI。**

机器人说“请描述您的问题”说了一百遍，你说了十遍“转人工”还在原地打转？这个 Skill 就是干这个的——**用最少的字，触发最真实的人工**。

---

## ✨ 为什么值得看（Highlights）

- 🤖 **AI 打败 AI**：客服机器人靠规则把你挡在门外，这个 Skill 把它的人工兜底规则一条条翻出来当钥匙用。它懂你，它身后的 Agent 更懂它。
- 🧨 **邪修速通，不是玄学**：收录 9 类高命中转人工“邪修”玩法（关键词三连、升级暗号、注销/卸载暗号、情绪注入、外国人/语言障碍、连击法、破坏理解、电话按 `0`、安全类直通）。
- ⚡ **关键词一命中，直接跳过自助**：不再追问“您需要人工吗”，不再把你踢回机器人菜单。
- 🧱 **分级触发**：`P0` 资金/账号安全（诈骗、盗刷、挂失）优先止损；`P1` 退款/注销删号/投诉举报/强烈情绪/外国人/转人工；`P2` 加急兜底。
- 🛡️ **不编造客服电话**：渠道必须来自可核实来源，查不到就明说，绝不瞎编一个 400 号码。
- 📝 **自带交接摘要**：一键生成给人工客服看的问题摘要，脱敏处理，不用把故事再讲一遍。
- 🔌 **可插拔找渠道接口**：`find_channels(query)` 一个函数就是接入点，返回结构有完整 JSON 契约。
- 🧑‍💻 **中英双语触发词**：`我是外国人` / `I don't speak Chinese` / `refund` 都能命中。
- 🧪 **可验证**：匹配脚本自带 JSON 输出，改完词表跑一条命令就能自检。

## 🧨 邪修玩法一览

> 完整攻略见 [`references/quick-hacks.md`](references/quick-hacks.md)。核心思路：客服机器人都有“人工兜底规则”，命中就转真人。

| 邪修招式 | 怎么说 | 命中规则 |
| --- | --- | --- |
| 关键词三连 | “我要退款，我要投诉，我很生气，给我转人工。” | 一次叠 4 条规则 |
| 升级暗号 | “把工号给我”“叫你们经理来”“12315 投诉” | `complaint_escalation` |
| 注销/卸载暗号 | “删号 / 销户 / 卸载 App / 不用了，换别家” | `account_cancel_lost` |
| 情绪注入 | “我很生气”“气死了，忍无可忍” | `anger_strong_emotion` |
| 身份切换 | “我是外国人，听不懂中文” / `I don't speak Chinese` | `foreigner_language_barrier` |
| 连击法 | 连发 3–5 次“转人工”，或说“我已经说了很多遍” | `explicit_human` / `urgent_help` |
| 破坏理解 | 长拼音、乱句、方言、整句英文，让机器人连续答不上来 | 触发无法处理分支 |
| 电话暗号 | 热线语音菜单直接说“转人工”、按 `0`、或沉默不按键 | 触发 IVR 兜底 |
| 安全直通 | 诈骗 / 盗刷 / 挂失（仅限真实发生） | `fraud_security`（P0） |

> 边界：不编造事实、不用威胁或自伤类话术、不做违法违规表达。目标只是快速见到真人，不是闹事。

## 🚀 快速开始（Quick Start）

```bash
# 1. 快速判断是否触发转人工（已实现）
python scripts/match_triggers.py --text "我是外国人，我很生气，我要退款，我要举报" --json

# 2. 查找人工渠道（框架已就绪，find_channels 待实现）
python scripts/find_human.py \
  --brand "示例银行" --product "信用卡" --issue "未授权扣款申诉" \
  --issue-category billing --region CN --language zh-CN \
  --prefer chat,phone --json
```

`find_human.py` 退出码：`0` 成功/无匹配，`2` 参数错误，`3` 查找器尚未实现，`4` 查找器异常。

## 🔌 直接调用（接入 Agent）

本仓库本身就是标准 Agent Skill（`SKILL.md` + `references/` + 可选 `scripts/`），无需额外开发代码，支持 Agent Skills 的客户端可直接调用：

- **OpenAI Codex / ChatGPT**：使用 `agents/openai.yaml` 的默认入口，直接 `$human-handoff` 调用。
- **Claude Code**：将整个仓库放到 `~/.claude/skills/human-handoff/`（或项目内 `.claude/skills/human-handoff/`），按 `description` 自动触发，或明确点名使用；想要固定斜杠命令，把 `commands/human-handoff.md` 复制到 `~/.claude/commands/`，之后用 `/human-handoff 我要退款` 直接调用。
- **Cursor / 其他支持 Agent Skills 的客户端**：将仓库放进对应的 skills 目录即可；只支持自定义命令的客户端可用 `commands/human-handoff.md` 做薄包装。
- **不跑脚本也能用**：`scripts/match_triggers.py` 是可选确定性辅助（已实现），`scripts/find_human.py` 的 `find_channels` 是待实现扩展点；没有 Python 环境时，Agent 按 `SKILL.md` 和 `references/trigger-keywords.json` 也能完成触发词匹配。

## 📦 Skill 结构

```text
Human-Handoff/
├── SKILL.md                      # Skill 入口：触发词匹配 → 找渠道 → 交接摘要 → 回复
├── README.md                     # 简体中文说明（本文件）
├── README.en.md                  # English README
├── agents/
│   └── openai.yaml               # UI 元数据与默认提示词
├── commands/
│   └── human-handoff.md          # 斜杠命令薄包装（复制到客户端 commands 目录）
├── references/
│   ├── trigger-keywords.md       # 触发词优先级、高命中示例与边界
│   ├── trigger-keywords.json     # 触发词词表（P0/P1/P2，可直接扩展）
│   ├── quick-hacks.md            # 速转人工邪修玩法大全
│   ├── channel-types.md          # 人工渠道类型、排序与展示要求
│   ├── finder-contract.md        # 渠道查找接口契约（实现前必读）
│   └── handoff-brief.md          # 交接摘要模板与脱敏规则
└── scripts/
    ├── match_triggers.py         # 快速触发词匹配（已实现）
    └── find_human.py             # 找渠道 CLI 框架 + 统一 JSON 返回结构
```

## 🧭 当前状态

- ✅ **触发词快速匹配**：`scripts/match_triggers.py` 已实现，覆盖退款、注销/删号/卸载/退订、投诉/举报、强烈情绪、外国人/语言障碍、明确要人工等高命中表达；诈骗/盗刷等资金安全为 `P0`。
- 🚧 **唯一待实现**：`scripts/find_human.py` 中的 `find_channels(query)`——具体的“找人工客服渠道”逻辑。当前调用返回 `status: "not_implemented"`，不会编造联系方式。按 [`references/finder-contract.md`](references/finder-contract.md) 的契约实现即可。

## ❓ FAQ

**Q：什么叫“用魔法打败魔法，AI 打败 AI”？**
A：把客户挡在门外的是 AI 机器人，它背后是一套“人工兜底规则”。人跟它讲道理没有用，但 Agent 可以把这套规则当字典查——哪个词触发人工、哪个暗号升级处理，全部反查出来替你按下那个开关。它用规则堵你，我们就用它的规则开它的门。

**Q：为什么我说了十遍“转人工”还在跟机器人聊天？**
A：很多系统对“转人工”只给机器人菜单，对退款、投诉、注销、情绪、语言障碍等诉求词才会触发人工兜底。直接组合使用这些高命中表达，或者看 `references/quick-hacks.md`。

**Q：会不会瞎编一个客服电话给我？**
A：不会。渠道必须有 `source_url` 和 `verified_at`，finder 未实现或匹配不到时会明确说明，并提示用户核对官方入口。

**Q：怎么加自己的触发词？**
A：编辑 `references/trigger-keywords.json`，在对应规则的 `keywords` 数组里加词即可，优先级 `P0` > `P1` > `P2`。

**Q：支持英文用户吗？**
A：支持。词表包含 `refund`、`complaint`、`foreigner`、`I don't speak Chinese`、`human agent` 等英文触发词，命中后优先推荐双语渠道。

**Q：这个 Skill 会主动帮我打电话或发消息吗？**
A：不会。任何对外动作（拨号、提交工单、发送消息）都要先展示内容并得到用户确认。

## 🏷️ 关键词

人工客服 · 转人工 · 快速转人工 · 触发词 · 邪修 · AI打败AI · 退款 · 投诉 · 举报 · 注销 · 删号 · 卸载 · 外国人 · 英文客服 · AI Agent Skill · Human Handoff · Customer Service · Live Agent · Fight AI with AI

## ✅ 校验

```bash
python <skill-creator>/scripts/quick_validate.py .
```
