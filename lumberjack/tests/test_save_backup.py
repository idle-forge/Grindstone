"""Automatic character backups: copied, pruned, protected against a reset, restored safely."""
import json

import pytest

from lumberjack import save_backup as B


def write_save(root, xp=1_000_000, name="hero"):
    for f in B.FOLDERS:
        (root / f).mkdir(parents=True, exist_ok=True)
    skills = [{"id": str(i), "static": "50", "dynamic": "50", "experience": str(xp / 24)} for i in range(24)]
    (root / "players" / f"{name}.json").write_text(json.dumps({"skills": skills}))
    (root / "eco" / "prices.json").write_text("{}")


@pytest.fixture
def env(monkeypatch, tmp_path):
    monkeypatch.setattr(B, "DIR", tmp_path / "backups")
    game = tmp_path / "game"
    write_save(game)
    return game


def test_a_backup_copies_the_save_and_skips_an_unchanged_one(env):
    path, what = B.backup("test", src=env, now=1_700_000_000)
    assert path and (path / "players" / "hero.json").is_file() and (path / "eco" / "prices.json").is_file()
    assert B.status()["recent"][0]["levels"] == {"hero": 24 * 50}
    again, what = B.backup("test", src=env, now=1_700_000_100)
    assert again is None and "nothing changed" in what and B.status()["count"] == 1
    assert json.loads((env / "players" / "hero.json").read_text())["skills"]      # the game's file is untouched


def test_a_half_written_or_missing_save_is_not_backed_up(env, monkeypatch, tmp_path):
    monkeypatch.setattr(B.time, "sleep", lambda s: None)
    (env / "players" / "hero.json").write_text('{"skills": [')
    assert B.backup("test", src=env)[0] is None
    path, what = B.backup("test", src=tmp_path / "nowhere")
    assert path is None and "no character save" in what


def test_a_reset_character_never_pushes_out_the_good_backup(env, caplog):
    good, _ = B.backup("test", src=env, now=1_700_000_000)
    write_save(env, xp=0)                                  # the game came back with a new character
    with caplog.at_level("WARNING", "backup"):
        B.backup("test", src=env, now=1_700_003_600)
    assert (good / B.PROTECT).exists() and "far less XP" in caplog.text
    for i in range(B.KEEP_RECENT + 15):                    # many more backups, 40 days on
        write_save(env, xp=1000 + i)
        B.backup("test", src=env, now=1_700_003_600 + 40 * 86400 + i * 60)
    assert good.exists() and B.status()["count"] <= B.KEEP_RECENT + 2


def test_restore_puts_the_save_back_and_backs_up_what_was_there(env):
    good, _ = B.backup("test", src=env, now=1_700_000_000)
    write_save(env, xp=5)
    assert "close the game" in B.restore(good.name, dst=env, running=True)          # never under a live server
    assert B.restore("../../etc", dst=env, running=False) == "that backup doesn't exist"
    assert B.restore(good.name, dst=env, running=False) is None
    assert B.player_xp(env)["hero"] == 1_000_000
    assert any(B.player_xp(p).get("hero") == 5 for p in B.backups())             # the replaced save was kept
    assert not list(env.glob("*.grindstone-*"))


def test_the_panel_lists_backups(env, monkeypatch):
    from fastapi.testclient import TestClient
    from lumberjack.web import server
    monkeypatch.setattr(B, "source", lambda: env)
    c = TestClient(server.app)
    j = c.post("/api/backups", json={"action": "now"}).json()
    assert j["ok"] and j["made"] and j["count"] == 1
    assert c.get("/api/backups").json()["recent"][0]["levels"] == {"hero": 1200}
    assert "Character backups" in c.get("/?full").text
