"""JSON persistence for UserReactionProfile."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Union

from .profile import UserReactionProfile


class ProfileStore:
    """Save / load profiles as JSON files."""

    @staticmethod
    def save(profile: UserReactionProfile, path: Union[str, Path]) -> None:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(profile.to_dict(), f, indent=2, ensure_ascii=False)

    @staticmethod
    def load(path: Union[str, Path]) -> UserReactionProfile:
        path = Path(path)
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return UserReactionProfile.from_dict(data)
