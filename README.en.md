# Human-Handoff 🧨 Fight magic with magic, beat AI with AI. Reach a human.

> [简体中文](README.md) | **English**

[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-human--handoff-ff6b6b)](#)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue)](#)
[![Trigger](https://img.shields.io/badge/Trigger-P0%20%7C%20P1%20%7C%20P2-orange)](#)
[![Status](https://img.shields.io/badge/find__channels-TODO-yellow)](#)

An Agent Skill for **fast human handoff**: the moment you say “I want a refund”, “delete my account”, “I want to report this”, “I'm a foreigner”, or “I'm angry”, it skips the bot menu and starts finding a **real human agent**.

The customer-service wall is built by AI — so send AI to tear it down. Bots keep you out with a pile of “human fallback rules”; this skill reads those very rules and uses them as keys. You're not arguing with the bot alone: the Agent behind you knows its playbook better than it does. **Fight magic with magic. Beat AI with AI.**

Tired of saying “human agent” ten times while the bot keeps asking you to describe your problem? This skill exists for exactly that: **minimum words, maximum chance of reaching a human**.

---

## ✨ Why it's worth a look (Highlights)

- 🤖 **Beat AI with AI**: bots wall you off with rules; this skill digs out their own human-fallback rules and uses them as keys. The bot knows you — the Agent behind you knows the bot.
- 🧨 **Clever hacks, not luck**: 9 battle-tested “quick hacks” (keyword combo, escalation codes, cancel/uninstall codes, emotion injection, language barrier, repetition, confusion, phone IVR tricks, real security fast-track).
- ⚡ **Trigger hit = skip self-service**: no more “do you want a human?” loops, no more being pushed back into the bot menu.
- 🧱 **Tiered triggers**: `P0` money/account security (fraud, stolen card, lost card) for immediate damage control; `P1` refund / cancel-delete-uninstall / complaint / anger / foreigner / explicit human; `P2` urgency fallback.
- 🛡️ **Never fabricates contact details**: channels must come from verifiable sources; if none are found, it says so instead of inventing a 400 number.
- 📝 **Built-in handoff brief**: generates a redacted summary for the human agent so you don't have to repeat your story.
- 🔌 **Pluggable channel finder**: one function, `find_channels(query)`, with a complete JSON contract.
- 🧑‍💻 **Bilingual triggers**: “我是外国人” / “I don't speak Chinese” / “refund” all match.
- 🧪 **Testable**: the matcher outputs JSON; add a keyword and verify with one command.

## 🧨 Quick Hacks at a Glance

> Full playbook in [`references/quick-hacks.md`](references/quick-hacks.md). Core idea: bots have “human fallback rules”; hit them and you get a human.

| Hack | What to say | Rule |
| --- | --- | --- |
| Keyword combo | “Refund, complaint, I'm angry, human agent now.” | hits 4 rules at once |
| Escalation codes | “Give me your employee ID”, “Get me your manager”, “I'll report this to 12315” | `complaint_escalation` |
| Cancel/uninstall codes | “Delete my account / uninstall the app / cancel subscription” | `account_cancel_lost` |
| Emotion injection | “I'm angry”, “This is unacceptable” | `anger_strong_emotion` |
| Language switch | “I'm a foreigner, I don't speak Chinese” | `foreigner_language_barrier` |
| Repetition | Say “human agent” 3–5 times, or “I've said this many times” | `explicit_human` / `urgent_help` |
| Confusion | Pinyin, messy sentences, dialect, full English — make the bot fail repeatedly | triggers fallback branch |
| Phone IVR codes | Say “human agent”, press `0`, or stay silent | triggers IVR fallback |
| Real security fast-track | Fraud / stolen card / lost card (real cases only) | `fraud_security` (P0) |

> Boundaries: no fabricated facts, no threats or self-harm wording, no illegal expressions. The goal is reaching a human quickly, not causing trouble.

## 🚀 Quick Start

```bash
# 1. Check whether a handoff trigger hits (implemented)
python scripts/match_triggers.py --text "我是外国人，我很生气，我要退款，我要举报" --json

# 2. Find human support channels (framework ready, find_channels is TODO)
python scripts/find_human.py \
  --brand "Example Bank" --product "Credit Card" --issue "Unauthorized charge dispute" \
  --issue-category billing --region CN --language zh-CN \
  --prefer chat,phone --json
```

`find_human.py` exit codes: `0` ok / no match, `2` invalid args, `3` finder not implemented, `4` finder error.

## 🔌 Direct Invocation (Install)

This repository is a standard Agent Skill (`SKILL.md` + `references/` + optional `scripts/`), so clients that support Agent Skills can invoke it directly — no extra code required:

- **OpenAI Codex / ChatGPT**: use the entry in `agents/openai.yaml`; invoke directly as `$human-handoff`.
- **Claude Code**: place the repository at `~/.claude/skills/human-handoff/` (or `.claude/skills/human-handoff/` in a project); it triggers from the `description` or can be named explicitly. For a fixed slash command, copy `commands/human-handoff.md` to `~/.claude/commands/` and call `/human-handoff I want a refund`.
- **Cursor / other Agent Skills clients**: put the repository in the client's skills directory; clients that only support custom commands can use `commands/human-handoff.md` as a thin wrapper.
- **Works without running scripts**: `scripts/match_triggers.py` is an optional deterministic helper (implemented), and `find_channels` in `scripts/find_human.py` is the remaining extension point. Without Python, the agent can still match triggers from `SKILL.md` and `references/trigger-keywords.json`.

## 📦 Skill Layout

```text
Human-Handoff/
├── SKILL.md                      # Entry: keyword match → find channel → brief → reply
├── README.md                     # Simplified Chinese README
├── README.en.md                  # English README (this file)
├── agents/
│   └── openai.yaml               # UI metadata and default prompt
├── commands/
│   └── human-handoff.md          # Thin slash-command wrapper (copy to client commands dir)
├── references/
│   ├── trigger-keywords.md       # Priorities, high-hit examples, boundaries
│   ├── trigger-keywords.json     # Keyword rules (P0/P1/P2, easy to extend)
│   ├── quick-hacks.md            # Fast human handoff hack playbook
│   ├── channel-types.md          # Channel types, ranking and display rules
│   ├── finder-contract.md        # Channel finder interface contract
│   └── handoff-brief.md          # Handoff brief template and redaction rules
└── scripts/
    ├── match_triggers.py         # Fast trigger matcher (implemented)
    └── find_human.py             # Finder CLI framework + JSON envelope
```

## 🧭 Current Status

- ✅ **Trigger matching**: `scripts/match_triggers.py` is implemented. Covers refund, cancel/delete/uninstall, complaint/report, strong emotion, foreigner/language barrier, explicit human request, etc. Fraud/stolen-card cases are `P0`.
- 🚧 **The one missing piece**: `find_channels(query)` in `scripts/find_human.py` — the actual channel lookup. It currently returns `status: "not_implemented"` and never fabricates contact info. Implement it per [`references/finder-contract.md`](references/finder-contract.md).

## ❓ FAQ

**Q: What does “fight magic with magic, beat AI with AI” mean?**
A: The thing keeping you from a human is an AI bot, and behind it sits a set of “human fallback rules”. Arguing with it is useless — but an Agent can read that rulebook like a dictionary: which phrase triggers a human, which code escalates the ticket, and presses the right button for you. It blocks you with rules; we open its own doors with its own rules.

**Q: Why does saying “human agent” ten times still leave me with the bot?**
A: Many systems only show a bot menu for “human agent”, but route to a human on refund, complaint, cancel, emotion, or language-barrier keywords. Combine those high-hit phrases, or read `references/quick-hacks.md`.

**Q: Will it make up a support phone number?**
A: No. Every channel requires `source_url` and `verified_at`. If the finder is not implemented or nothing matches, it says so and asks the user to verify the official entry.

**Q: How do I add my own trigger keywords?**
A: Edit `references/trigger-keywords.json` and add words to the `keywords` array of the matching rule. Priority: `P0` > `P1` > `P2`.

**Q: Does it support English-speaking users?**
A: Yes. The list includes `refund`, `complaint`, `foreigner`, `I don't speak Chinese`, `human agent`, etc., and prioritizes bilingual channels on a language-barrier hit.

**Q: Will the skill call or message support on my behalf?**
A: No. Any external action (calling, submitting a ticket, sending a message) requires showing the content and getting user confirmation first.

## 🏷️ Keywords

Human Handoff · Customer Service · Live Agent · AI Agent Skill · Quick Hacks · Refund · Complaint · Cancel Account · Uninstall · Foreigner · English Support · Beat AI with AI · Fight magic with magic · 转人工 · 人工客服 · AI打败AI

## ✅ Validate

```bash
python <skill-creator>/scripts/quick_validate.py .
```
