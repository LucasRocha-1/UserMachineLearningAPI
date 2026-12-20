"""Tests for UserMachineLearningAPI."""

from user_ml import ProfileStore, ReactionSample, UserObserver, UserReactionProfile, UserStyle


def test_bounded_history():
    p = UserReactionProfile(max_samples=5)
    for i in range(12):
        p.record(ReactionSample(event_id=str(i), tick=i))
    assert p.sample_count == 5
    assert p.samples[0].event_id == "7"


def test_style_cautious():
    p = UserReactionProfile()
    for _ in range(5):
        p.record(ReactionSample(loss_count=2, mood_delta=-20, reward_delta=-10))
    assert p.caution > 0.3
    assert p.style in (UserStyle.CAUTIOUS, UserStyle.BALANCED)


def test_style_exploiter():
    p = UserReactionProfile()
    for _ in range(6):
        p.record(ReactionSample(was_exploited=True, reward_delta=100))
    assert p.exploitation > 0.4
    assert p.style == UserStyle.EXPLOITER


def test_observer_and_store(tmp_path):
    obs = UserObserver()
    obs.record_from_signals(event_id="e1", reward_delta=10, loss_count=0)
    obs.record_from_signals(event_id="e2", loss_count=1, mood_delta=-20)
    path = tmp_path / "p.json"
    ProfileStore.save(obs.profile, path)
    loaded = ProfileStore.load(path)
    assert loaded.sample_count == 2
