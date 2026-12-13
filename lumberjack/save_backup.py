"""Automatic backups of the singleplayer character save.

The character only exists in the game's own folder (<game>/singleplayer/game/data: players,
playerstats, eco, serverstore) - one bad game update or a reset there and it's gone. Grindstone
copies those folders to <Grindstone folder>/character_backups/<date_time>/ when the panel starts
and every few hours while it runs. Copies only: the game's files are never changed by a backup.

    kept: the newest KEEP_RECENT, plus the newest of each of the last KEEP_DAYS days
    skipped: a backup identical to the last one; a save that's mid-write (not valid JSON)
    protected: when the save suddenly holds far less XP than the last backup (a reset or a
    wiped character), the earlier backup is marked and never pruned

Restoring puts a backup's folders back into the game's data folder - only while the game and its
server are closed, and after backing up what's there now.
"""
import json
import logging
import shutil
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DIR = REPO / "character_backups"
FOLDERS = ("players", "playerstats", "eco", "serverstore")
EVERY_S = 2 * 3600
KEEP_RECENT = 20
KEEP_DAYS = 30
MAX_BYTES = 200 * 1024 * 1024          # a save is a few hundred KB: anything huge isn't one
RESET_RATIO = 0.5                      # under half the XP of the last backup = looks reset
MANIFEST = "backup.json"
PROTECT = "KEEP.txt"

log = logging.getLogger("backup")
_lock = threading.Lock()


def source():
    """The game's data folder (where the save folders live)."""
    from lumberjack.launch_client import GAME_DIR
    return GAME_DIR / "singleplayer" / "game" / "data"


def _files(root):
    out = {}
    for f in FOLDERS:
        d = root / f
        if d.is_dir():
            for p in sorted(d.rglob("*")):
                if p.is_file():
                    st = p.stat()
                    out[p.relative_to(root).as_posix()] = [st.st_size, int(st.st_mtime)]
    return out


def player_xp(root):
    """{player name: total experience} from players/*.json (None for a file that doesn't parse)."""
    out = {}
    d = root / "players"
    for p in sorted(d.glob("*.json")) if d.is_dir() else []:
        try:
            data = json.loads(p.read_text(encoding="utf-8", errors="replace"))
            out[p.stem] = round(sum(float(s.get("experience", 0) or 0) for s in data.get("skills") or []))
        except (OSError, ValueError, TypeError, AttributeError):
            out[p.stem] = None
    return out


def player_levels(root):
    """{player name: total level} (for showing which backup is which)."""
    out = {}
    d = root / "players"
    for p in sorted(d.glob("*.json")) if d.is_dir() else []:
        try:
            data = json.loads(p.read_text(encoding="utf-8", errors="replace"))
            out[p.stem] = sum(int(float(s.get("static", 1) or 1)) for s in data.get("skills") or [])
        except (OSError, ValueError, TypeError, AttributeError):
            pass
    return out


def backups():
    """Backup folders, newest first."""
    if not DIR.is_dir():
        return []
    return sorted((p for p in DIR.iterdir() if p.is_dir() and (p / MANIFEST).is_file()),
                  key=lambda p: p.name, reverse=True)


