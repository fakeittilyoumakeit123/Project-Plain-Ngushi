"""Lead-only dispatch and handoff gateway. Uses board.py as the sole renderer."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import board

FIELDS = """task role objective status completed_work artifacts files_affected
decisions assumptions evidence security risks blockers acceptance next_action""".split()
RESULTS = ("done", "waiting", "blocked")
ROLES = [r for r in board.roles if r != "release"]


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate keys")
    return obj


def validate(task, role, raw):
    data = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(data, dict) or set(data) != set(FIELDS):
        raise ValueError("expected exactly the 15 handoff fields")
    for key, value in data.items():
        if not isinstance(value, str) or not value.strip() or len(value) > 2000:
            raise ValueError("invalid field " + key)
        if "\x00" in value:
            raise ValueError("embedded NUL")
        value.encode("utf-8")
    if data["task"] != task or data["role"] != role or data["status"] not in RESULTS:
        raise ValueError("task, role or status mismatch")
    missing = ("none", "n/a", "unknown", "pending")
    if data["status"] == "waiting" and data["next_action"].strip().lower() in missing:
        raise ValueError("missing decision")
    if data["status"] == "done":
        if data["blockers"] != "none" or data["acceptance"] != "PASS":
            raise ValueError("completion requires PASS and no blockers")
        if data["evidence"].strip().lower() in missing:
            raise ValueError("missing evidence")
    if data["status"] == "blocked" and data["blockers"].strip().lower() in missing:
        raise ValueError("missing blocker")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["dispatch", "result"])
    parser.add_argument("task")
    parser.add_argument("role", choices=ROLES)
    args = parser.parse_args()
    if not re.fullmatch("[A-Za-z0-9_-]{1,40}", args.task):
        parser.error("invalid task")
    rows = json.loads(board.db.read_text(encoding="utf-8")) if board.db.exists() else []
    states = [r["state"] for r in rows if (r["task"], r["role"]) == (args.task, args.role)]

    def record(state, note):
        subprocess.run([sys.executable, str(Path(board.__file__)), args.task,
                        args.role, state, note], check=True)

    if args.action == "dispatch":
        if states != ["queued"]:
            parser.error("queue the role first")
        record("running", "Dispatch requested by lead. Awaiting validated handoff.")
        return
    if states != ["running"]:
        parser.error("no matching dispatch")
    try:
        raw = sys.stdin.buffer.read(65537)
        if len(raw) > 65536:
            raise ValueError("handoff exceeds 64 KiB")
        data = validate(args.task, args.role, raw.decode("utf-8-sig"))
    except (ValueError, RecursionError) as exc:
        record("blocked", "Invalid handoff. Lead must review and requeue.")
        parser.error("handoff rejected: " + str(exc))
    key = {"done": "evidence", "waiting": "next_action", "blocked": "blockers"}[data["status"]]
    record(data["status"], (key + " | " + " ".join(data[key].split()))[:400])


if __name__ == "__main__":
    main()
