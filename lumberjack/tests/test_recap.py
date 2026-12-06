"""Recent progress: totals, per-skill gains and grouped problems from the run history."""
import json
import time

from lumberjack import history


def rows(now):
    r = lambda task, ago_h, mins, xp, lv, reason: {"task": task, "place": None, "start": now - ago_h * 3600,
                                                    "minutes": mins, "xp": xp, "levels": lv, "reason": reason}
    return [
        r("prayer", 5, 20, {"prayer": 51192}, {"prayer": [43, 50]}, "reached level 50 in prayer"),
        r("agility", 4, 34, {"agility": 2683}, {}, "died - starting over back where we were [2545, 3545]"),
        r("agility", 3.4, 28, {"agility": 2148}, {}, "died - starting over back where we were [2536, 3547]"),
        r("summoning", 3, 1, {}, {}, "the obelisk won't make a bronze minotaur pouch (4 tries in a row)"),
        r("ranged", 2, 46, {"ranged": 9860, "hitpoints": 3279}, {"ranged": [45, 46]}, "stopped from control panel"),
        r("mining", 40, 60, {"mining": 9000}, {}, "time limit reached"),        # older than 24 h
    ]


def test_summary_totals_and_groups_the_same_problem(monkeypatch, tmp_path):
    now = time.time()
    f = tmp_path / "runs.jsonl"
    f.write_text("\n".join(json.dumps(x) for x in rows(now)) + "\n")
    monkeypatch.setattr(history, "FILE", f)
    h = history.summary(24, now=now)
    assert h["runs"] == 5 and h["minutes"] == 129 and h["total_xp"] == 51192 + 2683 + 2148 + 9860 + 3279
    assert list(h["xp"])[0] == "prayer" and h["levels"] == {"prayer": [43, 50], "ranged": [45, 46]}
    assert h["problems"] == 3
    top = h["reasons"][0]                       # two deaths at different tiles: one line, counted
    assert top == {"task": "agility", "reason": "died - starting over back where we were", "count": 2}
    assert h["reasons"][1]["task"] == "summoning" and h["reasons"][1]["count"] == 1
    assert history.summary(24 * 7, now=now)["runs"] == 6


def test_the_panel_and_phone_show_it(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient
    from lumberjack.web import server
    monkeypatch.setattr(history, "FILE", tmp_path / "none.jsonl")
    c = TestClient(server.app)
    j = c.get("/api/history?hours=12").json()
    assert j["runs"] == 0 and j["resting"] == {} and j["reasons"] == []
    assert "Recent progress" in c.get("/?full").text and "loadRecap" in c.get("/m").text
