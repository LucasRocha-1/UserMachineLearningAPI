#!/usr/bin/env python3
"""Demo: build a user profile from synthetic reactions."""

from user_ml import ProfileStore, ReactionSample, UserObserver, UserStyle


def main() -> None:
    obs = UserObserver(max_samples=64)

    scenarios = [
        # aggressive success
        dict(event_id="raid", reward_delta=200, loss_count=0, mood_delta=10),
        dict(event_id="raid", reward_delta=150, loss_count=0, mood_delta=5),
        # painful losses → caution
        dict(event_id="ambush", reward_delta=-80, loss_count=3, mood_delta=-25),
        dict(event_id="disease", reward_delta=-40, loss_count=1, mood_delta=-18),
        # story engagement
        dict(event_id="quest_1", reward_delta=50, loss_count=0, mood_delta=8, was_story_chain=True),
        dict(event_id="quest_2", reward_delta=30, loss_count=0, mood_delta=4, was_story_chain=True),
        # exploitation
        dict(event_id="event_x", reward_delta=500, loss_count=0, mood_delta=0, was_exploited=True),
    ]

    for i, kwargs in enumerate(scenarios):
        obs.advance_tick(100)
        obs.record_from_signals(**kwargs)
        print(f"[{i}] after {kwargs['event_id']}: style={obs.profile.style.value} "
              f"agg={obs.profile.aggression:.2f} cau={obs.profile.caution:.2f} "
              f"story={obs.profile.story_seeking:.2f} expl={obs.profile.exploitation:.2f}")

    print("\nSummary:", obs.summary())

    # Persist
    path = "/tmp/user_profile_demo.json"
    ProfileStore.save(obs.profile, path)
    loaded = ProfileStore.load(path)
    print("Reloaded style:", loaded.style.value, "samples:", loaded.sample_count)
    assert loaded.style == obs.profile.style


if __name__ == "__main__":
    main()
