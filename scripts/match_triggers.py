#!/usr/bin/env python3
"""Fast trigger-keyword matcher for quick human handoff.

Usage:
    python scripts/match_triggers.py --text "我要投诉，要求退款" --json
    python scripts/match_triggers.py --text "怎么修改密码"
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


DEFAULT_RULES_PATH = Path(__file__).resolve().parent.parent / "references" / "trigger-keywords.json"
PRIORITY_ORDER = {"P0": 0, "P1": 1, "P2": 2}


def load_rules(path: Path | None = None) -> list[dict[str, Any]]:
    rules_path = path or DEFAULT_RULES_PATH
    with rules_path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    return data.get("rules", [])


def match_triggers(text: str, rules: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Return matched trigger rules for the user utterance, ordered by priority."""
    normalized = (text or "").lower()
    matched: list[dict[str, Any]] = []

    for rule in rules if rules is not None else load_rules():
        hits = [kw for kw in rule.get("keywords", []) if kw.lower() in normalized]
        if not hits:
            continue
        matched.append(
            {
                "rule_id": rule["id"],
                "priority": rule.get("priority", "P2"),
                "action": rule.get("action", "human"),
                "label": rule.get("label", ""),
                "matched_keywords": hits,
                "response_hint": rule.get("response_hint", ""),
            }
        )

    matched.sort(key=lambda r: PRIORITY_ORDER.get(r["priority"], 99))
    top_priority = matched[0]["priority"] if matched else None
    return {
        "text": text,
        "triggered": bool(matched),
        "priority": top_priority,
        "action": matched[0]["action"] if matched else None,
        "rules": matched,
    }


def render_text(result: dict[str, Any]) -> str:
    if not result["triggered"]:
        return "triggered: false"
    lines = [f"triggered: true", f"priority: {result['priority']}", f"action: {result['action']}"]
    for rule in result["rules"]:
        lines.append(
            f"- [{rule['priority']}] {rule['rule_id']} ({rule['label']}) "
            f"matched: {', '.join(rule['matched_keywords'])}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Match quick-handoff trigger keywords.")
    parser.add_argument("--text", required=True, help="User utterance to inspect")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args(argv)

    result = match_triggers(args.text)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(render_text(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
