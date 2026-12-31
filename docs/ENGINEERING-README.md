# Version 3 · Interaction patterns

For new projects follow the setup below. To upgrade v2, copy docs/UI-PATTERNS.md and merge the Interaction handoffs section of AGENTS.md plus the five changed roles in .codex/agents (architect, designer, builder, qa and security). Keep your existing project data. No new packages required.

Try this in Codex after setup

> Ask designer and architect to review a mobile order submission flow. Use docs/UI-PATTERNS.md. Select only useful patterns and give QA a lost-response retry case and a reduced-motion test. Review only. Do not edit files.

# Codex web development starter

For a new local project on Windows. Requires a local Codex client with custom subagents, Python 3.10+ and a browser. Git is recommended. No dashboard dependencies.

1. Extract the ZIP into a fresh folder such as F:\AI\WebTeam. Check that .codex\agents contains six TOML files. For an existing project merge instructions and ignore rules manually, preserving local rules and docs.
2. From that folder open PowerShell. Run git init if starting a new repository. Run python board.py then Start-Process .\dashboard.html. If Windows uses py, substitute py -3 for python. Keep this folder for one active lead session. The page reads a generated snapshot every 8 seconds. If your browser blocks refresh, reload manually.
3. Review AGENTS.md and the role files before trusting this folder. Open it locally in Codex and start a fresh thread. Use workspace-only writes, approvals for elevated actions and only necessary integrations. Keep secrets outside the folder. Use a separate environment for untrusted code. Custom roles share permissions. The board is editable, local and unauthenticated. Never publish it or use it as an approval system.
4. Paste the discovery prompt below. Confirm that a real product subagent appears and the board changes. If the client cannot load project roles, stop and check client support and project trust. A hosted chat without access to this folder cannot update it.

## Designer setup
Keep both hidden folders. The designer role lives in .codex/agents and its two local skills live in .agents/skills. No npm install is needed for these instructions. The web design skill is a local adaptation using selected Impeccable references. The full Impeccable CLI and its engine are excluded. See SOURCES.md. In a local Codex CLI or IDE use /skills to check discovery. Start a fresh session if necessary.

Smoke test prompt for Codex

> Delegate a design-only test to designer. Have it read $impeccable-web and $emil-design-eng and report their paths, one responsive layout decision and one reduced-motion alternative for a product catalog. Use review-only mode. Do not edit files, start the full workflow or install packages.

For an existing project, keep board.json and your docs. Merge AGENTS.md and any customized role files, copy the new skills, designer role and board.py, then regenerate dashboard.html with python board.py. Preserve existing DESIGN.md and ANIMATION.md content. The parent records both design and visual review in one designer row per task.

## First task

Use AGENTS.md. Act as lead and status assistant. Start WEB-001. Delegate to the product subagent. I want a public product catalog with product search. Interview me in Taglish, recommend an MVP, propose acceptance criteria and flag privacy risks. Update the board as you go. Stop before coding and wait for scope approval.

## After reviewing the draft

I approve the recorded WEB-001 scope. Follow the remaining AGENTS.md stages automatically. Use named subagents and report evidence and blockers. Stop before publishing or deployment.

## Status or recovery

Read board.json and verify WEB-001 against current files and available test results. Report completed work, blockers, stale records and next action. Do not make changes.

## Manual board check

Run python board.py DEMO product running "Checking the board" then python board.py DEMO product done "Manual check complete". These create a demonstration record. No AI is invoked. Use a disposable copy for this check.

## Production boundary

The lead coordinates handoffs while the session runs. No background worker, scheduler, notifications, branch protection or CI is installed. Configure required tests, secret and dependency scans, protected review and release permissions in your repository host before production use. Pick checks for the actual framework. A status update never grants release permission. The release row belongs to the lead. The board keeps the latest state per task and role, not history or runtime telemetry. Use unique IDs for independent work items.

Use git grep or a focused file search for prior decisions. Include only relevant excerpts in handoffs. Keep owner approvals and real test evidence in reviewed project records. Treat the proposed two-repair limit as adjustable.
