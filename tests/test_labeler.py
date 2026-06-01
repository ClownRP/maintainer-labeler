import json
import unittest

from maintainer_labeler.labeler import render_json, render_markdown, suggest


class LabelerTests(unittest.TestCase):
    def test_suggests_matching_labels(self):
        config = {
            "default": {"labels": ["needs-triage"], "priority": "normal"},
            "rules": [
                {
                    "name": "crash reports",
                    "match": ["crash", "traceback"],
                    "labels": ["bug", "needs-repro"],
                    "priority": "high",
                }
            ],
        }
        issues = [{"number": 7, "title": "Crash on launch", "body": "Traceback in config loader"}]
        suggestion = suggest(config, issues)[0]
        self.assertEqual(suggestion.issue_number, 7)
        self.assertEqual(suggestion.priority, "high")
        self.assertIn("bug", suggestion.labels)
        self.assertIn("crash reports", suggestion.matched_rules)

    def test_default_when_no_rule_matches(self):
        suggestions = suggest({"default": {"labels": ["needs-info"]}, "rules": []}, [{"title": "Question"}])
        self.assertEqual(suggestions[0].labels, ("needs-info",))
        self.assertEqual(suggestions[0].priority, "normal")

    def test_renders_json_and_markdown(self):
        suggestions = suggest({"rules": []}, [{"number": 1, "title": "Question"}])
        self.assertEqual(json.loads(render_json(suggestions))[0]["issue_number"], 1)
        self.assertIn("| #1 |", render_markdown(suggestions))


if __name__ == "__main__":
    unittest.main()