def _manifest(p):
    try:
        return json.loads((p / MANIFEST).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def backup(reason="", src=None, now=None):
    """Copy the save folders to a new backup. Returns (path or None, what happened in words)."""
    with _lock:
        return _backup(reason, src, now)


def _backup(reason, src, now):
    src = Path(src) if src else source()
    if not (src / "players").is_dir():
        return None, f"no character save found at {src}"
    files = _files(src)
    if not files:
        return None, "the save folders are empty"
    if sum(v[0] for v in files.values()) > MAX_BYTES:
        return None, "the save folders are unexpectedly large - not backed up"
    xp = player_xp(src)
    if any(v is None for v in xp.values()):
        time.sleep(1.0)                               # the server was writing: look once more
        files, xp = _files(src), player_xp(src)
        if any(v is None for v in xp.values()):
            return None, "the character file is being written (or unreadable) - trying again later"
    last = backups()[:1]
    prev = _manifest(last[0]) if last else {}
    if prev.get("files") == files:
        return None, "nothing changed since the last backup"
    # a save that suddenly holds far less than the last backup: keep that one for good
    for name, old in (prev.get("xp") or {}).items():
        new = xp.get(name, 0) or 0
        if old and old > 10000 and new < old * RESET_RATIO:
            (last[0] / PROTECT).write_text(
                f"Kept for good: the save after this one had far less XP for {name} "
                f"({new:,} instead of {old:,}).\n", encoding="utf-8")
            log.warning("The character save for %s holds far less XP than the last backup (%s instead of %s) - "
                        "that backup (%s) is kept for good. Restore it from the Tools tab if the "
                        "character was reset by mistake", name, f"{new:,}", f"{old:,}", last[0].name)
    stamp = time.strftime("%Y-%m-%d_%H-%M-%S", time.localtime(now))
    dest = DIR / stamp
    n = 1
    while dest.exists():
        n += 1
        dest = DIR / f"{stamp}_{n}"
    tmp = DIR / (dest.name + ".part")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    try:
        for f in FOLDERS:
            if (src / f).is_dir():
                shutil.copytree(src / f, tmp / f)
        (tmp / MANIFEST).write_text(json.dumps({"time": int(now or time.time()), "reason": reason, "files": files,
                                                "xp": xp, "levels": player_levels(tmp)}, indent=1),
                                    encoding="utf-8")
        tmp.rename(dest)
    except OSError as e:
        shutil.rmtree(tmp, ignore_errors=True)
        return None, f"couldn't write the backup: {e}"
    prune(now)
    return dest, f"backed up to {dest}"


def prune(now=None):
    """Keep the newest KEEP_RECENT, the newest of each of the last KEEP_DAYS days, and protected ones."""
    all_ = backups()
    keep = set(all_[:KEEP_RECENT])
    cutoff = (now or time.time()) - KEEP_DAYS * 86400
    days = set()
    for p in all_:
        m = _manifest(p)
        day = p.name[:10]
        if m.get("time", 0) >= cutoff and day not in days:
            days.add(day)
            keep.add(p)
        if (p / PROTECT).exists():
            keep.add(p)
    for p in all_:
        if p not in keep:
            shutil.rmtree(p, ignore_errors=True)


def status():
    """For the panel: where backups go and the newest ones."""
    rows = []
    for p in backups()[:8]:
        m = _manifest(p)
        rows.append({"name": p.name, "time": m.get("time"), "reason": m.get("reason", ""),
                     "levels": m.get("levels") or {}, "xp": m.get("xp") or {}, "kept": (p / PROTECT).exists()})
    return {"folder": str(DIR), "count": len(backups()), "recent": rows}


def game_running():
    try:
        from lumberjack.start import java_processes
        return any("2009scape" in cmd.lower() or "server.jar" in cmd.lower() for _, cmd in java_processes())
    except Exception:
        return False


def restore(name, dst=None, running=None):
    """Put backup `name` back into the game's data folder. Returns an error text or None."""
    p = DIR / Path(name).name
    if not (p / MANIFEST).is_file() or not (p / "players").is_dir():
        return "that backup doesn't exist"
    if (game_running() if running is None else running):
        return "close the game and its server first - a running server would overwrite the restored save"
    dst = Path(dst) if dst else source()
    if not dst.is_dir():
        return f"the game's data folder isn't there ({dst})"
    with _lock:
        _backup("before restoring " + p.name, dst, None)          # what's there now is never lost
        try:
            for f in FOLDERS:
                if not (p / f).is_dir():
                    continue
                new, old = dst / (f + ".grindstone-new"), dst / (f + ".grindstone-old")
                shutil.rmtree(new, ignore_errors=True)
                shutil.rmtree(old, ignore_errors=True)
                shutil.copytree(p / f, new)
                if (dst / f).exists():
                    (dst / f).rename(old)
                new.rename(dst / f)
                shutil.rmtree(old, ignore_errors=True)
        except OSError as e:
            return f"couldn't restore: {e}"
    log.info("Restored the character save from backup %s", p.name)
    return None


def loop():
    """At panel start and every EVERY_S: back up (quietly when nothing changed)."""
    first = True
    while True:
        try:
            path, what = backup("panel started" if first else "every 2 hours")
            if path:
                log.info("Character save %s (%d kept)", what, len(backups()))
            elif first and "nothing changed" not in what:
                log.info("Character backup: %s", what)
        except Exception:
            log.debug("backup failed", exc_info=True)
        first = False
        time.sleep(EVERY_S)
