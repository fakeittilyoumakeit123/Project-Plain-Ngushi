"""Observe a Codex JSON event stream without persisting prompts or tool output."""
import argparse
import json
import sys
import time
from pathlib import Path


def fault(state, reason):
    state["errors"] += 1
    counts = state.setdefault("failure_counts", {})
    counts[reason] = counts.get(reason, 0) + 1


def consume(state, event):
    item = event.get("item", {})
    if event.get("type") in ("turn.failed", "error") or item.get("status") == "failed":
        kind = item.get("type") if item.get("status") == "failed" else event.get("type")
        fault(state, kind if kind in ("turn.failed", "error", "command_execution",
                                      "collab_tool_call", "tool_call") else "other")
    if event.get("type") == "turn.completed":
        state["finished"] = True
    if event.get("type") != "item.completed":
        return
    if item.get("tool") == "spawn_agent" and item.get("status") == "completed":
        state["spawned"] += len(item.get("receiver_thread_ids", []))
    if item.get("type") == "sub_agent_activity" and item.get("kind") == "completed":
        state["completions"] += 1


def check(state, now, stale):
    if state["errors"] or now - state["last_event"] > stale and not state["finished"]:
        return "alert"
    if not state["finished"]:
        return "pending"
    return "complete" if state["spawned"] == state["completions"] else "alert"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("snapshot", type=Path)
    p.add_argument("--check", action="store_true")
    p.add_argument("--stale", type=int, default=300)
    args = p.parse_args()
    path = args.snapshot
    if args.check:
        state = json.loads(path.read_text(encoding="utf-8"))
        status = check(state, time.time(), args.stale)
        print(status, state)
        return int(status == "alert")
    state = dict(spawned=0, completions=0, errors=0, finished=False, last_event=time.time())
    with path.open("x", encoding="utf-8") as f:
        json.dump(state, f)
    def save():
        tmp = path.with_name(path.name + ".tmp")
        with tmp.open("x", encoding="utf-8") as f:
            json.dump(state, f)
        tmp.replace(path)
    for line in sys.stdin.buffer:
        try:
            consume(state, json.loads(line))
        except (ValueError, AttributeError, TypeError):
            fault(state, "invalid_event")
        state["last_event"] = time.time()
        save()
    if not state["finished"]:
        fault(state, "incomplete_stream")
        save()
    return int(check(state, time.time(), args.stale) != "complete")


if __name__ == "__main__":
    sys.exit(main())
