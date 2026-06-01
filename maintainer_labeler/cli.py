from __future__ import annotations

import argparse
import sys

from .labeler import load_json, render_json, render_markdown, suggest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Suggest GitHub issue labels from reviewable JSON rules.")
    parser.add_argument("--rules", required=True, help="Path to JSON rules.")
    parser.add_argument("--issues", required=True, help="Path to JSON issue export.")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        config = load_json(args.rules)
        issues = load_json(args.issues)
        if not isinstance(config, dict) or not isinstance(issues, list):
            raise ValueError("Rules must be a JSON object and issues must be a JSON array.")
        suggestions = suggest(config, issues)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"maintainer-labeler: {exc}\n")

    output = render_markdown(suggestions) if args.format == "markdown" else render_json(suggestions)
    sys.stdout.write(output)
    if not output.endswith("\n"):
        sys.stdout.write("\n")
    return 0
