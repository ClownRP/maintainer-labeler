from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Rule:
    name: str
    patterns: tuple[str, ...]
    labels: tuple[str, ...]
    priority: str | None = None


@dataclass(frozen=True)
class Suggestion:
    issue_number: int | None
    title: str
    labels: tuple[str, ...]
    priority: str
    matched_rules: tuple[str, ...]

    def as_dict(self) -> dict[str, Any]:
        return {
            "issue_number": self.issue_number,
            "title": self.title,
            "labels": list(self.labels),
            "priority": self.priority,
            "matched_rules": list(self.matched_rules),
        }


def load_json(path: str | Path) -> Any:
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def parse_rules(config: dict[str, Any]) -> tuple[tuple[str, ...], str, list[Rule]]:
    default = config.get("default") or {}
    default_labels = tuple(default.get("labels") or ["needs-triage"])
    default_priority = str(default.get("priority") or "normal")
    rules = []
    for index, item in enumerate(config.get("rules") or [], start=1):
        patterns = tuple(str(value) for value in item.get("match") or [])
        labels = tuple(str(value) for value in item.get("labels") or [])
        if not patterns or not labels:
            raise ValueError(f"Rule {index} must include non-empty match and labels arrays.")
        rules.append(
            Rule(
                name=str(item.get("name") or f"rule-{index}"),
                patterns=patterns,
                labels=labels,
                priority=str(item["priority"]) if item.get("priority") else None,
            )
        )
    return default_labels, default_priority, rules


def suggest_for_issue(issue: dict[str, Any], default_labels: tuple[str, ...], default_priority: str, rules: list[Rule]) -> Suggestion:
    title = str(issue.get("title") or "")
    body = str(issue.get("body") or "")
    haystack = f"{title}\n{body}"
    labels = list(default_labels)
    priority = default_priority
    matched_rules: list[str] = []

    for rule in rules:
        if any(re.search(pattern, haystack, flags=re.IGNORECASE) for pattern in rule.patterns):
            matched_rules.append(rule.name)
            for label in rule.labels:
                if label not in labels:
                    labels.append(label)
            if rule.priority:
                priority = rule.priority

    number = issue.get("number")
    return Suggestion(
        issue_number=int(number) if isinstance(number, int) else None,
        title=title,
        labels=tuple(labels),
        priority=priority,
        matched_rules=tuple(matched_rules),
    )


def suggest(config: dict[str, Any], issues: list[dict[str, Any]]) -> list[Suggestion]:
    default_labels, default_priority, rules = parse_rules(config)
    return [suggest_for_issue(issue, default_labels, default_priority, rules) for issue in issues]


def render_json(suggestions: list[Suggestion]) -> str:
    return json.dumps([item.as_dict() for item in suggestions], indent=2, sort_keys=True)


def render_markdown(suggestions: list[Suggestion]) -> str:
    lines = [
        "| Issue | Priority | Labels | Matched rules |",
        "| --- | --- | --- | --- |",
    ]
    for suggestion in suggestions:
        issue = f"#{suggestion.issue_number}" if suggestion.issue_number is not None else suggestion.title
        labels = ", ".join(suggestion.labels)
        rules = ", ".join(suggestion.matched_rules) if suggestion.matched_rules else "default"
        lines.append(f"| {issue} | {suggestion.priority} | {labels} | {rules} |")
    return "\n".join(lines)
