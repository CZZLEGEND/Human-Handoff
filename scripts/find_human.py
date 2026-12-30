#!/usr/bin/env python3
"""
找人工客服（human-handoff）framework entry point.

This script provides:
  - CLI argument parsing and query normalization
  - A stable JSON output envelope for agents
  - A single extension point: find_channels(query)

The concrete channel lookup is intentionally NOT implemented yet.
See references/finder-contract.md for the input/output contract.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from typing import Any


ISSUE_CATEGORIES = {
    "billing",
    "refund",
    "account",
    "security",
    "fraud",
    "complaint",
    "logistics",
    "technical",
    "general",
    "other",
}

# Exit codes
EXIT_OK = 0
EXIT_INVALID_ARGS = 2
EXIT_NOT_IMPLEMENTED = 3
EXIT_ERROR = 4


class FinderNotImplemented(NotImplementedError):
    """Raised while the concrete channel finder has not been implemented."""


def find_channels(query: dict[str, Any]) -> list[dict[str, Any]]:
    """Locate verified human customer-service channels for the given query.

    THIS IS THE MISSING PIECE THAT NEEDS TO BE IMPLEMENTED.

    Contract (see references/finder-contract.md):
      Input: normalized query dict
      Output: list of channel dicts, each with at least:
        id, name, type, contact, source_url, verified_at
      Return [] when no reliable channel matches.
      Raise FinderNotImplemented if the lookup cannot be performed.

    Implementation notes:
      - Only return channels you can attribute to a verifiable official source.
      - Never invent phone numbers, URLs, hours, or emails.
      - Prefer a searchable/structured backend if available; keep the function
        side-effect free with respect to the user (no calls, no messages).
    """
    raise FinderNotImplemented(
        "Concrete human-support channel lookup is not implemented yet. "
        "Implement find_channels(query) according to references/finder-contract.md."
    )


def build_query(args: argparse.Namespace) -> dict[str, Any]:
    preferred = [c.strip().lower() for c in (args.prefer or "").split(",") if c.strip()]
    category = (args.issue_category or "").strip().lower() or None
    if category and category not in ISSUE_CATEGORIES:
        raise ValueError(
            f"Unsupported --issue-category '{category}'. "
            f"Allowed: {', '.join(sorted(ISSUE_CATEGORIES))}"
        )
    return {
        "brand": args.brand,
        "product": args.product,
        "issue": args.issue,
        "issue_category": category,
        "region": args.region,
        "language": args.language,
        "preferred_channels": preferred,
        "customer_tier": args.customer_tier,
    }


def make_envelope(
    status: str,
    query: dict[str, Any],
    channels: list[dict[str, Any]] | None = None,
    notes: str = "",
    next_action: str = "",
) -> dict[str, Any]:
    return {
        "status": status,
        "generated_at": date.today().isoformat(),
        "query": query,
        "channels": channels or [],
        "notes": notes,
        "next_action": next_action,
    }


def run(args: argparse.Namespace) -> tuple[int, dict[str, Any]]:
    try:
        query = build_query(args)
    except ValueError as exc:
        return EXIT_INVALID_ARGS, make_envelope("error", {}, notes=str(exc))

    try:
        channels = find_channels(query)
    except FinderNotImplemented as exc:
        return EXIT_NOT_IMPLEMENTED, make_envelope(
            "not_implemented",
            query,
            notes=str(exc),
            next_action=(
                "Do not invent contact details. Tell the user the channel finder is not "
                "configured yet, and guide them using only verified official entry points."
            ),
        )
    except Exception as exc:  # noqa: BLE001 - framework boundary
        return 1 + EXIT_NOT_IMPLEMENTED, make_envelope(
            "error",
            query,
            notes=f"finder error: {exc}",
            next_action="Report the failure to the user and suggest retrying or locating the official entry manually.",
        )

    if not channels:
        return EXIT_OK, make_envelope(
            "no_match",
            query,
            notes="No verified human-support channel matched the query.",
            next_action=(
                "Ask the user for the brand/region or an official page/app entry; "
                "do not fabricate a channel."
            ),
        )

    return EXIT_OK, make_envelope(
        "ok",
        query,
        channels=channels,
        notes=f"{len(channels)} channel(s) returned by finder.",
    )


def render_text(envelope: dict[str, Any]) -> str:
    lines = [f"status: {envelope['status']}"]
    if envelope.get("notes"):
        lines.append(f"notes: {envelope['notes']}")
    for channel in envelope.get("channels", []):
        lines.append(f"- {channel.get('name', '未命名渠道')} ({channel.get('type', 'unknown')})")
        if channel.get("contact"):
            lines.append(f"  contact: {channel['contact']}")
        if channel.get("source_url"):
            lines.append(f"  source: {channel['source_url']}")
        if channel.get("verified_at"):
            lines.append(f"  verified_at: {channel['verified_at']}")
    if envelope.get("next_action"):
        lines.append(f"next_action: {envelope['next_action']}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Find verified human customer-service channels for a user issue."
    )
    parser.add_argument("--brand", help="Brand / company / service name")
    parser.add_argument("--product", help="Product line or business area")
    parser.add_argument("--issue", required=True, help="Natural-language issue description")
    parser.add_argument(
        "--issue-category",
        help=f"Issue category ({', '.join(sorted(ISSUE_CATEGORIES))})",
    )
    parser.add_argument("--region", help="Region code, e.g. CN, HK, US")
    parser.add_argument("--language", default="zh-CN", help="Language code, default zh-CN")
    parser.add_argument(
        "--prefer",
        default="",
        help="Comma-separated preferred channel types, e.g. chat,phone",
    )
    parser.add_argument("--customer-tier", help="Optional customer tier / membership level")
    parser.add_argument("--json", action="store_true", help="Output JSON envelope")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    exit_code, envelope = run(args)
    if args.json:
        print(json.dumps(envelope, ensure_ascii=False, indent=2))
    else:
        print(render_text(envelope))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
