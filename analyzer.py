"""
analyzer.py — Calls the Anthropic API to score a meditation free-write.

Sends the journal text + scoring rubric to Claude, parses the structured
JSON response, and returns a SessionResult with all four metric scores.
"""

import json
import os
from dataclasses import dataclass
from datetime import datetime

import anthropic

from scores import METRIC_KEYS, build_scoring_prompt


@dataclass
class MetricScore:
    key: str
    score: int          # 0-10
    rationale: str
    observation: str


@dataclass
class SessionResult:
    session_id: str | None      # assigned after DB write
    timestamp: datetime
    journal_text: str
    scores: dict[str, MetricScore]
    overall_summary: str
    duration_minutes: int | None = None

    def average_score(self) -> float:
        return sum(m.score for m in self.scores.values()) / len(self.scores)

    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "timestamp": self.timestamp.isoformat(),
            "journal_text": self.journal_text,
            "duration_minutes": self.duration_minutes,
            "overall_summary": self.overall_summary,
            "average_score": round(self.average_score(), 2),
            "scores": {
                key: {
                    "score": m.score,
                    "rationale": m.rationale,
                    "observation": m.observation,
                }
                for key, m in self.scores.items()
            },
        }


class MeditationAnalyzer:
    def __init__(self):
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "ANTHROPIC_API_KEY not found. "
                "Add it to your .env file: ANTHROPIC_API_KEY=sk-ant-..."
            )
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-sonnet-4-5"

    def analyze(self, journal_text: str, duration_minutes: int | None = None) -> SessionResult:
        """
        Analyze a post-meditation free-write and return a SessionResult.

        Args:
            journal_text: Raw free-write text from the user.
            duration_minutes: Optional session duration for context.

        Returns:
            SessionResult with scores for all four metrics.

        Raises:
            ValueError: If the API response can't be parsed as valid JSON.
            anthropic.APIError: If the API call fails.
        """
        if not journal_text or not journal_text.strip():
            raise ValueError("Journal text cannot be empty.")

        prompt = build_scoring_prompt(journal_text)

        message = self.client.messages.create(
            model=self.model,
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}],
        )

        raw = message.content[0].text.strip()
        parsed = self._parse_response(raw)
        scores = self._extract_scores(parsed)

        return SessionResult(
            session_id=None,
            timestamp=datetime.now(),
            journal_text=journal_text,
            scores=scores,
            overall_summary=parsed.get("overall_summary", ""),
            duration_minutes=duration_minutes,
        )

    def _parse_response(self, raw: str) -> dict:
        """Strip markdown fences if present and parse JSON."""
        clean = raw
        if raw.startswith("```"):
            lines = raw.split("\n")
            clean = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])

        try:
            return json.loads(clean)
        except json.JSONDecodeError as e:
            raise ValueError(
                f"Could not parse API response as JSON.\n"
                f"Raw response:\n{raw}\n"
                f"Error: {e}"
            )

    def _extract_scores(self, parsed: dict) -> dict[str, MetricScore]:
        """Build MetricScore objects from the parsed JSON response."""
        scores = {}
        for key in METRIC_KEYS:
            if key not in parsed:
                raise ValueError(f"Missing metric '{key}' in API response.")
            block = parsed[key]
            scores[key] = MetricScore(
                key=key,
                score=int(block["score"]),
                rationale=block["rationale"],
                observation=block["observation"],
            )
        return scores