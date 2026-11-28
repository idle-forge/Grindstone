"""'Better for your level': a hand-picked choice behind the training route for the level."""
from lumberjack.nav import training
from lumberjack.web import server


def S(**kw):
    return server.Settings(**kw)


def test_copper_at_mining_58_points_at_iron_and_the_switch():
    h = server.choice_hint(S(task="mining", ores=["copper", "tin"], auto_ores=False), 58)
    assert "Mining 58" in h and "iron" in h and "x the XP an hour" in h
    assert "Best ore for my Mining level" in h
    assert server.choice_hint(S(task="mining", ores=["copper"], auto_ores=True), 58) is None
    assert server.choice_hint(S(task="mining", ores=["iron"], auto_ores=False), 58) is None
    assert server.choice_hint(S(task="mining", ores=["copper"], auto_ores=False), 20) is None     # copper is right at 20
    assert server.choice_hint(S(task="mining", ores=["copper"], auto_ores=False), None) is None   # no game data: quiet


def test_every_skill_with_a_hand_pick_gets_the_same_check():
    cases = [
        (S(task="woodcutting", trees=["oak", "tree"], auto_trees=False), 65, "yew", "Best trees"),
        (S(task="fishing", fish_method="harpoon", auto_fish=False), 96, "karambwan", "Switch method"),
        (S(task="combat", targets=["chicken"], auto_targets=False), 50, "ice warrior", "Best targets"),
        (S(task="ranged", targets=["cow"], auto_targets=False), 47, "ice warrior", "Best targets"),
        (S(task="thieving", thieve=["man", "woman"], auto_targets=False), 45, "guard", "Best targets"),
        (S(task="firemaking", fm_logs=["oak_logs"], spawn_tools=False), 62, "yew logs", "tick"),
    ]
    for s, lv, better, how in cases:
        h = server.choice_hint(s, lv)
        assert h and better in h and how in h, (s.task, h)
    # already the best (or not on the route at all): nothing to say
    assert server.choice_hint(S(task="woodcutting", trees=["yew"], auto_trees=False), 65) is None
    assert server.choice_hint(S(task="woodcutting", trees=["tree"], auto_trees=True), 65) is None
    assert server.choice_hint(S(task="fishing", fish_method="bait", auto_fish=False), 96) is None
    assert server.choice_hint(S(task="firemaking", fm_logs=["yew_logs", "oak_logs"], spawn_tools=False), 62) is None
    assert server.choice_hint(S(task="cooking"), 50) is None                      # picks by level itself


def test_a_tier_counts_by_its_main_choice():
    """trees ['tree'] isn't the oak tier just because that tier also allows plain trees."""
    assert training.better_tier("woodcutting", {"trees": ["tree"]}, 20)[0] == 15
    assert training.better_tier("woodcutting", {"trees": ["oak", "tree"]}, 20) is None


def test_the_hint_is_shown_before_start(monkeypatch):
    monkeypatch.setattr(server, "_levels", lambda: {"mining": 58})
    out = server.preflight(S(task="mining", ores=["copper", "tin"], auto_ores=False))
    assert any("Mining 58" in w for w in out["warnings"])
    out = server.preflight(S(task="mining", ores=["copper", "tin"]))            # the default: by level
    assert not any("Mining 58" in w for w in out["warnings"])


def test_most_suitable_for_my_level_is_the_default_everywhere():
    s = S()
    assert s.auto_trees and s.auto_fish and s.auto_ores and s.auto_targets
    for task, lv, want in (("mining", 58, ("ores", ["iron"])), ("woodcutting", 65, ("trees", ["yew"])),
                           ("fishing", 96, ("fish_method", "karambwan")), ("combat", 50, ("targets", ["ice_warrior"])),
                           ("ranged", 47, ("targets", ["ice_warrior"])), ("thieving", 45, ("thieve", ["guard"]))):
        place, over, nxt = training.start_for(task, S(task=task).model_dump(), lv)
        assert place and over[want[0]] == want[1], task
    # a hand pick still wins once the box is unticked...
    place, over, _ = training.start_for("mining", S(task="mining", ores=["copper"], auto_ores=False).model_dump(), 58)
    assert place == "★ Varrock east mine" and over == {}
    # ...and without game data (no level) the pick decides, as before
    place, over, _ = training.start_for("combat", S(task="combat", targets=["cow"]).model_dump(), None)
    assert place == "★ Lumbridge cows" and over == {}


def test_settings_saved_before_the_change_are_switched_over_once(monkeypatch, tmp_path):
    import json
    cfg = tmp_path / "settings.json"
    monkeypatch.setattr(server, "CONFIG", cfg)
    old = S(task="mining", ores=["copper"]).model_dump()
    old.update(auto_ores=False, auto_trees=False, auto_fish=False)
    old.pop("defaults_v"); old.pop("auto_targets")
    cfg.write_text(json.dumps(old))
    s = server.load_settings()
    assert s.auto_ores and s.auto_trees and s.auto_fish and s.auto_targets and s.ores == ["copper"]
    server.save_settings(s.model_copy(update={"auto_ores": False}))          # unticked afterwards: stays off
    assert not server.load_settings().auto_ores
