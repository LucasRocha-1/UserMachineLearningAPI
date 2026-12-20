"""UserReactionProfile: bounded history + scores + style classification."""

from __future__ import annotations

from typing import Callable, Dict, List, Optional, Sequence

from .models import ReactionSample, UserStyle


ClassifierFn = Callable[[float, float, float, float], UserStyle]


def default_classify(agg: float, cau: float, story: float, expl: float) -> UserStyle:
    """Rule-based classifier (mirrors original XenoDirector thresholds)."""
    if expl > 0.45:
        return UserStyle.EXPLOITER
    if story > 0.4:
        return UserStyle.STORY_DRIVEN
    if agg > 0.4 and cau < 0.3:
        return UserStyle.AGGRESSIVE
    if cau > 0.4:
        return UserStyle.CAUTIOUS
    if agg < 0.2 and cau < 0.2:
        return UserStyle.COMFORT_SEEKER
    return UserStyle.BALANCED


class UserReactionProfile:
    """
    Tracks how a user reacts over time.

    - Bounded FIFO history (default 128 samples) for long sessions / saves
    - Continuous scores in [0, 1]
    - Discrete style label
    - Optional custom classifier (e.g. sklearn model wrapper)
    """

    def __init__(self, max_samples: int = 128, classifier: Optional[ClassifierFn] = None) -> None:
        self.max_samples = max(1, int(max_samples))
        self._samples: List[ReactionSample] = []
        self.style: UserStyle = UserStyle.BALANCED
        self.aggression: float = 0.0
        self.caution: float = 0.0
        self.story_seeking: float = 0.0
        self.exploitation: float = 0.0
        self._classifier: ClassifierFn = classifier or default_classify

    # --- public API ---

    def record(self, sample: ReactionSample) -> None:
        self._samples.append(sample)
        if len(self._samples) > self.max_samples:
            self._samples = self._samples[-self.max_samples :]
        self._recalculate()

    def record_many(self, samples: Sequence[ReactionSample]) -> None:
        for s in samples:
            self._samples.append(s)
        if len(self._samples) > self.max_samples:
            self._samples = self._samples[-self.max_samples :]
        self._recalculate()

    def set_classifier(self, fn: ClassifierFn) -> None:
        self._classifier = fn
        self._recalculate()

    def prune_older_than(self, min_tick: int) -> int:
        before = len(self._samples)
        self._samples = [s for s in self._samples if s.tick >= min_tick]
        removed = before - len(self._samples)
        if removed:
            self._recalculate()
        return removed

    def clear(self) -> None:
        self._samples.clear()
        self.aggression = self.caution = self.story_seeking = self.exploitation = 0.0
        self.style = UserStyle.BALANCED

    @property
    def sample_count(self) -> int:
        return len(self._samples)

    @property
    def samples(self) -> Sequence[ReactionSample]:
        return tuple(self._samples)

    def to_dict(self) -> Dict:
        return {
            "style": self.style.value,
            "aggression": self.aggression,
            "caution": self.caution,
            "story_seeking": self.story_seeking,
            "exploitation": self.exploitation,
            "sample_count": self.sample_count,
            "samples": [s.to_dict() for s in self._samples],
            "max_samples": self.max_samples,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "UserReactionProfile":
        profile = cls(max_samples=int(data.get("max_samples", 128)))
        for s in data.get("samples") or []:
            profile._samples.append(ReactionSample.from_dict(s))
        # Prefer stored scores if present, else recalculate
        if profile._samples:
            profile._recalculate()
        else:
            profile.style = UserStyle(data.get("style", "balanced"))
            profile.aggression = float(data.get("aggression", 0))
            profile.caution = float(data.get("caution", 0))
            profile.story_seeking = float(data.get("story_seeking", 0))
            profile.exploitation = float(data.get("exploitation", 0))
        return profile

    # --- scoring (aligned with original mod heuristics) ---

    def _recalculate(self) -> None:
        if not self._samples:
            self.aggression = self.caution = self.story_seeking = self.exploitation = 0.0
            self.style = UserStyle.BALANCED
            return

        agg = cau = story = expl = 0.0
        n = len(self._samples)
        for s in self._samples:
            # Positive reward without losses → aggression-ish success under pressure
            if s.reward_delta > 0 and s.loss_count == 0:
                agg += 0.3
            if s.loss_count > 0:
                cau += 0.4
            if s.mood_delta < -15:
                cau += 0.2
            if s.was_story_chain:
                story += 0.5
            if s.was_exploited:
                expl += 0.6
            # Mild aggression from seeking positive deltas even with risk
            if s.reward_delta > 0 and s.loss_count > 0:
                agg += 0.15

        self.aggression = _clamp01(agg / n)
        self.caution = _clamp01(cau / n)
        self.story_seeking = _clamp01(story / n)
        self.exploitation = _clamp01(expl / n)
        self.style = self._classifier(
            self.aggression, self.caution, self.story_seeking, self.exploitation
        )


def _clamp01(x: float) -> float:
    return 0.0 if x < 0 else 1.0 if x > 1 else float(x)
