from lumberjack.core.gamestate import SKILLS
from lumberjack.nav import autopilot as A


def fresh(**over):
    lv = {s: 1 for s in SKILLS}
    lv["hitpoints"] = 10
    lv.update(over)
    return lv


def test_fresh_account_flow():
    ap = A.Autopilot()
    assert ap.next_step(fresh())[:2] == ("combat", 10)
    assert ap.next_step(fresh(attack=10, strength=10, defence=10))[:2] == ("prayer", 43)
    lv = fresh(attack=10, strength=10, defence=10, prayer=43)
    task, until, minutes, why = ap.next_step(lv)
    assert task == "herblore" and until == 10 and "lowest" in why      # ties: the fastest first
    assert A.milestone("woodcutting", 12, 99) == 15 and A.milestone("woodcutting", 31, 99) == 40
    assert A.milestone("fishing", 38, 39) == 39


def test_rest_and_done():
    ap = A.Autopilot(target=20, skip=["combat", "prayer"])
    lv = fresh()
    assert ap.done("herblore", False, now=0) == A.COOLDOWN_S           # benched an hour
    assert ap.next_step(lv, now=10)[0] != "herblore"
    assert ap.next_step(lv, now=A.COOLDOWN_S + 1)[0] == "herblore"
    all20 = {s: 20 for s in SKILLS}
    assert ap.next_step(all20) is None


def test_a_step_runs_until_its_milestone():
    ap = A.Autopilot()
    lv = {s: 15 for s in ("attack", "strength", "defence", "prayer")}
    lv.update(prayer=50)
    task, until, minutes, why = ap.next_step(lv)
    assert minutes is None and until > 1                      # no time cap: to the milestone


def test_a_skill_that_keeps_failing_is_benched_longer_each_time():
    """v165: summoning and hunter gave up at 10:36 and came straight back at 12:17 to give up
    again - a flat hour, forever. Now 1 h, 3 h, 6 h, 12 h; one good run clears it."""
    ap = A.Autopilot(target=99)
    assert [ap.done("summoning", False, now=0) for _ in range(5)] == [3600, 3 * 3600, 6 * 3600, 12 * 3600, 12 * 3600]
    assert round(ap.resting(now=3600)["summoning"]) == 11 * 3600 and ap.resting(now=13 * 3600) == {}
    assert ap.done("summoning", True, now=0) is None                    # it worked: clean slate
    assert ap.done("summoning", False, now=0) == 3600
    assert ap.done("hunter", False, now=0) == 3600                      # each skill has its own count
