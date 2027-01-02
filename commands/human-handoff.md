---
description: 快速转人工：命中退款/投诉/生气/外国人等触发词后，跳过自助流程直接找人工客服并生成交接摘要
argument-hint: 你的问题，例如“我很生气，我要退款”
---

Use the `human-handoff` Agent Skill. Read its `SKILL.md` (in the installed skill directory, or at the repository root next to this `commands/` folder) and follow its workflow:

1. Match the user's message against the trigger keywords in `references/trigger-keywords.json`.
2. If triggered, skip self-service troubleshooting and locate a verified human support channel. Never fabricate contact details; if no reliable channel is available, say so and point to official entry paths.
3. Produce a redacted handoff brief using `references/handoff-brief.md` and reply with the recommended channel(s).

User request:

$ARGUMENTS
