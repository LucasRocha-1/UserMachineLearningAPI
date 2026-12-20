"""Core data types for user reaction learning."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, Optional


class UserStyle(str, Enum):
    BALANCED = "balanced"
    AGGRESSIVE = "aggressive"
    CAUTIOUS = "cautious"
    STORY_DRIVEN = "story_driven"
    COMFORT_SEEKER = "comfort_seeker"
    EXPLOITER = "exploiter"


@dataclass
class ReactionSample:
    """
    One observation after an event / interaction.

    Domain-agnostic metrics (map your game/app signals into these):
      - reward_delta: change in resources / score / wealth
      - loss_count: discrete losses (deaths, failed objectives, churns…)
      - mood_delta: satisfaction / sentiment swing
      - was_story_chain: part of a multi-step narrative
      - was_exploited: user broke / min-maxed the event
      - extra: arbitrary host metrics
    """

    event_id: str = "unknown"
    tick: int = 0
    reward_delta: float = 0.0
    loss_count: int = 0
    mood_delta: float = 0.0
    was_story_chain: bool = False
    was_exploited: bool = False
    extra: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ReactionSample":
        known = {
            "event_id",
            "tick",
            "reward_delta",
            "loss_count",
            "mood_delta",
            "was_story_chain",
            "was_exploited",
            "extra",
        }
        filtered = {k: v for k, v in data.items() if k in known}
        filtered.setdefault("extra", {})
        return cls(**filtered)
