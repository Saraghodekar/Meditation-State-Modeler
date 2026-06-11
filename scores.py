"""
scores.py — Neuroscience-backed metric definitions for meditation state analysis.

Each metric maps to a real neurological construct observed in contemplative research.
References:
  - Brewer et al. (2011): mPFC/PCC deactivation in experienced meditators (DMN suppression)
  - Lutz et al. (2008): Attentional blink reduction in focused-attention practitioners
  - Farb et al. (2007): Interoceptive awareness and present-moment body sensation (insula activation)
  - Desbordes et al. (2012): Amygdala reactivity reduction after MBSR (equanimity)
"""

from dataclasses import dataclass


@dataclass
class MetricDefinition:
    name: str
    key: str
    description: str
    high_signal: list[str]   # linguistic markers indicating a high score
    low_signal: list[str]    # linguistic markers indicating a low score
    citation: str
    score_range: tuple[int, int] = (0, 10)


METRICS: list[MetricDefinition] = [
    MetricDefinition(
        name="DMN Suppression",
        key="dmn_suppression",
        description=(
            "The default mode network (DMN) — centered on the medial prefrontal cortex and "
            "posterior cingulate cortex — drives self-referential thought, mind-wandering, and "
            "rumination. Experienced meditators show reduced DMN activity during practice. "
            "High scores indicate less self-referential, past/future-oriented language."
        ),
        high_signal=[
            "present-tense sensory descriptions",
            "minimal use of 'I' in evaluative or narrative contexts",
            "no rumination on past events or worry about future",
            "observation without labeling or judgment",
        ],
        low_signal=[
            "frequent 'I' statements in narrative or evaluative contexts",
            "references to past regrets or future worries",
            "self-comparison or identity-focused language",
            "mental storylines or internal monologue",
        ],
        citation="Brewer et al. (2011). Meditation experience is associated with differences in default mode network activity. PNAS.",
    ),
    MetricDefinition(
        name="Attentional Stability",
        key="attentional_stability",
        description=(
            "Focused-attention meditation strengthens the ability to sustain attention and "
            "reduces attentional blink — the gap where a second stimulus is missed. This "
            "manifests in writing as coherence, sustained focus on one subject, and minimal "
            "associative jumping between unrelated ideas."
        ),
        high_signal=[
            "writing stays on one topic or sensory thread",
            "sentences build on each other logically",
            "minimal topic-switching or associative tangents",
            "calm, unhurried pacing in language",
        ],
        low_signal=[
            "rapid shifts between unrelated topics",
            "fragmented sentences or incomplete thoughts",
            "racing or scattered quality to the writing",
            "multiple trains of thought competing at once",
        ],
        citation="Lutz et al. (2008). Attention regulation and monitoring in meditation. Trends in Cognitive Sciences.",
    ),
    MetricDefinition(
        name="Interoceptive Awareness",
        key="interoceptive_awareness",
        description=(
            "Mindfulness training increases activation in the insula, the cortical region "
            "responsible for processing internal body signals — breath, heartbeat, temperature, "
            "tension. High interoceptive awareness shows up as body-anchored, sensation-specific "
            "language rather than abstract or cognitive language."
        ),
        high_signal=[
            "references to breath, heartbeat, or physical sensations",
            "body-part specific language (chest, belly, hands, shoulders)",
            "temperature, pressure, or texture descriptions",
            "grounded, physical quality to descriptions",
        ],
        low_signal=[
            "purely abstract or conceptual language",
            "no reference to physical sensations",
            "language lives entirely in the head / cognitive domain",
            "disconnected from somatic experience",
        ],
        citation="Farb et al. (2007). Attending to the present: mindfulness meditation reveals distinct neural modes of self-reference. SCAN.",
    ),
    MetricDefinition(
        name="Equanimity",
        key="equanimity",
        description=(
            "MBSR training reduces amygdala reactivity to emotional stimuli even outside formal "
            "practice — a trait-level shift toward equanimity. In writing, this appears as "
            "emotional acknowledgment without reactivity: feelings are noted but not amplified, "
            "resisted, or catastrophized."
        ),
        high_signal=[
            "emotions named neutrally without dramatization",
            "acceptance language ('I noticed', 'there was', 'it passed')",
            "non-judgmental tone toward both pleasant and unpleasant experiences",
            "stability in tone even when describing difficulty",
        ],
        low_signal=[
            "strong emotional reactivity or urgency in language",
            "resistance language ('I can't stand', 'I hate', 'why does this always')",
            "catastrophizing or amplification of experience",
            "swings between elation and despair",
        ],
        citation="Desbordes et al. (2012). Effects of mindful-attention and compassion meditation training on amygdala response. Frontiers in Human Neuroscience.",
    ),
]

METRIC_KEYS = [m.key for m in METRICS]


def get_metric(key: str) -> MetricDefinition | None:
    return next((m for m in METRICS if m.key == key), None)


def build_scoring_prompt(journal_text: str) -> str:
    """
    Builds the prompt sent to Claude for analysis.
    Returns structured instructions for scoring all four metrics.
    """
    metric_blocks = []
    for m in METRICS:
        high = "\n    ".join(f"- {s}" for s in m.high_signal)
        low = "\n    ".join(f"- {s}" for s in m.low_signal)
        metric_blocks.append(
            f"""### {m.name} (key: "{m.key}")
  {m.description}

  HIGH score signals:
    {high}

  LOW score signals:
    {low}"""
        )

    metrics_text = "\n\n".join(metric_blocks)

    return f"""You are a neuroscience-informed meditation analyst. Analyze the following post-meditation free-write and score it on four metrics derived from contemplative neuroscience research.

For each metric, provide:
1. A score from 0-10
2. A 1-2 sentence rationale citing specific language from the text
3. One concrete observation about what the text reveals

Return ONLY a JSON object with this exact structure, no preamble:
{{
  "dmn_suppression": {{
    "score": <int 0-10>,
    "rationale": "<string>",
    "observation": "<string>"
  }},
  "attentional_stability": {{
    "score": <int 0-10>,
    "rationale": "<string>",
    "observation": "<string>"
  }},
  "interoceptive_awareness": {{
    "score": <int 0-10>,
    "rationale": "<string>",
    "observation": "<string>"
  }},
  "equanimity": {{
    "score": <int 0-10>,
    "rationale": "<string>",
    "observation": "<string>"
  }},
  "overall_summary": "<2-3 sentence synthesis of the session>"
}}

---

METRIC DEFINITIONS:

{metrics_text}

---

FREE-WRITE TEXT:
\"\"\"{journal_text}\"\"\"
"""