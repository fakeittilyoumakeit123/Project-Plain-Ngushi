# Engineering controls

Use Python 3.11 or newer. Run `python -I guard.py` on the Git index and
`python -B -m unittest -v test_guard test_workflow` in the reviewed checkout.
The guard checks syntax, required files, selected credential signatures, generated
files and common unsafe workflow declarations. This is a limited static check.
Review dependency and security policy changes independently.

The local hooks use a reviewed private copy of guard.py under Git metadata.
For each clone, install pre-commit and pre-push only after reviewing existing hooks.
Update that copy after reviewing guard changes. Local hooks can be bypassed.
Do not treat them as server controls. The original SHA-1 checkout and the
GitHub SHA-256 checkout have separate histories. Use the compatible checkout
for remote work. Do not force-push or overwrite either history.

GitHub Actions runs engineering-security on pull requests and selected pushes.
There is no deployment job. Require a pull request, independent review,
engineering-security, no force pushes or deletions, and no bypass for main
when supported by the private repository plan. Verify using a disposable PR
before considering release. Never publish the repository to enable controls.

## Runtime monitoring

Pipe a Codex CLI JSON stream into `python monitor.py PATH` using a fresh private
snapshot path under the Git metadata directory. Preserve the CLI exit code
separately. In another terminal run `python monitor.py PATH --check --stale 300`.
A pending stream older than 300 seconds, failed event, unexpected EOF or
unbalanced completion count returns exit 1. The stream consumer stores counters
and last-event time only. A completed stream does not prove acceptance.
Verify role identities and handoffs separately. No background service, external
alerts or production telemetry are configured. Keep board.py and workflow.py
as the lead-controlled status channel. Avoid simultaneous board writers.
