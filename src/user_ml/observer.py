"""Observer facade and optional signal mapping helpers."""

from __future__ import annotations

from typing import Any, Callable, Dict, Optional

from .models import ReactionSample
from .profile import UserReactionProfile


class SignalMapper:
    """
    Maps host-domain signals into a ReactionSample.

    Example for a game:
        mapper = SignalMapper()
        mapper.set_field("reward_delta", lambda s: s["wealth_after"] - s["wealth_before"])
        mapper.set_field("loss_count", lambda s: s.get("deaths", 0))
        sample = mapper.map(raw_dict, event_id="raid")
    """

    def __init__(self) -> None:
        self._fields: Dict[str, Callable[[Any], Any]] = {}

    def set_field(self, name: str, fn: Callable[[Any], Any]) -> None:
        self._fields[name] = fn

    def map(self, raw: Any, event_id: str = "unknown", tick: int = 0) -> ReactionSample:
        kwargs: Dict[str, Any] = {"event_id": event_id, "tick": tick}
        for name, fn in self._fields.items():
            try:
                kwargs[name] = fn(raw)
            except Exception:
                pass
        # Only pass known ReactionSample fields
        allowed = {
            "event_id",
            "tick",
            "reward_delta",
            "loss_count",
            "mood_delta",
            "was_story_chain",
            "was_exploited",
            "extra",
        }
        filtered = {k: v for k, v in kwargs.items() if k in allowed}
        return ReactionSample(**filtered)


class UserObserver:
    """
    High-level entry point: record reactions, expose profile, optional enable flag.
    """

    def __init__(
        self,
        max_samples: int = 128,
        enabled: bool = True,
        profile: Optional[UserReactionProfile] = None,
    ) -> None:
        self.enabled = enabled
        self.profile = profile or UserReactionProfile(max_samples=max_samples)
        self._tick = 0

    def advance_tick(self, n: int = 1) -> None:
        self._tick += n

    @property
    def tick(self) -> int:
        return self._tick

    def record(self, sample: ReactionSample) -> None:
        if not self.enabled:
            return
        if sample.tick == 0:
            sample.tick = self._tick
        self.profile.record(sample)

    def record_from_signals(
        self,
        *,
        event_id: str,
        reward_delta: float = 0.0,
        loss_count: int = 0,
        mood_delta: float = 0.0,
        was_story_chain: bool = False,
        was_exploited: bool = False,
        **extra: Any,
    ) -> ReactionSample:
        sample = ReactionSample(
            event_id=event_id,
            tick=self._tick,
            reward_delta=reward_delta,
            loss_count=loss_count,
            mood_delta=mood_delta,
            was_story_chain=was_story_chain,
            was_exploited=was_exploited,
            extra=dict(extra),
        )
        self.record(sample)
        return sample

    def summary(self) -> Dict[str, Any]:
        p = self.profile
        return {
            "enabled": self.enabled,
            "style": p.style.value,
            "aggression": round(p.aggression, 3),
            "caution": round(p.caution, 3),
            "story_seeking": round(p.story_seeking, 3),
            "exploitation": round(p.exploitation, 3),
            "samples": p.sample_count,
        }
