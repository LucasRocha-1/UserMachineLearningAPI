"""UserMachineLearningAPI — reaction profiling and user style classification."""

from .models import ReactionSample, UserStyle
from .profile import UserReactionProfile
from .observer import UserObserver, SignalMapper
from .store import ProfileStore

__all__ = [
    "ReactionSample",
    "UserStyle",
    "UserReactionProfile",
    "UserObserver",
    "SignalMapper",
    "ProfileStore",
]

__version__ = "1.0.0"
