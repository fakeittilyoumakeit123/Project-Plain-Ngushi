"""Offline checks on the Git index. Never import or execute staged code."""
import ast
import re
import subprocess
import sys
import tomllib
from pathlib import PurePosixPath

SECRET = re.compile(rb"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|(?:AKIA|ASIA)[A-Z0-9]{16}|gh[pousr]_[a-zA-Z0-9]{36}|github_pat_[a-zA-Z0-9_]{60,}|sk-[a-zA-Z0-9_-]{32,}")
ROLES = "product architect builder designer qa security".split()


def inspect(name, data):
    path = PurePosixPath(name.lower())
    if path.name in ("board.json", "dashboard.html", ".env", "id_rsa", "id_ed25519") or path.name.startswith(".env.") or path.suffix in (".pfx", ".p12", ".key"):
        raise ValueError("private or generated file")
    if SECRET.search(data):
        raise ValueError("possible credential")
    if path.suffix == ".py":
        ast.parse(data)
    if path.suffix == ".toml":
        doc = tomllib.loads(data.decode("utf8"))
        if path.parent.as_posix() == ".codex/agents" and (doc.get("name") != path.stem or not doc.get("developer_instructions")):
            raise ValueError("invalid agent profile")
    if path.parent.as_posix() == ".github/workflows":
        text = data.decode("utf8")
        if re.search(r"pull_request_target|write-all|permissions:.*write|:\s*write\b|secrets\.", text):
            raise ValueError("privileged workflow needs review")
        for action in re.findall(r"uses:\s*(\S+)", text):
            if not re.fullmatch(r"[\w./-]+@[0-9a-f]{40}", action):
                raise ValueError("unpinned action")


def git(*args):
    return subprocess.check_output(["git", *args])


def scan():
    names = set()
    for entry in git("ls-files", "--stage", "-z").split(b"\0"):
        if not entry:
            continue
        info, raw = entry.split(b"\t", 1)
        mode, oid, stage = info.split()
        name = raw.decode("utf8")
        if mode not in (b"100644", b"100755") or stage != b"0":
            raise ValueError("review non-regular or unresolved index entries")
        names.add(name)
        try:
            inspect(name, git("cat-file", "blob", oid.decode()))
        except (ValueError, SyntaxError) as exc:
            raise ValueError("index check failed for " + ascii(name) + " (" + type(exc).__name__ + ")") from None
    required = {"AGENTS.md", "board.py", "workflow.py", "monitor.py", "guard.py", "test_workflow.py", "test_guard.py", ".github/workflows/security.yml"}
    required.update(".codex/agents/" + r + ".toml" for r in ROLES)
    if required - names:
        raise ValueError("missing required engineering files")


def protect(lines):
    for line in lines:
        local, sha, remote, old = line.split()
        if remote in ("refs/heads/master", "refs/heads/main") or remote.startswith(("refs/heads/release/", "refs/tags/")):
            raise ValueError("protected destination requires reviewed host workflow")


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["push"]:
            protect(sys.stdin)
        elif not sys.argv[1:]:
            scan()
        else:
            raise ValueError("unexpected mode")
    except ValueError as exc:
        sys.exit(str(exc))
