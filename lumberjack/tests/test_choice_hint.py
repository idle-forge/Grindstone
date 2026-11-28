"""'Better for your level': a hand-picked choice behind the training route for the level."""
from lumberjack.nav import training
from lumberjack.web import server


def S(**kw):
    return server.Settings(**kw)


def test_copper_at_mining_58_points_at_iron_and_the_switch():
    h = server.choice_hint(S(task="mining", ores=["copper", "tin"]), 58)
    assert "Mining 58" in h and "iron" in h and "x the XP an hour" in h
    assert "Best ore for my Mining level" in h
    assert server.choice_hint(S(task="mining", ores=["copper"], auto_ores=True), 58) is None
    assert server.choice_hint(S(task="mining", ores=["iron"]), 58) is None
    assert server.choice_hint(S(task="mining", ores=["copper"]), 20) is None     # copper is right at 20
    assert server.choice_hint(S(task="mining", ores=["copper"]), None) is None   # no game data: quiet


def test_every_skill_with_a_hand_pick_gets_the_same_check():
    cases = [
        (S(task="woodcutting", trees=["oak", "tree"]), 65, "yew", "Best trees"),
        (S(task="fishing", fish_method="harpoon", auto_fish=False), 96, "karambwan", "Switch method"),
        (S(task="combat", targets=["chicken"]), 50, "ice warrior", "Pick"),
        (S(task="ranged", targets=["cow"]), 47, "ice warrior", "Pick"),
        (S(task="thieving", thieve=["man", "woman"]), 45, "guard", "Pick"),
        (S(task="firemaking", fm_logs=["oak_logs"]), 62, "yew logs", "tick"),
    ]
    for s, lv, better, how in cases:
        h = server.choice_hint(s, lv)
        assert h and better in h and how in h, (s.task, h)
    # already the best (or not on the route at all): nothing to say
    assert server.choice_hint(S(task="woodcutting", trees=["yew"]), 65) is None
    assert server.choice_hint(S(task="woodcutting", trees=["tree"], auto_trees=True), 65) is None
    assert server.choice_hint(S(task="fishing", fish_method="bait"), 96) is None
    assert server.choice_hint(S(task="firemaking", fm_logs=["yew_logs", "oak_logs"]), 62) is None
    assert server.choice_hint(S(task="cooking"), 50) is None                      # picks by level itself


def test_a_tier_counts_by_its_main_choice():
    """trees ['tree'] isn't the oak tier just because that tier also allows plain trees."""
    assert training.better_tier("woodcutting", {"trees": ["tree"]}, 20)[0] == 15
    assert training.better_tier("woodcutting", {"trees": ["oak", "tree"]}, 20) is None


def test_the_hint_is_shown_before_start(monkeypatch):
    monkeypatch.setattr(server, "_levels", lambda: {"mining": 58})
    out = server.preflight(S(task="mining", ores=["copper", "tin"]))
    assert any("Mining 58" in w for w in out["warnings"])
