---
document_id: REVREM-DEVEX-001
type: DEVEX
title: Using code-review-loop
status: Draft
version: '1.84'
last_updated: '2026-12-29'
owner: GitCmurf
docops_version: '2.0'
area: devex
description: Operator guide for the code-review-loop utility
keywords:
- code-review-loop
- codex
- devex
---

> **Document ID:** REVREM-DEVEX-001
> **Owner:** GitCmurf
> **Status:** Draft
> **Version:** 1.84
> **Last Updated:** 2026-12-29
> **Type:** DEVEX
> **Area:** devex
> **Description:** Operator guide for the code-review-loop utility

# DEVEX: Using code-review-loop

## Context

`revrem` / `code-review-loop` is a local Linux CLI for running a bounded Codex review,
remediation, and re-review workflow against the current git checkout. It exists
because copying a repo-local script into every project creates drift, makes
tests harder to share, and hides operator guidance in the wrong repository.

The command assumes:

- `codex` is installed and authenticated for the operator.
- The current directory is the repository under review.
- The repository has a meaningful base branch, usually `main`.
- The operator has reviewed the worktree and is comfortable allowing `codex
  exec` to write within the workspace sandbox.
- Verification commands are safe to run repeatedly.

`revrem` and `code-review-loop` currently invoke the same CLI. Prefer `revrem`
for interactive human use and keep `code-review-loop` for existing scripts,
automation, and backwards-compatible documentation.

## Content

### Install for local development

For normal external use, install the published package:

```bash
pipx install revrem
revrem --version
```

The PyPI package path was smoke-tested on 2026-06-10 by installing
`revrem 0.3.2` into a clean temporary virtualenv and running `revrem --version`
plus `revrem doctor --format json` in a clean temporary Git repository.

If `pipx` is not available, use a managed Python environment:

```bash
python -m pip install revrem
revrem --version
```

Use the source checkout workflow only when developing RevRem itself.

From this repository:

```bash
./scripts/install-dev
```

This creates or updates `./.venv` as an editable install. If the active
interpreter is older than Python 3.11, it fails fast before writing fallback
launchers, and it recreates a stale `./.venv` when needed. Use it for changes in
this repository:

```bash
./.venv/bin/code-review-loop --dry-run --quiet-progress
./.venv/bin/revrem --dry-run --quiet-progress
```

### Promote a stable local version

Commit the candidate changes first, then promote from this checkout:

```bash
./scripts/promote-stable --extras tui
./scripts/promote-stable --status
```

This installs `revrem` and its compatibility alias under `~/.local/bin`, usable
from every repository on your account's PATH. It does not require root or modify
other users' environments. Omit `--extras tui` for the minimal CLI install.

Promotion requires a clean worktree, runs `./scripts/dev-check`, archives the
exact commit, builds a wheel, and installs it with all declared dependencies into
a new virtualenv under `~/.local/share/revrem/releases/`. It checks dependency
consistency, CLI startup, bundled resources, deterministic loops and HTML reports
outside the checkout before
switching the `current` symlink. Both launchers follow that pointer and resolve
the release before starting, so an already running process retains its release.
`PYTHONPATH` cannot override the installed application. No editable install or
shared virtualenv is used. A manifest records the commit, wheel hash, Python,
installed dependencies and whether the development checks were skipped.

For an isolated rehearsal, override both destinations:

```bash
REVREM_STABLE_HOME=/tmp/revrem-rehearsal \
REVREM_BIN_DIR=/tmp/revrem-rehearsal-bin \
./scripts/promote-stable --extras tui
```

`REVREM_SKIP_CHECKS=1` skips only development checks for a commit already
verified; installed-package checks always run. `REVREM_STABLE_VENV` is obsolete
and rejected because releases now own independent environments. Pip honours its
normal index and wheel-cache settings; network access may be needed to build
and install. Promotions and rollbacks use an exclusive lock.

Rollback to the previous managed release without fetching dependencies:

```bash
./scripts/promote-stable --rollback
./scripts/promote-stable --status
revrem --version
```

The previous release is smoke-tested before activation. Rollback swaps current
and previous, so it can also undo a rollback. Failed builds leave the active
release unchanged. Keep old release directories while runs use them; automatic
pruning is intentionally absent. On the first migration from the old installer,
original launchers are preserved beside each command as
`*.before-managed-install`; no managed rollback exists until the second
promotion. Restore those backups manually if abandoning the initial migration.
The old `stable-venv` and source snapshots are retained. If the original
launchers belonged to uv or pipx, their environment is also retained. After
switching, use this promotion workflow for updates: the previous package
manager's upgrade/uninstall commands can overwrite or remove the same launcher
paths. Do not alternate package managers for this installation.

### Release and promote the next version

Local promotion and public release are separate actions. Promotion needs no tag,
push or PyPI publication. For public releases, follow
[the release runbook](../60-runbooks/runbook-001-release-and-rollback.md).

Before using a promoted command in another repository:

```bash
revrem doctor --base main --check "your-project-test-command"
revrem --base main --review-model gpt-6-astra \
  --remediation-model gpt-6.1-sol --triage --triage-model gpt-6-luna \
  --reasoning-effort medium --max-iterations 2 --max-wall-seconds 900 \
  --timeout-seconds 300 --check "your-project-test-command"
```

Replace the check with the target repository's actual test command. The model
catalog is metadata, not an account-access check. If Codex reports no changes
without a recognised clear verdict, RevRem verifies the merge-base comparison
against HEAD, the index and working tree and checks for non-artifact untracked
files. Only an empty comparison can clear the run; it writes
`diagnostics-review-*-empty-comparison.json` and preserves the original review. For current acceptance evidence
and remaining rollout gates, see
[deployment readiness](../05-planning/plan-013-system-wide-deployment-readiness.md).

### Recommended final PR command

Run from the target repository, not from the `code-review-loop` repository.
Use the promoted stable command for normal PR-readiness checks:

```bash
revrem \
  --base main \
  --max-iterations 2 \
  --review-model gpt-5.5 \
  --remediation-model gpt-5.4-mini \
  --reasoning-effort medium \
  --timeout-seconds 1800 \
  --max-wall-seconds 7200 \
  --summary-format text \
  --debug-status-detection \
  --terminal-title \
  --check "pytest -q" \
  --check "git diff --check"
```

Use `code-review-loop` with the same flags when preserving an existing script
or command history matters.

Use `--summary-format text` for watched terminal runs. Use `json` or `both`
only when the stdout JSON is being captured by another tool; `both` intentionally
prints the full JSON summary after the human-readable summary.
Clear terminal summaries stay compact and point to artifacts instead of
reprinting the successful review prose. Non-clear summaries include the latest
actionable excerpt so the next operator or agent can continue from the right
failure.
Progress log timestamps, including Rich progress timestamps, use local terminal
wall time, so watched runs line up with the operator's shell clock. Shared
history keeps UTC ISO-8601 timestamps for machine processing.
Non-dry-run invocations also append compact JSONL metadata to
`~/.local/share/revrem/runs.jsonl` by default. The per-run transcripts remain in
the target repository's artifact directory; the shared history file stores only
the run identifier, cwd, base, profile, final status, iteration count, and the
artifact pointer map used by the TUI, including the summary path. `revrem history list` skips malformed or truncated JSONL
entries so one interrupted append does not hide earlier valid runs. Set
`XDG_DATA_HOME` to relocate the data root or pass `--no-run-history` for a run
that should not update shared history. Review invocation failures still write
the per-run `summary.json` before the run is surfaced as a failed history entry,
so auth, timeout, and startup errors remain inspectable.
Each `summary.json` also records `git_state` for resume safety: current `HEAD`,
configured base ref, resolved base commit, merge base, and whether those values
were available. Repositories without a Git worktree record explicit `null`
values instead of pretending a resume precondition was checked. New runs also
write `invocation.json` and mirror it under `summary.invocation`, preserving the
redacted process argv, normalized RevRem command line, cwd, and redacted
`REVREM_*` environment overrides that affected the run. Shell aliases and
literal inline shell syntax cannot be reconstructed after process startup.
When `--max-wall-seconds` is set, the summary also stores the cumulative wall
seconds already spent so a resumed run continues against the same total wall
budget instead of starting a fresh ceiling.
Typed run failures, including review, triage, remediation, commit, budget, and
cancellation outcomes, still honor `--summary-format`. Automation using
`--summary-format json` can parse stdout for `artifact_dir` and render or upload
the failed run report instead of treating exit code `1` as an unstructured
process crash.
HTML reports for phase-level failures include a bounded `Phase failures`
section sourced from `summary.phase_failures`, showing the phase, iteration,
classified provider failure, diagnostic artifact path, and retry command when
available. Review invocation diagnostics also include bounded, redacted
stdout/stderr excerpts so CI operators can see provider CLI errors without
uploading the raw run directory. The reference Action treats exit code `1` as
this documented RevRem error path, not as an unexpected process shape.
If triage produces invalid structured output or RevRem recovers a narrow
contract-adjacent model mistake, the run summary records
`triage_diagnostics` and the terminal summary prints the diagnostic code and
artifact path. Warning-level diagnostics use a `WARNING` heading; expected
compatibility notes, such as deterministic fallback fingerprints for review
providers that omit stable IDs, use a non-alarming notes heading.
`revrem resume <run-dir>` validates the resume preconditions and returns code
`4` when the summary, event stream, `HEAD`, or base commit do not match. When
the checks pass, it rebuilds the loop config from `resume_config`, starts from
the latest review artifact as `review-initial.txt`, and avoids re-running

## Catalog aliases and protocol behavior

If you define a catalog harness alias, for example:

```toml
[[harness]]
name = "team-codex"
driver = "codex"
```

RevRem retains the configured alias for command execution, events, and retry diagnostics,
while resolving its driver before selecting review protocol behavior.
That means `--review-harness team-codex` follows the native Codex review flow
(no prompt-file injection), while command and artifact output still report the
configured harness.

For remediation, JSON output is controlled by the resolved runtime
`exec_json` setting: `--no-exec-json` disables `--json` even when a catalog
alias points at `codex`.
completed review phases. Resume uses the recorded review artifact path from
`summary.json` as written so default relative artifact directories keep working;
older summaries that only stored a bare filename still fall back to the run
directory.

For richer watched-terminal output, install the optional progress extra and use
`--progress-style rich`:

```bash
./.venv/bin/pip install -e ".[progress]"
./.venv/bin/revrem --profile final-pr --progress-style rich
```

If Rich is requested but unavailable, RevRem prints one warning and falls back to
compact progress. Existing commands do not need to change.

For workflows that want an additional secret scanner alongside RevRem's built-in
bug-bundle redaction regexes, install the optional redaction extra:

```bash
./.venv/bin/pip install -e ".[redaction]"
```

Use repository-specific checks. For Meminit-backed repositories, include:

```bash
--check "meminit check --format json"
```

The wizard only suggests that preset when the repo's `AGENTS.md` advertises
`MEMINIT_PROTOCOL`; a plain `docs/` tree does not opt a repository into
Meminit checks.

For repositories that need a virtualenv-local checker, pass the concrete path:

```bash
--check "./.venv/bin/pytest -q"
--check "./.venv/bin/meminit check --format json"
```

Do not carry a Python `pytest` check into TypeScript-only repositories. Prefer
the repository's native checks, for example:

```bash
--check "pnpm test"
--check "pnpm run typecheck"
--check "pnpm run lint"
```

To inspect a target repository before writing a profile, use the read-only
check suggestion command:

```bash
revrem checks suggest --format json
revrem doctor checks --format json
```

The command does not execute checks or edit profiles. It inspects repository
markers such as `package.json`, Python project files, `.pre-commit-config.yaml`,
`tox.ini`, `noxfile.py`, `Cargo.toml`, `go.mod`, `.githooks/`, configured Git
hook paths, and executable Git hooks, then returns suggested commands with
source, phase, confidence, network/setup notes, estimated cost class, and a
short rationale. Git hook discovery uses Git's resolved hook paths, so linked
worktrees and submodules with `.git` files are covered.

To install bounded example Git hooks into a target repository:

```bash
revrem install-hooks
revrem install-hooks --type pre-push
revrem install-hooks --uninstall
```

The installer writes only RevRem-managed hooks to Git's resolved hook path, so
normal repositories and `.git` file worktrees/submodules use the same code path.
It refuses to replace an existing unmanaged hook unless `--force` is passed, in
which case the old hook is preserved next to the hook as `*.revrem-backup`. The
installed hooks use conservative defaults and can be tuned through
`REVREM_BIN`, `REVREM_BASE`, `REVREM_MAX_ITERATIONS`,
`REVREM_MAX_WALL_SECONDS`, `REVREM_MAX_TOKENS`, and `REVREM_MAX_USD`.
Hook symlinks are treated as unmanaged hook paths even when their targets
contain RevRem managed markers, so install/uninstall never follows a symlink to
decide whether a hook is safe to overwrite.

As a guardrail for shared profiles, RevRem treats a configured pytest command as
not applicable when the target repository has Node/TypeScript project markers
such as `package.json` or `tsconfig.json` and no recognized Python
project/test surface. A stray helper `.py` file is not enough to keep pytest
active. In that case pytest is recorded as a skipped adaptive check instead of
blocking a clear review because pytest returned `2`, `4`, or `5`.

Every post-remediation checks phase starts with a built-in worktree
cleanliness check:

```bash
git status -z --untracked-files=all
```

When `--commit-after-remediation` is enabled, RevRem first refuses to start
from a dirty worktree, including pre-existing untracked files, before making
any provider call. Given that clean-start invariant, non-artifact `??` paths
that appear after remediation are treated as intentional remediation output:
the cleanliness check marks them with `git add --intent-to-add` so the upcoming
`git add -A` in the commit phase picks them up. The auto-staged paths are
recorded in the check artifact (`check-N-1.txt`) for visibility.

RevRem also re-checks `HEAD` and non-artifact worktree status before the first
remediation attempt for each reviewed finding. If another process edits the
worktree or advances `HEAD` while review/triage is running, RevRem stops before
remediation, leaving the review artifact available for `--initial-review-file`
or pending-review reuse. This guard intentionally does not run for inner
check retries or commit-hook retries, where the worktree is already expected
to contain remediation changes.

When `--commit-after-remediation` is disabled, the cleanliness check is
non-mutating: it does not run `git add --intent-to-add` and does not re-run
`git status`. If remediation left untracked non-artifact paths behind, the
check fails and lists those paths in the check artifact so the operator or
model must account for them before the loop can report clear. The operator can
clean up scratch files, add legitimate new files explicitly, or re-run with
`--commit` to let RevRem stage them. The operator's git index is not changed by
the check.

Known generated output and temporary directories should be covered by
`.gitignore` or placed under `--artifact-dir`; files inside `--artifact-dir`
remain exempt from the cleanliness check. Secrets and policy violations should
be caught by configured verification commands or commit hooks. If
`git add --intent-to-add` itself fails for any path, the check fails with the
underlying git error so the operator can clean up by hand. Configured checks
then run after that synthetic check, so their progress labels start at `.2` and
their artifacts are named accordingly (`check-1-2.txt`, `check-1-3.txt`, and so
on).

Artifact exemptions are path-boundary exact. A custom artifact directory named
`artifacts` exempts `artifacts` and `artifacts/...`, but not sibling paths such
as `artifacts2/...` or `artifacts-old/...`.

### Continuation after findings

The loop writes artifacts under `.revrem/runs/<timestamp>-<suffix>/` by default. On the
first default-artifact run in a Git repository, RevRem adds the default run
path to the repository-local `.git/info/exclude` even when invoked from a
subdirectory; outside Git repositories it falls back to `.revrem/.gitignore`
containing `runs/`. This keeps local transcripts out of commits without
mutating tracked ignore files. When the ignore entry is already present, RevRem
returns before taking the exclude-file write lock so no-op setup works in
read-only Git metadata environments. Linked worktrees use the common
repository's `.git/info/exclude`.
If a capped run ends with findings, continue from the final review artifact:

```bash
revrem \
  --base main \
  --max-iterations 2 \
  --initial-review-file .revrem/runs/<timestamp>-<suffix>/review-final.txt \
  --check "pytest -q"
```

Use `--initial-review-file latest` with the effective artifact directory. When
`--artifact-dir` or a profile sets `output.artifact_dir`, `latest` resolves
under that directory instead of the default workspace-local tree. Explicit
`latest` uses the newest usable generated review artifact from a non-clear run,
including interrupted runs that have `review-1.txt`, `review-2.txt`, or later
iteration reviews but no `review-final.txt`, even if the operator has since
made a cleanup commit and the saved run `HEAD` no longer matches. Retry-attempt
transcripts such as `review-1-attempt-1.txt` are ignored because they contain
provider failure diagnostics rather than review findings. Imported
`review-initial.txt` artifacts are also ignored so a restart does not keep
reusing stale carried-in feedback. If no usable unresolved review exists,
explicit `latest` fails clearly instead of silently starting a fresh review.
Use `--initial-review-mode compatible` with `latest` only when the review must
come from a matching `HEAD`/base.

If `--initial-review-file` is omitted, interactive terminal runs also check for
pending review feedback before making a fresh review provider call. When found,
RevRem asks whether to use or validate the review, show more detail, start
fresh, or cancel.
If the only pending review is from a different `HEAD`/base, the interactive
prompt offers validation, not ordinary reuse, and labels the mismatch clearly
so the operator can decide whether that older finding is still relevant. The
start-fresh choice means "run a new review" and is only part of pending-review
discovery; it is not shown for an explicit `--initial-review-file`.
Non-interactive runs do not prompt and start fresh by default. Use
`--pending-review auto` to reuse the detected compatible review without
prompting, or `--pending-review ignore` to suppress the startup check. `auto`
never prompts for incompatible older reviews. An explicit
`--initial-review-file` path or `latest` always takes precedence over the
pending-review prompt.
The interactive wizard performs this pending-review check before its run-shape
menus. When the operator accepts a compatible or stale review, the generated
command includes `--initial-review-file` and `--initial-review-mode`; when the
operator starts fresh, the generated command includes `--pending-review ignore`
to avoid a second prompt after the wizard exits.

When an operator intentionally uses a pending review from a different
`HEAD`/base, RevRem treats it as stale-review validation instead of ordinary
remediation. RevRem first runs a read-only stale-validation provider pass using
the configured review harness/model. That pass decides whether the finding
still applies to the current checkout before triage, routing, or any
write-capable remediation provider is invoked. If the finding is already
resolved, RevRem skips triage/routing/remediation artifacts for that iteration,
runs the configured checks, and then exits clear if validation and checks left
the non-artifact Git status unchanged. The validator must make no edits and include
`STALE_REVIEW_VALIDATION:` evidence ending with
`REVREM_STALE_REVIEW_STATUS: resolved` in its response. When checks pass and
the non-artifact Git status snapshot remains unchanged, RevRem stops as
`clear (stale_review_already_resolved)`, exits `0`, and surfaces only the
compact validation output instead of continuing to report the old stale
finding. If validation returns `REVREM_STALE_REVIEW_STATUS: still_applies`,
RevRem proceeds to normal triage, routing, and remediation. If validation returns `unknown` or the
read-only validation provider fails, RevRem stops before remediation. RevRem
parses only the first `STALE_REVIEW_VALIDATION:` block in provider stdout before
any `[stderr]` transcript, so echoed prompt templates or review context cannot
override the validator's status. If the block's `status:` line and
`REVREM_STALE_REVIEW_STATUS:` marker disagree, RevRem treats validation as
`unknown` and fails closed. If the
model emits the resolved marker but produces changes that would be committed,
or if checks leave non-artifact status changes behind, RevRem fails the run
rather than accepting a contradictory validation. The resolved marker is only
interpreted in stale-review validation mode; ordinary remediation output can quote
`REVREM_STALE_REVIEW_STATUS: resolved` while fixing stale-review-related code
without changing the loop outcome. RevRem enforces the no-edits invariant with
a non-artifact `git status --porcelain=v1 -z --untracked-files=all` snapshot
before validation and again before returning clear, so resolved stale
validation cannot hide tracked edits, untracked files, or check-time side
effects.

Commit-message drafting is treated as read-only even when an external harness
tries to write a helper file. If drafting creates a new non-artifact file,
RevRem removes that file, records `commit-N-message-side-effects.json`, and
uses the deterministic fallback subject. If drafting modifies an existing or
tracked path, RevRem aborts the commit phase instead of committing contaminated
state. If the commit-message harness commits the staged patch itself and leaves
the repository clean, RevRem adopts that commit, records the side-effect
artifact in `summary.json` under `commit_message_side_effects`, and prints a
warning that the model/harness is unsuitable for commit-message drafting until
fixed. Partial HEAD/index mutations remain errors.
When verification failures caused earlier iterations to skip auto-commit,
the next passing commit-message prompt includes context from all uncommitted
iterations since the last successful commit, so the generated subject can name
the whole staged change rather than only the latest check-passing iteration.

### Profile-based usage

Profiles live in `~/.config/revrem/profiles.toml`. Project-local overrides live
in `.revrem.toml` at the target repository root, so subdirectory invocations
still pick up the same project settings. If a temporary filesystem root such as
`/tmp` contains an incidental `.git` marker, RevRem ignores that marker when
discovering project config so isolated scratch work can still use its local
`.revrem.toml`. User-global `[defaults]` entries in
`profiles.toml` are loaded for bare `revrem` runs, merged before the selected
user profile, and are preserved by `revrem config` writes. Existing profiles
stay in their original explicit form when the file is rewritten, so omitted
fields keep inheriting shared defaults. If a profile field is explicitly set
back to a built-in default, the rewrite keeps it when the file's `[defaults]`
table would otherwise change behavior. Profile loading rejects unknown keys in
top-level tables, profile tables, and nested sections, so typos fail fast instead of silently
using defaults. A minimal final-PR profile:

```toml
[profiles.final-pr]
description = "Full PR readiness check"

[profiles.final-pr.pipeline]
base = "main"
max_iterations = 2
final_review_remediation_passes = 1
checks = ["pytest -q", "git diff --check"]

[profiles.final-pr.review]
model = "gpt-5.5"
reasoning_effort = "medium"
timeout_seconds = 1800

[profiles.final-pr.remediation]
model = "gpt-5.4-mini"

[profiles.final-pr.commit]
enabled = false
harness = "codex"
message_model = "gpt-5.3-codex-spark"

[profiles.final-pr.output]
summary_format = "text"
debug_status_detection = true
terminal_title = true

[profiles.final-pr.suppressions]
scope = "repo"
```

Run it from the target repository:

```bash
revrem --profile final-pr
```

CLI flags override profile values, so this is valid:

```bash
revrem --profile final-pr --base release/1.2 --check "pytest -q tests/smoke"
```

This repository also carries a project-local `dogfood` profile in
`.revrem.toml`. It is intentionally not a portable profile: it runs the full
local verification stack, enables commits, turns on triage v2 routing, records
debug status diagnostics, and uses explicit phase models so RevRem can exercise
its own operator surface. The normal Codex-only dogfood run is:

```bash
./.venv/bin/revrem --profile dogfood --base main --max-iterations 3
```

The profile includes an optional Gemini route for multi-file changes. Use it
only when Gemini CLI and credentials are available; otherwise the Codex routes
remain sufficient for local dogfood:

```bash
./.venv/bin/revrem \
  --profile dogfood \
  --base main \
  --max-iterations 2 \
  --harness-bin gemini=gemini \
  --triage \
  --routing
```

To dogfood Gemini deliberately instead of waiting for routing policy to select
it, force the profile's Gemini route from the CLI:

```bash
GEMINI_CLI_TRUST_WORKSPACE=true \
./.venv/bin/revrem \
  --profile dogfood \
  --base main \
  --max-iterations 3 \
  --harness-bin gemini=gemini \
  --routing \
  --routing-strict \
  --route gemini-pro
```

That command verifies the route machinery calls Gemini for routed remediation,
passes the same triage-prescribed prompt context that Codex would receive, and
records the selected harness in `routing-N.json` and `phase_config`.

Dogfood summaries include a `phase_config` object for review, triage,
remediation, commit-message drafting, and checks. Each phase records the
resolved harness, model, effort, timeout, sandbox where relevant, and whether
the effective value came from CLI flags, the selected profile, or defaults.
Explicit unbounded timeouts are shown as `0` in this operator-facing projection
even though the subprocess layer receives `None`.

Terminal progress and closeout output repeat phase provenance on line-wrapped
messages so line-oriented tools can still grep for phase markers such as
`|tri|`, `contract=v2`, and `source=mixed`. Suggested resume commands preserve
one-off triage, routing, model, harness, effort, and explicit timeout overrides
so a profile-less dogfood run can be resumed without silently dropping the
operator's control surface.

Commit-message drafting disables Codex web search for that read-only helper
call so `--commit-reasoning-effort minimal` can be tested without inheriting
tool settings from local Codex defaults. If model drafting still fails, RevRem
records the fallback in `commit-N-message-fallback.json`, includes it in the
summary, and uses a deterministic repository-generic Conventional Commit
subject derived from staged paths plus review/remediation context rather than an
iteration-only placeholder or RevRem-specific canned vocabulary.
For the Codex commit-message harness, `minimal` is promoted to `low` at config
resolution time only for known commit-message models that reject
`reasoning.effort=minimal`; `low` is the lowest live-compatible drafting effort
for those models. Summaries record both `requested_reasoning_effort` and the
effective `reasoning_effort`, and progress emits a `config-adjusted` event when
the promotion is applied.

Credentialed environments can continuously smoke-test the live Codex
commit-message path:

```bash
REVREM_LIVE_CODEX=1 ./.venv/bin/pytest -q tests/test_live_codex_commit_message.py
```

Credentialed environments can also smoke-test the secondary harness adapters.
These tests are skipped by default and run only when the provider-specific
opt-in is set:

```bash
./.venv/bin/pytest -q tests/test_live_secondary_harnesses.py

REVREM_LIVE_GEMINI=1 ./.venv/bin/pytest -q tests/test_live_secondary_harnesses.py
REVREM_LIVE_CLAUDE=1 ./.venv/bin/pytest -q tests/test_live_secondary_harnesses.py
REVREM_LIVE_OPENCODE=1 ./.venv/bin/pytest -q tests/test_live_secondary_harnesses.py
REVREM_LIVE_KILO=1 ./.venv/bin/pytest -q tests/test_live_secondary_harnesses.py
```

Use `REVREM_LIVE_<PROVIDER>_MODEL` to override the CLI's default model and
`REVREM_LIVE_<PROVIDER>_BIN` when the executable is not on `PATH`, for example
`REVREM_LIVE_GEMINI_MODEL=gemini-3-flash` or
`REVREM_LIVE_CLAUDE_BIN=/opt/claude/bin/claude`. The routed live smoke defaults
to Gemini; set `REVREM_LIVE_ROUTED_PROVIDER=claude`, `opencode`, or `kilo` to
exercise another secondary provider. The routed smoke uses a temporary
workspace, a fake review/triage front half, and the selected live provider only
for routed remediation. The Gemini live smoke sets
`GEMINI_CLI_TRUST_WORKSPACE=true` for the pytest process because Gemini refuses
headless execution from pytest temporary directories unless the workspace is
trusted.

KiloCode is an opencode fork, but RevRem does not treat it as an opencode
alias. The adapter depends only on the verified `kilo run` surface: prompts are
sent on stdin, full-auto workspace-write runs use Kilo's `--auto` flag, and
opencode's `--dangerously-skip-permissions` / prompt-file path is not used for
Kilo.

To capture a one-off command as a project-local profile, add
`--save-profile NAME`. RevRem writes the effective configuration to
`.revrem.toml` at the repository root and exits without running the loop. This
is non-destructive by default; pass `--save-profile-force` only when replacing
an existing project profile intentionally. Explicit `--timeout-seconds 0`
settings are written back as `timeout_seconds = 0` so a saved profile keeps the
no-timeout behavior. Explicit
`--external-review-truncation-policy fail` is also written back so a saved
profile keeps fail-closed prompted-review behavior. When the source profile
uses v2 triage routing, `--save-profile` preserves the triage contract, routing
rules, route table, and effective `runtime.harness_executables` map, including
any one-off `--harness-bin HARNESS=EXECUTABLE` overrides supplied on the same
command. The save path also validates the fully resolved profile (including
inherited route tables from defaults) before writing, so a profile that would
become invalid after defaults merge is rejected instead of being persisted.

Project profile discovery intentionally ignores system temp roots and their
ancestors when walking for `.git`. This prevents an ambient `/tmp/.git` marker
from making every temporary test directory appear to be part of a repository.

```bash
revrem \
  --base main \
  --max-iterations 11 \
  --review-model gpt-5.5 \
  --remediation-model gpt-5.4-mini \
  --reasoning-effort medium \
  --timeout-seconds 1800 \
  --summary-format text \
  --debug-status-detection \
  --terminal-title \
  --check "pytest -q" \
  --check "git diff --check" \
  --progress-style rich \
  --commit-after-remediation \
  --commit-message-model gpt-5.3-codex-spark \
  --save-profile final-pr
```

Boolean profile values can be overridden from the CLI. Use `--full-auto`,
`--output-last-message`, `--final-review`, `--exec-json`,
`--debug-status-detection`, `--quiet-progress`, or `--terminal-title` to force
them on for a one-off run; use the matching `--no-*` form, or
`--skip-final-review`, to force them off. `--full-auto` is RevRem's stable,
provider-neutral setting; for current Codex workspace-write remediation it
emits `codex exec --approve-for-me` without a separate, conflicting `--sandbox`
argument.

Timeout fields are numeric. A TOML boolean such as `timeout_seconds = false`
is rejected during profile loading so that accidental type mistakes cannot
disable bounded execution. A phase timeout set to `0` stays disabled for that
phase and is passed through to the matching subprocess unchanged. If a phase
omits `timeout_seconds`, it falls back to the built-in default timeout instead
of inheriting the sibling phase's value.
Negative phase timeouts and `pipeline.check_timeout_seconds` values are
rejected during profile loading as invalid configuration, matching the CLI's
`--timeout-seconds` validation.
`--max-iterations` and profile `pipeline.max_iterations` must be positive
integers; invalid values fail before the review/remediation loop starts.
`--final-review-remediation-passes` and profile
`pipeline.final_review_remediation_passes` must be non-negative integers. The
default is `0`, which keeps final review audit-only. A positive value permits
that many additional remediation/check/commit cycles only when a final review
reports findings; RevRem runs a fresh final review after each completed recovery
cycle. These passes do not change `max_iterations`, and the combined engine step
ceiling remains bounded. The project `dogfood` profile enables one recovery pass.
Generated TOML config output rejects non-finite floats instead of writing
non-portable `nan` or `inf` tokens.
When terminal title refresh is enabled, the subprocess wrapper keeps waiting on
the same child after a timeout without resending stdin, which avoids the
`communicate()` retry error on long-running stdin-driven phases.
Profile `review.reasoning_effort` and `remediation.reasoning_effort` values are
validated during profile loading and must be one of `minimal`, `low`, `medium`,
or `high`.

### Interactive wizard

For a plain-terminal guided setup, use the CLI wizard:

```bash
revrem
revrem --wizard
```

In an interactive terminal, bare `revrem` opens the wizard. `revrem --wizard`
opens it even when combined with other top-level options. In scripts and other
non-interactive contexts, bare `revrem` keeps the normal CLI behavior.

The wizard chooses a starting point in this order: when local run history
contains a compatible run for the current repository, it offers those last
settings first; history entries from other repositories do not hide the
repo-local offer; otherwise it starts from the recommended profile/defaults.

Before any provider call can start, the wizard opens on a run-shape diagram. The
preview is built from the same phase command builders used at runtime, lists the
exact provider CLI commands for review, triage, remediation, routed
remediation, and commit-message drafting, and shows each model-calling phase as
`harness:model(effort)`. The diagram separates the outer remediation pass limit
from the inner verify-failure retry limit and shows commit-message drafting only
under the "if verify passes" commit branch. Preview artifact paths use
`.revrem/runs/RUN/...` as a placeholder because the real run directory is
allocated only when the command starts.

If a provider command omits `--model`, the wizard resolves a trusted local
provider default when RevRem knows how. Codex defaults are read from
`$CODEX_HOME/config.toml` or `~/.codex/config.toml`. If the model still cannot
be resolved, the diagram marks it as `model unresolved` and the wizard only
allows printing or cancellation until you choose an explicit model.

The normal wizard path keeps the profile values unless you choose an edit
screen. Verification checks can be kept from the profile or selected from
detected repo presets such as `./scripts/dev-check`, Python test/static checks,
Meminit DocOps checks, and `git diff --check`; raw shell commands remain
available under the custom option.

The model settings screen is phase-specific: review, triage, remediation, and
commit-message drafting each expose their own harness, model, and reasoning
effort. Changing one phase uses the matching phase flag such as
`--review-reasoning-effort` or `--remediation-reasoning-effort`; one shared
model choice is not silently applied to every provider call. Harnesses are
selected from known RevRem harnesses so mistyped names are caught inside the
wizard, and suspicious model names such as bare numbers require confirmation.
Codex triage starts at `low` effort: RevRem rejects
`--triage-reasoning-effort minimal` for Codex because inherited Codex tools can
make that provider request fail before structured triage output is produced.

Timeouts have their own main-menu editor for the shared `--timeout-seconds`
fallback plus phase-specific timeout flags (`--review-timeout-seconds`,
`--triage-timeout-seconds`, `--remediation-timeout-seconds`,
`--commit-timeout-seconds`, `--check-timeout-seconds`). Each prompt shows the
effective value that blank input keeps, and setting any timeout to `0` disables
that phase's subprocess timeout for the run.

When routing is enabled, the diagram shows triage/policy route selection as the
primary remediation path and keeps the unrouted remediation command as the
fallback. Route previews use the runtime routing policy, including configured
fallbacks for unavailable harnesses or models. Enabling triage from the wizard
can also enable routing when the active profile defines routes. See
[Profile-based usage](#profile-based-usage) for the routing rules and route
tables themselves.

### Budgets

`--timeout-seconds` bounds individual child processes. `--max-wall-seconds`
bounds the total RevRem run and is checked before each model-invoking phase.
When the wall-clock ceiling has already been reached, RevRem stops before the
next model call, writes `summary.json` and `events.jsonl`, emits
`cost_ceiling_hit`, and exits with code `3`.

`--soft-warn-fraction` controls the warning threshold for configured ceilings
and defaults to `0.8`. `--max-tokens` and `--max-usd` are enforced once a
harness reports usage through `cost_charge`; Codex does not currently report
those values, so summaries record token and USD usage as `null` until a charge
is observed rather than pretending unsupported accounting is zero usage.
The interactive wizard preview mirrors the resolved profile wall budget, so a
profile-defined `budgets.max_wall_seconds` stays visible before you edit it.

Profiles may set the same defaults:

```toml
[profiles.final-pr.budgets]
max_wall_seconds = 7200
max_tokens = 250000
max_usd = "2.50"
soft_warn_fraction = 0.8
```

Profile management commands:

```bash
revrem config list
revrem config show final-pr
revrem config new final-pr --description "Full PR readiness check"
revrem config edit final-pr
revrem config set final-pr runtime.full_auto off
revrem config clone final-pr final-pr-copy
revrem config export final-pr
revrem config import profiles.toml
revrem config delete final-pr-copy --yes
revrem config doctor --profile final-pr --format json
```

In an interactive terminal, `revrem config new NAME` prompts for the common
profile fields: description, harness, review model, remediation model,
reasoning effort, timeout, and a first check command. Use `--no-interactive`
for automation and TUI-launched profile creation, or pass `--interactive` to
force the wizard when stdin/stdout are not detected as a terminal.

`revrem config import` requires an existing TOML file and fails fast if the
path is missing, rather than creating an empty destination config rewrite. When
the imported file contains `[defaults]`, RevRem folds those source defaults
into each imported profile before writing the destination config. This preserves
the behavior of portable shared-profile files even when the destination
`profiles.toml` has different user-wide defaults.

`revrem config list` shows each profile's description, source file, and last-used timestamp from run history. Bundled expert profiles appear with `source = builtin`; they are read-only, but `revrem config clone security security-local` creates an editable user copy.

### Set a single profile field

Edit one field without opening `$EDITOR`:

    revrem config set final-pr pipeline.max_iterations 11
    revrem config set final-pr pipeline.final_review_remediation_passes 1
    revrem config set final-pr review.model gpt-5.5
    revrem config set final-pr review.timeout_seconds 0.5
    revrem config set final-pr triage.contract v2
    revrem config set final-pr triage.routes.codex-midi.model gpt-5.4-mini
    revrem config set final-pr triage.routing.default_route codex-midi
    revrem config set final-pr triage.routing.enabled true
    revrem config set final-pr budgets.max_wall_seconds 7200
    revrem config set final-pr runtime.provider_retry_attempts 5
    revrem config set final-pr output.no_tty true
    revrem config set final-pr runtime.full_auto off
    revrem config set final-pr description ""
    revrem config set final-pr output.no_tty true --format json

Numeric fields (including `...max_iterations`,
`...final_review_remediation_passes`, `...max_tokens`,
`...max_wall_seconds`, and `...provider_retry_attempts`) are parsed as numeric
values. `*.timeout_seconds` can be fractional (for example `0.5`), and `0`
means unbounded for phase timeouts.
`config set` writes only the field you specify in that profile and preserves
inherited values from the effective chain (defaults and named profile overlays)
unless that field is explicitly set. Nested tables are not materialized just
because you changed one unrelated key. Changing `triage.routing.default_route`
only rewrites that leaf and preserves inherited routing siblings
(`enabled`, `mode`, `rule`, `strict_on_unavailable_route`,
`allow_model_escalation`) and route tables unless you explicitly set them.
Top-level `description` follows the same inheritance rule: it is preserved from
defaults unless explicitly overridden with `config set <profile> description ...`.
To clear an inherited description, set an explicit empty string:

```bash
revrem config set final-pr description ""
```
If a profile is defined at both user and project scope, project edits preserve
user-owned values as inherited, and do not copy those into `.revrem.toml`.
If a user-owned value conflicts with a project default for the same field, `config set`
rewrites only the selected field and keeps the user-owned explicit value in place.
For routing keys, explicitly-owned routing metadata is preserved too; editing
`triage.routing.default_route` or another sibling routing leaf does not rewrite
`strict_on_unavailable_route`/`allow_model_escalation` if they were explicitly set
in the owning profile and differ from project defaults.
`config set` validates using the full effective chain (user defaults + project
defaults + profile), including inherited route tables. For routing edits this
means `triage.routing.enabled`, `triage.routing.default_route`, and `triage.routes.<name>.*`
must resolve to a route present in that inherited route table, otherwise the edit is rejected.
In inherited-v2 setups, this is how non-interactive routing enablement stays valid without
pre-materializing full route tables into the owning profile.
For `triage.routes.<name>.*` specifically, explicit route field edits are validated
against inherited routing context and the edited route row is materialized into the
owning profile (including inherited values). If the edited route is not the
inherited `default_route`, that default route row is materialized too so loading the
profile directly from its owning file stays valid.
When the TUI removes a route or per-harness executable that came from defaults,
the owning profile persists the resulting complete map with an internal
`replace_inherited_maps` list. Supported entries are `triage.routes` and
`runtime.harness_executables`. This is normally maintained by RevRem; if profiles
are edited by hand, retain that list or the next inheritance merge will restore
the omitted map entries.
Boolean fields (for example `output.no_tty` and `runtime.full_auto`) are parsed
from `true/false`, `1/0`, `yes/no`, and `on/off`.

Builtins are read-only — clone first (`revrem config clone <builtin> mine`).
This is the same write path the TUI's working-copy save uses.

Bundled expert profiles:

| Profile | Intent | Default checks |
|---|---|---|
| `security` | Authn/authz, secret leakage, unsafe parsing, PII exposure, and dependency-risk deltas. | None; use `revrem checks suggest` for stack-specific checks. |
| `performance` | N+1 work, avoidable quadratic paths, hot allocations, blocking I/O, and latency regressions. | None. |
| `refactor` | Duplication, dead code, leaky abstractions, naming drift, and maintainability risks; advisory by default. | None. |
| `test-gap` | Changed behavior without focused coverage, missing regression tests, and unverified edge cases. | None. |
| `docs` | Drift between code, public docs, examples, CLI help, and adjacent docstrings. | None. |

Built-in profile precedence is: user defaults, local named profile if present,
built-in named profile only when no local definition exists, project defaults,
project named profile. That lets a project or user shadow `security` with
`[profiles.security]` while still inheriting any user-wide defaults.

Examples:

```bash
cp examples/python-final-pr/.revrem.toml .
revrem --profile python-final-pr --dry-run
```

Shell completions:

```bash
revrem completions bash > ~/.local/share/bash-completion/completions/revrem
revrem completions zsh > ~/.zfunc/_revrem
revrem completions fish > ~/.config/fish/completions/revrem.fish
```

The README demo asset is maintained by `scripts/record-demo`; run
`scripts/record-demo --check` to verify it has not drifted.

Run-history commands:

```bash
revrem history list
revrem models list
revrem stats models
revrem history --format json list --limit 20
```

Bug-report bundle command:

```bash
revrem bundle-bug-report .revrem/runs/<run-id> --output revrem-bug.tar.gz
```

If `--output` is omitted, the command writes `revrem-bug-<safe-run-id>.tar.gz`
in the current working directory. The run-id component is reduced to a safe
basename and falls back to the run directory name when necessary.

The bundle is deterministic and redacted by default. It includes the manifest,
`summary.json`, `invocation.json`, diagnostics/event JSON when present,
sanitized check output, status diagnostics, and sanitized profile/preflight
snapshots when the run recorded them.
Raw text transcripts such as review and remediation artifacts are excluded
unless `--include-raw-transcripts` is passed. Disabling redaction requires both
`--no-redact` and `--i-understand-the-risks`.
When a repository-level suppression audit exists, the bundle also includes a
redacted suppression-audit summary resolved from the owning repo, even for runs
stored under `.revrem/runs/<run-id>`.

Static HTML report command:

```bash
revrem report .revrem/runs/<run-id>                      # writes <run-dir>/report.html
revrem report .revrem/runs/<run-id> --output report.html # custom output path
revrem report .revrem/runs/<run-id> --format json        # machine index to stdout
```

`revrem report` is a read-only consumer: it reads a finished run's
`summary.json` + `events.jsonl` and renders a single self-contained HTML file
(plain HTML5 + inline CSS, no JavaScript or external assets, safe to upload as
a CI artifact and open offline). It never invokes a model or touches the
network. The default output is `<run-dir>/report.html`; pass `--output/-o` for
a custom path. With `--format json`, a machine-readable index is printed to
stdout instead (the `--output` flag is ignored in that mode — use a shell
redirect to write it to a file). The index is the minimum payload a CI comment
builder needs to summarize a run without re-reading raw events, and validates
against the `report-index-v1` schema. When a run fails in a structured phase,
the index includes a bounded, redacted `failure_summary` so CI comments and
Actions annotations can say why the run failed without requiring operators to
open raw artifacts. Both outputs are redacted by default;
disabling redaction requires both `--no-redact` and
`--i-understand-the-risks`, as with the bug-report bundle. If `events.jsonl`
is truncated or malformed, the report renders what is available and prints a
warning to stderr rather than failing the render — the report is diagnostic.
Triage artifacts referenced by `summary.artifact_paths.triage` are loaded only
when the resolved path remains inside the run directory; absolute paths and
`..` traversal are ignored.

The report body, in order: a **header** (run id, final-status badge with
distinct colours, base/HEAD, profile, per-phase harness/model, wall-clock
duration, and the mapped exit code); an **outcome summary** (stopped reason,
iteration count, check pass/fail tally, suppressed-finding count); **findings
& triage** (configured findings with severity, path, one-line summary, and
`f1:` fingerprint; suppressed findings labelled with provenance; a pointer to
`triage-N.json` when the run dir contains one); **checks** (command, status,
message, and iteration from `check_result` events); **cost & budget** (tokens,
USD, charge events, and any budget-ceiling breach — unreported costs render
`not reported`, never a fabricated `0`); **diff stats** (only when captured in
the run's artifacts; otherwise `diff stats unavailable for this run` — the
report never shells out to `git`); a **timeline** of `phase_start`/`phase_result`
events; and a **footer** with the RevRem version, schema versions consumed, a
"rendered from events.jsonl — no model was re-run" provenance line, and a
redaction notice. The HTML layout is deterministic (byte-stable across runs
and platforms) but is explicitly *not* a stable contract until the 0.9.0
freeze — only the `report-index-v1` JSON fields are versioned.

Local setup diagnostics:

```bash
revrem doctor --base main --check "pytest -q" --format json
```

`revrem doctor` validates deterministic preconditions before the first model
call: the working directory is inside Git, the base ref resolves and shares
history with `HEAD`, the effective artifact directory is writable, Codex is on
`PATH`, and configured check executables exist. If Git itself is missing, the
doctor returns a blocking `revrem.preflight.git_not_found` diagnostic instead
of crashing. Relative `--artifact-dir` values are resolved against the doctor
`cwd`, not the shell's current directory. When no artifact directory is
supplied, that effective path is the default `.revrem/runs/<timestamp>-<suffix>/`
tree that a normal loop run will create. It exits `4` for blocking setup
failures, `6` for warnings when `--strict` is used, and `0` when the local
preflight is clear. It warns when a profile explicitly disables a phase timeout
with `timeout_seconds = 0` and when the current locale is not UTF-8 capable,
because both conditions make unattended artifact generation less predictable.
Regenerate the diagnostics table with `scripts/dev-render-diagnostics` after
adding or changing diagnostic codes.

For failure triage by exit code and artifact family, see
`REVREM-GUIDE-001` (`docs/60-runbooks/guide-001-failure-diagnostics-guide.md`).

Normal live CLI runs use the same diagnostics path before the first model call.
When setup preflight blocks execution, RevRem writes `diagnostics.json`,
`summary.json`, and `events.jsonl` under the run artifact directory and exits
with code `4` without invoking review or remediation.

These management commands validate harness names, triage syntax, routing rules,
and route capability chains without invoking a model. Executable runs still
fail before remediation when the selected route names an unimplemented or
incapable harness without an explicit valid fallback.

The `--format` flag is accepted both before and after the subcommand, so both:
- `revrem config --format json set final-pr output.no_tty true`
- `revrem config set final-pr output.no_tty true --format json`

work for automation.

Profiles use `review.harness`, `triage.harness`, `remediation.harness`, and
`commit.harness` to select headless adapters. Codex, Claude, Gemini, opencode,
and KiloCode are executable when their installed CLIs satisfy the declared
capabilities. Override non-default executable names from the profile:

```toml
[profiles.multi.runtime.harness_executables]
claude = "/opt/claude/bin/claude"
gemini = "gemini-dev"
```

or for a single run:

```bash
revrem --profile multi --harness-bin claude=/opt/claude/bin/claude
```

Harnesses expose a schema-validated capability payload that records supported
phases, sandbox modes, timeout/cancellation support, structured output, and
cost reporting mode. Codex currently reports `cost_reporting = "none"`, so
token/USD budgets remain declared ceilings until a cost-aware harness emits
charges. The `fake` harness is reserved for deterministic test fixtures and is
hidden unless `REVREM_ALLOW_FAKE_HARNESS=1` is set. When enabled, it replays
local fixture files through RevRem's runner boundary and never shells out; it
is for tests and contract development, not production review.

Set `commit.enabled = true` or pass `--commit-after-remediation` only in a
worktree where it is acceptable for RevRem to stage all current changes with
`git add -A` after a verified remediation pass, while excluding the configured
artifact directory from staging. If a profile enables commits by default but a
single invocation should remain dry, pass `--no-commit-after-remediation` to
override that profile setting. The commit step is separate from the remediation
model: checks must pass first, RevRem skips the commit if there are no staged
changes, and RevRem runs `git commit` itself. The optional `commit.harness`
field selects the commit-message drafting adapter. Pass
`--commit-message-harness` to override that drafting harness for one run. The
remediation prompt explicitly tells the provider not to stage or commit, even
when repository instructions normally require implementation commits. RevRem
also snapshots `HEAD` around every remediation call and fails the phase with a
`diagnostics-remediation-*-failure.json` artifact if `HEAD` changes. This keeps
provider-created commits from being mistaken for verified RevRem commits; the
operator must inspect and recover any such unexpected commit explicitly.
The optional `commit.message_model` or `--commit-message-model` controls only the
read-only model call that drafts the commit subject. If no explicit
CLI value is supplied, the profile value is used; the built-in profile default
is `gpt-5.3-codex-spark`. With the default
prompt, RevRem normalizes the final subject to Conventional Commit syntax and
appends `(RevRem)`. If the commit-message model returns explanatory prose
instead of a subject, RevRem records `commit-N-message-fallback.json` with
`reason: "model_drafting_invalid"` and uses the deterministic fallback subject
instead of committing the prose. Passing
`--commit-message-prompt` intentionally disables that default subject policy so
special-purpose commit formats can be tested without fighting the normalizer.
When the TUI reconstructs effective settings after a live run, map-entry
deletions (including route rows and harness-executable overrides) remain
explicit edits and are preserved if the operator saves the profile.
If a verified remediation pass produces no staged changes after checks pass,
RevRem stops the loop immediately with
`final_status: "clear"` and
`stopped_reason: "no_changes_after_remediation"`; the passing checks plus zero
staged diff are treated as deterministic clear evidence when the preceding
review status was still `unknown`. Auto-commit also requires a clean worktree
before the loop starts so unrelated local edits cannot be staged by the broad
`git add -A` step.

Commit hooks are part of the commit phase, not an afterthought. When `git
commit` appears to fail inside hooks, RevRem defaults to `commit.on_hook_failure
= "remediate"`: it leaves staged changes intact, records the hook output in
`commit-N.txt`, and injects that output into the next bounded remediation pass.
Use `commit.on_hook_failure = "stop"` or `--commit-on-hook-failure stop` when a
hook failure should end the run immediately with `stopped_reason:
"commit_hook_failed"`. Use `no-verify` only for explicit operator-controlled
flows; RevRem records that policy as `commit_no_verify: true` in `summary.json`
and runs `git commit --no-verify`. Once a later remediation pass and commit
succeed, RevRem clears `pending_check_failures` before writing `summary.json`
so the final status and summary flags stay aligned.

```bash
revrem --profile final-pr --commit-after-remediation
revrem --profile final-pr --commit-after-remediation --commit-message-model gpt-5.3-codex-spark
revrem --profile final-pr --commit-after-remediation --commit-message-prompt "Write a release-note style subject."
```

Use phase-specific reasoning-effort flags when one phase needs a different
cost/quality tradeoff:

```bash
revrem --profile final-pr \
  --review-reasoning-effort high \
  --triage-reasoning-effort low \
  --remediation-reasoning-effort medium \
  --commit-reasoning-effort minimal
```

Optional triage can run between review and remediation. It uses the configured
triage harness in read-only mode, writes `triage-N.txt` beside the review and
remediation artifacts, and passes a concise handoff plus the original
review/check context into the remediation prompt. This is intended for cheaper
interpretation models that can convert review prose into ordered action items
without editing the workspace:

```toml
[profiles.final-pr.triage]
enabled = true
model = "gpt-5.4-mini"
reasoning_effort = "low"
timeout_seconds = 300
on_invalid = "continue"
prompt = "Break down the review into confirmed actions, likely false positives, and verification steps."
```

When the triage output is JSON, RevRem treats it as a structured v1 artifact:
it stamps envelope fields, validates against `docs/52-api/schemas/triage-v1.schema.json`,
writes `triage-N.json`, and still includes the original review/check context in
the remediation prompt. Invalid structured triage writes `diagnostics.json` with
`revrem.triage.invalid_output`. The default `triage.on_invalid = "continue"`
fails safe by ignoring invalid triage guidance; set `triage.on_invalid = "stop"`
when a workflow should halt on malformed triage output.

For v2 triage, RevRem performs narrow pre-validation repairs for common review
model drift: review priority labels such as `P2` are translated to schema
severities, `needs_more_info.info_requested` arrays of strings are joined into
a single newline-delimited string, and misplaced per-finding
`definition_of_done` string lists are moved into
`prompt_requirements.definition_of_done`. Mixed arrays and non-string values
still fail validation. Recovered repairs are recorded in
`triage-N.json.parsing_warnings` and mirrored into
`summary.triage_diagnostics`, so routing can continue without hiding the model
drift from operators. The v2 prompt tells models to preserve `f1:` fingerprints
when present and to use `review-comment:<1-based-order>` with a parsing warning
for uniquely identifiable review comments that lack a stable finding ID. RevRem
classifies that deterministic fallback as an informational triage diagnostic
rather than a warning because native review providers do not always emit stable
`f1:` IDs.

`runtime.inner_check_retries` / `--inner-check-retries` can run a bounded
remediation-check retry inside the same outer iteration. When post-remediation
checks fail and retries remain, RevRem feeds the check output directly back to
remediation, writes retry artifacts such as `remediation-1-retry-1.txt` and
`check-1-retry-1-2.txt`, and reruns checks before spending another full review
pass. The dogfood profile sets this to `1`; the default for other profiles is
`0`, preserving the older review-remediation-check-review rhythm. If every
failed check is a RevRem-enforced timeout (`Command timed out after ...` in the
check artifact), RevRem does not spend the inner remediation retry. It keeps
the check failure pending and emits a warning so the operator can increase
`--timeout-seconds`, narrow the checks, or rerun locally after investigating
the slow command.
Each iteration keeps the latest `checks` list for compatibility and also
records `check_attempts` so operators can see earlier failed attempts that were
fixed by an inner retry. The terminal summary prints a compact retry note with
the first failed command and the latest retry status.

The on-disk artifact stems keep the operator-friendly `-retry-N` suffix,
but the `iteration` field on `phase_start` and `phase_result` events uses
a schema-compatible dotted label instead. A first retry of iteration 1
appears on disk as `remediation-1-retry-1.txt` while the corresponding
`phase_start` / `phase_result` events carry `"iteration": "1.1"`; checks
that run under that retry extend the sub-index to `"1.1.1"`, `"1.1.2"`,
etc. Both forms fit the `events-v1` schema's `iteration` pattern, so
`events.jsonl` produced by a run that actually triggers an inner-check
retry validates against `docs/52-api/schemas/events-v1.schema.json` end
to end.

For routing, use `triage.contract = "v2"` plus
`triage.routing.enabled = true`. RevRem validates `triage-v2`, resolves the
effective route through profile policy, writes `routing-N.json`,
`remediation-N-prompt.txt`, and `routing-outcome-N.json`, and emits
`routing_decision` / `routing_outcome` events into `events.jsonl`. Prompt and
routing artifacts are also listed under `summary.artifact_paths.prompts` and
`summary.artifact_paths.routing` for auditability; treat prompt artifacts as
sensitive transcript-like local data. In `routing-N.json`, `prompt.bytes` is
the UTF-8 byte size of the written prompt artifact, and
`effective_route.timeout_seconds` records the timeout RevRem will pass to
remediation execution after inheritance and CLI caps. If a route omits
`timeout_seconds`, it inherits the effective remediation phase timeout,
including `--remediation-timeout-seconds`. An explicit CLI positive
`--timeout-seconds` or `--remediation-timeout-seconds` is treated as an upper
bound for routed remediation, so a route saved with `timeout_seconds = 0`
remains unbounded only when the operator does not supply a positive CLI cap.
Explicit CLI `--timeout-seconds 0` or
`--remediation-timeout-seconds 0` keeps the normal zero-means-unbounded
semantics and does not cap route timeouts; `0` in the routing artifact means
unbounded.

The v2 triage prompt includes the configured route table, including route
names, harnesses, models, reasoning effort, timeout, sandbox, and fallback;
unbounded route timeouts are rendered as `timeout=none`, and route proposals
must encode that as integer `timeout_seconds = 0` rather than JSON null. RevRem
normalizes provider output that makes this specific mistake and records an
info-level triage note. Profile `triage.prompt` text is added as extra
priority guidance after the selected structured triage contract; it does not
replace the JSON schema instructions required for v2 routing. Codex triage
should use `low` or higher reasoning
effort. RevRem rejects Codex `--triage-reasoning-effort minimal` because
inherited Codex tools can make the provider request fail before structured
triage output is produced. The wizard treats stale Codex triage profiles that
still contain `reasoning_effort = "minimal"` as `low`, including when the
operator chooses the profile/current reasoning-effort option.
Triage route proposals should use those exact route names. Built-in route rank
aliases include the historical `frontier-thinking`/`midtier-coder` names and
the project-local `codex-frontier`/`codex-midi` names, so a proposal can
intentionally select the frontier Codex route when policy permits escalation.
The project-local `default` and `dogfood` profiles route high-risk findings,
review-classification/security findings, the
`sensitive-domain:security-review-routing` safety signal, and explicit
`routing-policy-correctness` / `model-escalation-policy` safety signals to
`codex-frontier` and explicitly disallow model de-escalation for those safety
rules; localised medium-risk CLI/operator workflow and local timeout/config
precedence fixes stay on `codex-midi`, and four-or-more-module changes route to
`gemini-pro` with `codex-midi` fallback. Triage should not escalate every
timeout/config finding by default; reserve `codex-frontier` for reviews that
describe active cancellation failure, runaway execution after an operator
requested a cap, finding-hiding, security, or multi-phase safety impact.
When `routing-N.json.policy_decision.decision` is `proposal_accepted` and
`matched_rule_ids` is non-empty, the model proposal matched the effective route
and a profile rule also supported that same choice. `policy_override` is
reserved for cases where policy changed at least one proposed route field.
If routing is disabled, structured triage still forwards prompt requirements
such as `triage_prompt_draft`, `definition_of_done`, required fragments, and
risk classification in the remediation handoff.

Codex-only routing profile:

```toml
[profiles.secure.triage]
enabled = true
contract = "v2"
harness = "codex"
model = "gpt-5.4-mini"

[profiles.secure.triage.routing]
enabled = true
default_route = "midtier-coder"

[[profiles.secure.triage.routing.rule]]
id = "security-frontier"
when.domain_tags_any = ["security", "auth", "secrets", "pii"]
then.route = "frontier-thinking"
then.allow_model_deescalation = false
then.prompt_fragments = ["engineering-principles", "security-checklist"]

[profiles.secure.triage.routes.frontier-thinking]
harness = "codex"
model = "gpt-5.5"
reasoning_effort = "high"
timeout_seconds = 1800
sandbox = "workspace-write"

[profiles.secure.triage.routes.midtier-coder]
harness = "codex"
model = "gpt-5.4-mini"
reasoning_effort = "medium"
timeout_seconds = 900
sandbox = "workspace-write"
```

Configured `then.prompt_fragments` are trusted operator policy. If a configured
fragment cannot be resolved, RevRem fails before remediation so the profile can
be fixed. Triage v2 output can also suggest `prompt_requirements.required_fragments`,
but those names are model-generated guidance: unresolved triage-suggested names
are ignored with a visible remediation-prompt warning instead of aborting the
loop. Built-in fragment names are `architecture-checklist`, `atomic-task-list`,
`definition-of-done`, `engineering-principles`, `regression-test-checklist`, and
`security-checklist`.

Multi-harness routing profile:

```toml
[profiles.multi.runtime.harness_executables]
claude = "claude"
gemini = "gemini"
opencode = "opencode"
kilo = "kilo"

[profiles.multi.triage]
enabled = true
contract = "v2"
harness = "gemini"
model = "gemini-3-flash"

[profiles.multi.triage.routing]
enabled = true
default_route = "midtier-coder"

[[profiles.multi.triage.routing.rule]]
id = "sensitive-frontier"
when.safety_signals_any = ["sensitive-domain:auth", "sensitive-domain:secrets"]
then.route = "frontier-thinking"
then.allow_model_deescalation = false

[profiles.multi.triage.routes.frontier-thinking]
harness = "claude"
model = "sonnet"
reasoning_effort = "high"
timeout_seconds = 1800
sandbox = "workspace-write"
fallback = "midtier-coder"

[profiles.multi.triage.routes.midtier-coder]
harness = "gemini"
model = "gemini-3-flash"
reasoning_effort = "medium"
timeout_seconds = 900
sandbox = "workspace-write"
fallback = "efficient-coder"

[profiles.multi.triage.routes.efficient-coder]
harness = "kilo"
model = "provider/model"
timeout_seconds = 300
sandbox = "workspace-write"
```

Use `revrem policy lint --profile multi` to verify rule and fallback chains,
`revrem triage explain <run-dir>` to inspect one routing decision, and
`revrem policy review --artifact-dir <run-dir>` to summarize route outcomes
without printing full prompts.
For live routed smoke tests, inspect the temporary run directory reported by
pytest on failure or rerun with `-s` while debugging. A successful routed smoke
writes `summary.json`, `events.jsonl`, `routing-1.json`,
`remediation-1-prompt.txt`, `remediation-1.txt`, and
`routing-outcome-1.json`; `routing-1.json.effective_route.harness` identifies
the selected secondary provider.

For one-off dogfood runs, CLI flags can override the profile's triage and
routing controls without editing `.revrem.toml`:

```bash
revrem --profile dogfood --triage --triage-contract v2 --routing
revrem --profile dogfood --routing --route gemini-pro
revrem --profile dogfood --no-triage --no-routing --dry-run --summary-format json
revrem --profile dogfood --no-allow-model-escalation
```

Use `--review-harness`, `--triage-harness`, `--remediation-harness`, and
`--commit-harness` to override the per-phase harnesses. Use `--triage-model`,
the phase-specific model/effort flags, and the phase-specific timeout flags to
override model context. For Codex phases, omitting `model` is a valid provider
default and the wizard leaves the generated command without `--model`; prompted
non-Codex harnesses still need a resolvable model before the wizard offers
provider-running actions. `--timeout-seconds` remains a shared fallback;
`--review-timeout-seconds`, `--triage-timeout-seconds`,
`--remediation-timeout-seconds`, `--commit-timeout-seconds`, and
`--check-timeout-seconds` override only their named phase. Use `--route` to
force an existing route from the selected profile for one run, and
`--routing-strict` or `--no-routing-strict` to control whether an unavailable
selected route is a hard failure. When strict routing is enabled, RevRem stops
on the selected route's capability or budget
failure even if that route names a fallback. Disabled routing may carry draft
routes during normal runs, but references inside the route table are still
validated.

Triage-specific CLI overrides do not enable triage by themselves. When the
selected profile has triage disabled, add `--triage` before passing
`--triage-model`, `--triage-harness`, `--triage-reasoning-effort`,
`--triage-contract`, `--triage-timeout-seconds`, `--routing`, `--route`,
`--routing-strict`, or model-escalation routing flags. RevRem fails before any
provider call if those flags are supplied while triage remains disabled, so an
operator does not think a routed run occurred when the triage phase was skipped.

Executable route validation is opt-in when routing is disabled:

```bash
revrem policy lint --profile dogfood --executable-routes
revrem doctor --profile dogfood --validate-routes
```

Use those checks before enabling a draft Gemini or Claude route. Without the
opt-in flag, normal lint and doctor runs do not require disabled draft route
harnesses to be installed.

Structured triage is also the suppression-aware path. Add an explicit
suppression when a fingerprinted finding is accepted, tracked elsewhere, or
known to be a false positive:

```bash
revrem suppress add f1:c6ace015ccd20120 \
  --summary "Accepted generated-code finding" \
  --rationale "Generated fixture is intentionally vulnerable for tests." \
  --severity medium
```

Repo-local suppressions live in `.revrem/suppressions.toml`; user-local
suppressions live in `~/.config/revrem/suppressions.toml`. Repo suppressions
win when both scopes contain the same fingerprint. `revrem suppress check
<fingerprint>` exits `0` when suppressed and `2` when not suppressed. Critical
findings require `--critical-override` and an expiry within 30 days. Each
mutation appends to a local audit JSONL file. Suppressed findings remain visible
in `triage-N.json` under `suppressed_findings`; if every confirmed finding is
suppressed, RevRem stops with `stopped_reason: "all_findings_suppressed"`
without running remediation and records `suppressed_findings_count` in
`summary.json`. If structured triage returns only `rejected_findings` and no
confirmed or `needs_more_info` items, RevRem stops without remediation only
when there are no pending check failures; otherwise it continues the loop with
the unresolved check context. If a suppression file cannot be parsed or read,
structured triage emits a warning and continues without applying suppressions.
`revrem doctor` warns about expired suppressions and unsupported future
fingerprint versions.

Profiles can declare the expected suppression write policy:

```toml
[profiles.final-pr.suppressions]
scope = "repo"
```

`scope = "repo"` is the default and keeps project-wide dismissals reviewable in
the repository. `scope = "user"` is for personal local dismissals that should
not affect other operators. Explicit `revrem suppress add --scope ...` usage
still controls each mutation.
Bug-report bundles include a redacted suppression audit summary by default; raw
audit logs are included only with the same raw transcript opt-in used for review
transcripts.

### Current CLI boundary

Rich progress is available via `--progress-style rich` when the optional
`progress` extra is installed. The `tui` extra includes Rich as well as
Textual. In Rich output, the active run is maintained in a compact in-place
RevRem panel with the most recent events only. The timestamp is dimmed, the
phase/action word and status word are highlighted, labels are cyan, and model
or review text is rendered literally so markup-like review output cannot break
the display. Terminal-title escape output is suppressed in Rich mode because
some terminals render OSC title bytes inside the live panel instead of consuming
them.

For headless runs (CI, redirected output), pass `--no-tty` to suppress ANSI
escape sequences, progress spinners, and terminal-title writes on stderr. The
same suppression also triggers automatically when the `CI` environment variable
is set (GitHub Actions, CircleCI, Travis, Jenkins, and most other providers set
it), so a standard CI run needs no RevRem-specific flag. The recommended CI
invocation is `--progress-style compact --no-tty --summary-format json`:
compact progress is line-oriented and greppable, and `--summary-format json`
prints canonical `summary.json` to stdout for downstream tooling (use
`--summary-format both` for a human-readable text block followed by the JSON).
`events.jsonl` and `summary.json` are always written before exit, including on
the cancel path.

### Hands-off CI (GitHub Action)

The `revrem` GitHub Action (this repo's `action.yml`) runs a profile on a pull
request, uploads a redacted HTML report, and posts a single updatable PR
comment summarizing the result. The default `auto` mode installs the source
from the Action's own directory at the selected revision, even before the
package is published. Pin the Action to a reviewed commit for reproducibility.
Passing `revrem-version` selects that PyPI version. Explicit `install-mode: pypi`
uses the Action's PyPI pin unless overridden. For editable development use
`install-mode: local`.

Provider-backed GitHub CI makes paid model API calls. Do not enable the
credentialed Action on a repo until the expected provider spend is acceptable
and explicit limits are set. For non-commercial hobby use, start with local
runs or a manual-only workflow, set `max-usd` / `max-tokens`, keep
`max-wall-seconds` bounded, and avoid broad automatic triggers. A small number
of dogfood runs can cost several dollars if the model provider accepts the
requests; quota or billing exhaustion is reported explicitly as
`provider_quota_exhausted` / `provider quota exhausted` in the PR comment,
Actions annotation, and HTML report.

The Action install tests execute Bash. Local runs without Bash skip only the
shell cases. CI requires Bash and fails if it is missing.

This repository includes a no-provider smoke workflow,
`.github/workflows/revrem-action-smoke.yml`, for validating the composite
Action surface on a GitHub-hosted runner before spending provider budget. It is
triggered on PR updates and also supports `workflow_dispatch` once the workflow
is registered on the default branch. It installs a temporary `action-smoke`
profile under `$HOME/.config/revrem/profiles.toml`, enables the gated fake
harness with `REVREM_ALLOW_FAKE_HARNESS=1`, points
`REVREM_FAKE_HARNESS_FIXTURE_DIR` at the checkout's test fixtures (excluded
from the installed wheel), runs `uses: ./` with
the default source install, and asserts the generated `summary.json`, HTML report,
and JSON report. It does not start `openai/codex-action`, read `CODEX_API_KEY`,
post a PR comment, upload raw artifacts, or invoke a model provider.

Before the workflow exists on the default branch, test it through the PR trigger
by pushing a normal commit. After it is registered on the default branch, it can
also be run manually:

```bash
gh workflow run "RevRem Action smoke" --repo GitCmurf/revrem --ref feat/v0.5.0-tier1-report-and-action
gh run list --repo GitCmurf/revrem --workflow "RevRem Action smoke" --branch feat/v0.5.0-tier1-report-and-action --limit 1
gh run watch --repo GitCmurf/revrem <run-id> --exit-status
```

Only after this smoke workflow is green should a release-candidate branch run
the credentialed dogfood workflow. This repo's paid dogfood PR workflow is
label-gated: it runs only on non-fork PRs that carry the `run-dogfood` label,
and it keeps explicit `max-usd`, `max-tokens`, and wall-clock ceilings.

```yaml
# .github/workflows/revrem-pr.yml
name: RevRem
on:
  pull_request:
    branches: [main]
permissions:
  contents: read
  pull-requests: write
jobs:
  revrem:
    if: github.event.pull_request.head.repo.fork == false && contains(github.event.pull_request.labels.*.name, 'run-dogfood')
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - name: Install dogfood dependencies
        run: |
          python -m venv .venv
          ./.venv/bin/python -m pip install --upgrade pip
          ./.venv/bin/python -m pip install -e ".[dev]"
          ./.venv/bin/python -m pip install "meminit @ git+https://github.com/GitCmurf/meminit.git@63547bc79f46200d25e4b7375b5c661f64aa34f8"
      - name: Start Codex proxy
        uses: openai/codex-action@v1
        with:
          openai-api-key: ${{ secrets.CODEX_API_KEY }}
      - uses: owner/revrem-action@v0.5.0   # or uses: ./ to dogfood this repo
        with:
          base: origin/main
          profile: default
          routing: "false"
          max-usd: "1.00"
          fail-on-findings: "false"
          checks: |
            ./.venv/bin/ruff check .
            ./.venv/bin/mypy src
            ./.venv/bin/lint-imports
            ./.venv/bin/meminit check --format json
            ./.venv/bin/pytest -q
            git diff --check
        env:
          CODEX_API_KEY: ${{ secrets.CODEX_API_KEY }}
```

The action does not check out the repo itself — the caller must (with
`fetch-depth: 0` so the base ref resolves). A credentialed Codex-backed
workflow must also install and configure Codex before invoking RevRem; the
example uses `openai/codex-action@v1` once to start the Codex proxy so later
steps can call `codex`. The caller also owns any check-command toolchain:
dogfood-style profiles that run `ruff`, `mypy`, `lint-imports`, Meminit, and
pytest should install those tools first and either put them on `PATH` or pass
explicit `checks` entries that point at the created environment. It runs revrem
headless
(`--no-tty --progress-style compact --summary-format json`), discovers the run
directory from the JSON `artifact_dir` on stdout (never by globbing
`.revrem/runs/`), then renders and uploads the redacted HTML report and posts
the PR comment. The exit code is mapped last, after artifacts and comment land:
0 (clear) passes; 1 (typed runtime error) fails with the redacted
`failure_summary` when available; 2 (findings remain) respects
`fail-on-findings`; 3 (budget ceiling) and 4/5 (setup/cancel) fail the job.
The final exit-mapping step tolerates a missing `REVREM_STDERR` export, so a
setup failure before the action creates its scratch stderr file does not mask
the original error with a shell `nounset` failure.

The `routing` input is an optional profile override. Leave it empty to use the
selected profile, set `"true"` to force routing on, or set `"false"` for
Codex-only CI environments where secondary harnesses such as Gemini are not
installed. Setup failures print RevRem stderr and the latest preflight
`diagnostics.json` when one exists, using a Python/pathlib lookup rather than
GNU-only `find` flags, so missing executables or dirty-worktree blocks are
visible in the Actions log on Linux and macOS runners.

**Least privilege** is declared on the caller workflow: `contents: read`,
`pull-requests: write`. **Fork PRs** should not receive model-provider secrets:
credentialed dogfood workflows should skip fork PRs at the job level and should
require an explicit operator signal such as this repo's `run-dogfood` label
before spending provider budget. The composite action's comment step has its
own defense-in-depth gate on
`github.event.pull_request.head.repo.fork == false` (compare to the boolean,
not the string `'true'` — the latter always evaluates true under GitHub Actions'
type coercion and never actually skips). The action never uses
`pull_request_target`.
**Privacy**: the uploaded HTML report and the comment body are redacted by
default by `revrem report`. `raw-artifacts: true` additionally uploads the run
directory **verbatim and unredacted** — it contains raw prompts, model output,
check output, and local paths, so enable it only on trusted repos. The PR
comment body is bounded — at most the top 5 findings — and never embeds raw
model output or stderr.

`revrem --summary-format json` is the contract other providers build on: any
CI provider that can run a Python tool and capture JSON stdout (GitLab CI,
Buildkite, Jenkins, a generic shell loop) can run revrem headless and call
`revrem report --format json` to get the same machine index this Action's
comment builder consumes.

`revrem ui` is available as a dependency-gated Textual interface:

```bash
./.venv/bin/pip install -e ".[tui]"
./.venv/bin/revrem ui
./.venv/bin/revrem ui --profile final-pr
```

Without the `tui` extra, `revrem ui` exits cleanly with an installation hint.
The CLI remains the authoritative execution path. The TUI now opens on the
Loop workspace: a real Textual `LoopDiagram` with one focusable phase card per
phase, config-truthful loop rails, and an editable triage route table when
routing is enabled. Enabled and disabled phases render as `●` and `○`; the
left gutter uses box-drawing return rails for the outer review loop and the
inner remediation/check retry loop. Workspaces are `1` loop, `2` run,
`3` profiles, and `4` prompts. The loop workspace edits a working copy in
memory. `Left` and `Right` cycle through the workspaces with wraparound; number
keys jump directly. Header tabs use semantic active styling without brackets,
while footer brackets consistently denote pressable keys. The Next Run summary
distinguishes replayed settings from subsequent `Modified` operator edits. That
summary states the profile, review input, effective launch source, and concise last-run
origin. An editable Run Settings card immediately below it owns base, maximum
iterations, and final review. It says `initial review file: none` for a fresh run and shows the path
when feedback is selected. New summaries replay from structured
`resume_config`, so redaction in diagnostic command text cannot silently select
an older run. The loaded profile, loop draft, origin, pending review, preview,
and launch plan share one session state. Compatible actionable review feedback
is preselected; press `u` to switch between reuse and a fresh review. Older
actionable feedback from another Git state remains visible but is not selected
automatically; `u` selects the read-only stale-validation path and `v` shows
bounded details. Press `s` to persist the authored raw profile delta through
`profiles.save_profile_raw`. Press `r` or `d` to execute the validated in-memory
working copy without saving it. The TUI records that effective configuration as
a profile-snapshot run artifact; bundled profiles are therefore runnable while
remaining read-only. Clone a bundled profile only when its changes should persist.
Last-run provenance uses human calendar labels such as `today`, `yesterday`, or
the weekday plus a compact time rather than exposing storage timestamps.

Textual mounts before profile, catalog, history, and review discovery. Those
reads produce one complete bootstrap result, installed atomically before the
workbench is shown, so inactive workspaces and split profile/origin state cannot
leak into the first completed frame. The startup pane remains visible until
those background reads complete;
`--skip-splash` removes branding but not loading feedback, and a slow-load
message appears after ten seconds rather than exposing partial state.

Loop keys are contextual: `j`/Down and Up move phase focus, `Enter` expands,
collapses, or enters triage route-row selection, `space` toggles phases that
can be disabled, `m` cycles harness, `f` cycles reasoning effort, `M` edits
model, `t` edits timeout, `b` edits base, `i` edits max iterations, and `F`
toggles final review.
`e` edits the focused scalar prompt field (`triage.prompt` or
`commit.message_prompt`), `g` opens the prompt library to apply a selected asset
to that scalar prompt field, and `a` adds a route when triage is focused.
Free-text fields are validated at save time. Route rows edit through the same
working copy and explicit `s` save; route deletion is not available yet because
the current profile-save primitive is merge-only.

Checks always includes RevRem's built-in worktree-cleanliness check, even when
there are no configured commands. Focus Checks and press `p` to choose from
repository-detected recommendations, deduplicated command sets from recent
repo-local runs, custom commands, or built-in cleanliness only. `I` edits the
number of check-failure remediation retries. Press `?` or `h` for the scrollable
contextual help modal; `Esc`, `?`, or `h` closes it without changing the footer.

There is no runtime "copy SVG" command in the TUI. The project uses Textual's
SVG export in the test harness for checked-in snapshots; for ad hoc operator
captures, use the terminal's screenshot/copy support.

The Profiles workspace is now a grouped save/load picker: project/user
profiles appear under "yours" and bundled expert profiles appear under
"presets". `Enter` loads the highlighted profile into the Loop workspace.
Bundled presets are loadable guidance profiles but remain read-only on save;
clone them before editing. The profile lifecycle keys still shell through
`revrem config`: `d` dry-runs, `r` confirms/starts a live run, `e` edits the
owning config, `n` creates, `c` clones, `x` exports, `i` imports outside the
Loop workspace, and `delete` deletes through `revrem config delete --yes`.

The Prompts workspace lists built-in prompt fragments and triage contracts.
When entered from Loop with `g`, `Enter` applies the highlighted asset's full
text to the targeted scalar prompt field and returns to Loop. When opened
directly with `4`, `Enter` only reports the highlighted asset. Editing
`triage.routing.rule[].then.prompt_fragments` lists is deferred because that
shape is list-valued while the current working-copy editor writes scalar dotted
keys.

Run controls remain in the Run workspace: `r` confirms/starts a real live run,
`k` cancels an active live run, `l` toggles events/logs, and `o` surfaces the
artifact directory. `Esc` exits route selection, returns focus, or cancels a
prompt; `h`/`?` toggles contextual help, and `q` quits. Loading another profile
into the loop is blocked while the current loop has unsaved edits, so a profile
switch cannot silently discard the working copy.

Live TUI runs are experimental but use the same execution path as the CLI. The
TUI controller starts a managed `revrem` subprocess with the selected profile,
forces machine-friendly child output (`--no-tty`, `--pending-review ignore`,
`--summary-format json`), reads the child run's `events.jsonl` during refresh,
and renders those events into a live Loop view. The Run workspace reuses the
same phase geometry as the editable Loop screen while switching to status
glyphs: `✓` done, `▶` running, `·` pending, and `⤫` disabled. Runner phase
names are mapped explicitly (`remediate` displays as remediation, and checks
come from `check_result` events), so the monitor reflects the actual event
stream rather than a guessed phase vocabulary. The event/log pane shows the
recent event tail by default; press `l` to toggle between events and live
stdout/stderr buffers, and press `o` to surface the active artifact directory.
There is no pause key because the live-run controller has stop/cancel semantics
but no pause/resume primitive.
During a live refresh, the monitor updates content in place and does not force
workspace or pane focus changes; operators can keep working in Profiles/Loop/
Prompts while the background run continues to stream.
Profile updates performed in-session (for example via `e`/Edit) are re-resolved
before the next live launch so changed settings (like `output.artifact_dir`) take
effect immediately. If an edited profile is malformed, the refresh is rejected with
a non-fatal notification, and the current in-session profile remains active.
Cancellation runs in a background worker and sends `SIGINT` to the child process
group first, so a normal active run writes the standard `cancellation` event and
`summary.json` with exit code `5`; `SIGTERM` and `SIGKILL` are reserved for
forced cleanup if the child does not exit. Once the child acknowledges `SIGINT`
with its `cancellation` event, the controller allows one additional bounded grace
interval for `summary.json` finalization before escalating. A direct interrupt
path that exits before writing `summary.json` now surfaces as
`interrupted-before-run-initialized` in the TUI monitor. The controller snapshots descendant
PIDs before cancellation and performs bounded cleanup of those known nested
provider children after the managed child exits. When no live run is active, cancellation is a no-op with
explicit feedback. Quitting during an active live run requires a second `q`,
then uses the same cancellation path before the TUI exits. If a profile points
at a reused explicit artifact directory, the live monitor ignores stale
`events.jsonl` and `summary.json` files until the child creates replacements for
the current run.

Codex, Claude, Gemini, opencode, and KiloCode are executable
review/remediation harnesses through the shared adapter boundary. Their CLIs
must be installed and discoverable through `PATH`,
`runtime.harness_executables`, or `--harness-bin`. Reserved harness names
remain valid management syntax but fail fast on executable runs.

External review harnesses do not have Codex's native `codex review --base`
command, so RevRem supplies a review prompt that includes base/working-directory
metadata plus a generated read-only context bundle: `git status --short`,
`git diff --stat <base>...HEAD`, `git diff --name-status <base>...HEAD`,
`git diff <base>...HEAD`, `git diff --cached`, and `git diff`. This lets Gemini
and other prompted providers review the actual patch even when their headless
read-only mode denies shell tools. External review harnesses must return an
explicit `REVIEW_STATUS` line; Codex native review remains classified through
its finding markers and conservative clear-prose examples because RevRem does
not control the native review prompt. Review is always invoked in read-only
mode; for native Codex review this is enforced with
`codex review -c sandbox_mode="read-only"` because that subcommand does not
offer a `--sandbox` flag. For Gemini this means `--approval-mode plan`.
Gemini remediation still uses `--approval-mode auto_edit` when workspace writes
are allowed. Review prompt and full generated context artifacts are listed under
`summary.artifact_paths.prompts` and `summary.artifact_paths.contexts`; the
review transcript itself remains under `summary.artifact_paths.reviews`. The
provider-facing external review prompt is bounded by
`runtime.external_review_input_chars` / `--external-review-input-chars`; RevRem
trims by character count with an omission marker rather than attempting
provider-specific token accounting. When no CLI/profile cap is set, prompted
review harnesses use the conservative `80000` character default, while Gemini
Pro review models use a `95000` character model-aware default that still stays
under the current Gemini `--prompt` delivery guard. Phase-start progress and
events report whether the generated review context was supplied in full or
truncated, and completed summaries copy the latest prompted-review boundary into
`summary.external_review_coverage`. The default truncation policy is `warn`,
which sends the bounded prompt and records that the result covered only the
supplied prompt. Use `--external-review-truncation-policy fail` or
`runtime.external_review_truncation_policy = "fail"` for high-trust runs that
must stop rather than accept a truncated prompted review as clear. Gemini CLI is
currently invoked with
`--prompt` for prompt-bearing phases because direct `gemini --prompt` probes
succeed while
large stdin review dogfood runs have repeatedly timed out with no provider
output. RevRem refuses Gemini `--prompt` delivery above its current `100000`
byte CLI-delivery guard, which stays below common Linux per-argument limits;
lower `--external-review-input-chars`, use a smaller diff, or use a different
review harness when the generated prompt is larger. This cap is a CLI delivery
guard, not a claim about the Gemini model's API context window.

Native Codex review diagnostics are captured when the transcript contains
meaningful provider evidence, such as the bounded Codex startup banner, raw
provider finding JSON events, configuration mismatches, or a subprocess failure.
RevRem writes `diagnostics-review-*-observation.json` and mirrors those entries
into `summary.phase_observations`. Banner parsing is scoped to the `OpenAI
Codex v...` startup block so reviewed source snippets such as `model: ...` or
`sandbox: ...` are not treated as provider configuration. Raw provider finding
events are retained as artifact context and do not create terminal warnings by
themselves. Failed review phases also write
`diagnostics-review-*-failure.json`, mirrored under `summary.phase_failures`,
with the classified provider failure, transcript sizes, and a redirected
low-effort retry command. When the final review fails after remediation and all
checks passed, the terminal summary says so explicitly so operators can
distinguish product-code/check success from reviewer subprocess failure.

If an external review or remediation subprocess fails with a known transient
provider-side error, such as an OpenCode server error or a temporary rate-limit
response, RevRem records `review-N-attempt-1.txt` or
`remediation-N-attempt-1.txt`, emits a retry progress event, waits
`runtime.provider_retry_backoff_seconds`, and retries up to
`runtime.provider_retry_attempts` total attempts. Defaults stay conservative at
two attempts and one second of backoff; the project-local dogfood profile uses
three attempts and five seconds of backoff for watched, expensive loop runs.
CLI contract errors, auth/setup failures, quota exhaustion, RevRem-enforced
subprocess timeouts, unavailable provider models, and Codex native review
failures are not retried.

Progress output intentionally summarizes prompt-bearing commands. Phase start
lines show the executable role, model, effort, timeout, sandbox, prompt size,
delivery mode, and config source without repeating raw CLI syntax. For example:
`opencode run · opencode/minimax-m3-free · n/a effort · timeout=0 · sandbox
read-only · prompt=80.0k file · source=profile+cli`. Exact argv and prompt
artifacts remain in `events.jsonl` and the run artifact directory. OpenCode
receives prompt-bearing phases through `opencode run --file <prompt-artifact>`,
plus a short positional instruction, not through stdin, so large RevRem prompts
stay out of process listings and match OpenCode's headless CLI contract.
Gemini receives prompt-bearing phases through `gemini --prompt <prompt>`;
phase-start event `command` metadata redacts the prompt value while preserving
prompt delivery, character count, byte count, and the saved prompt artifact.
Long-running
model subprocesses emit `waiting` progress every five minutes without changing
timeout behavior; `timeout=0` still means RevRem does not enforce a subprocess
deadline. For prompted review harnesses, waiting messages add a stronger
diagnostic after `runtime.external_review_warning_seconds` /
`--external-review-warning-seconds` elapses, explaining that provider output is
not available until the subprocess exits. If the host is suspended while a
provider subprocess is running, terminal wall-clock timestamps may jump even
though the elapsed provider-wait counter advances from monotonic/runtime time;
interpret those gaps as host sleep unless other provider failure evidence is
present. Set
`REVREM_OPENCODE_DEBUG=1` to add OpenCode provider logs
(`--print-logs --log-level INFO`) to OpenCode phase commands during local
diagnosis. When a review reports `findings` without Codex-style `[P1]` finding
bullets, RevRem prints the leading review line before the status so operators
can see the context being passed to triage/remediation. Prompted-harness
`status-debug` output treats explicit `REVIEW_STATUS` as authoritative and
labels Codex-style bullet counts separately as `codex_bullets`; `tool_denial`
is reserved for provider-control denial evidence, not denial text echoed inside
reviewed diffs or test fixtures. Remediation failures
name the active harness, for example `gemini remediation failed`, and point to
the remediation artifact. Known provider-state failures are called out in the
same error; Gemini CLI and Codex Action proxy quota exhaustion are reported as
`provider quota exhausted`, OpenCode server-side failures include the provider
reference when one is present, and the full CLI stderr remains in the phase
artifact.

### Exit codes

- `0`: the loop ended clear.
- `1`: the utility itself failed, for example invalid arguments or a failed
  subprocess invocation.
- `2`: the utility completed but the bounded loop still has findings or pending
  check failures.
- `3`: a configured budget ceiling was reached before the next model call.
- `4`: setup diagnostics blocked execution before the first model call, or a
  resumability precondition failed.
- `5`: the operator cancelled the run with Ctrl-C/SIGTERM and RevRem wrote
  best-effort cancellation artifacts.
- `130`: operator interrupted a run before RevRem wrote summary artifacts
  (including direct-SIGINT termination paths); the TUI status shown is
  `interrupted-before-run-initialized`.
- `6`: `revrem doctor --strict` found warning-level diagnostics.

### Operator guidance

- Prefer a watched terminal for long runs.
- Keep `--max-iterations` small. Two remediation passes is the default safe
  posture; raise it only when the scope and verification budget justify it.
- Use a bounded `--timeout-seconds` value for slow review models. `0` disables
  subprocess timeouts and should only be used when an operator is ready to
  interrupt manually. Timeout artifacts include the command, cwd, timeout, and
  any partial stdout/stderr captured before the subprocess was killed.
  RevRem starts each child command in its own process group and kills the whole
  group on timeout, so wrappers that leave pipe-holding descendants behind do
  not block artifact creation indefinitely.
- Ctrl-C and SIGTERM are treated as controlled cancellation. RevRem restores
  terminal display state, kills the active child process group through the
  subprocess wrapper, emits a `cancellation` event, writes `summary.json`, and
  exits with code `5`. A repeated Ctrl-C/SIGTERM within five seconds is marked
  as forced cancellation but still follows the same best-effort artifact and
  exit-code path.
- Ensure `--base` names a local commit that shares history with `HEAD`. During
  branch-topology transitions, a stale local `main` can be unrelated to the
  active PR branch even when `origin/main` is correct. RevRem preflights this
  with `git merge-base HEAD <base>` and fails before launching Codex when the
  base is invalid.
- Keep checks deterministic and focused on PR readiness. Expensive full-suite
  checks are useful for a final pass, but narrow checks are better while the
  loop is still actively remediating.
- Inspect the working tree after each non-clear run before launching another
  remediation pass.
- Enable `--commit-after-remediation` only when automatic staging of the current
  worktree is intended. It is best suited to focused loop runs where each pass
  should become a reviewable checkpoint commit.
- Relative artifact directories that resolve inside the current worktree are
  excluded from the staged commit too, so `--artifact-dir artifacts/revrem`
  keeps generated loop transcripts out of the checkpoint commit. Paths that
  resolve outside `cwd` are left unstaged instead of being passed to
  `git reset`.
- Use `--debug-status-detection` when a run appears to keep remediating after
  the review text looks clear. The flag writes `*-status.json` files next to
  review artifacts and logs the compact reason for each clear/findings/unknown
  classification.
- Native Codex review output may append provider stderr/control transcript text
  after a clear prose summary. RevRem classifies the actionable review text
  before that transcript, so all-scope clear wording such as "No actionable
  correctness, security, or maintainability issues were identified" remains
  clear while transcript-only output still fails closed.
- Provider stderr/control transcripts are not actionable review feedback. If a
  review artifact contains only that transcript, RevRem classifies the review as
  `unknown` and stops before triage or remediation instead of letting transcript
  text seed a large triage prompt.
- If any review still classifies as `unknown`, the final text summary includes a
  warning and writes `unexpected-behavior-report.txt` in the artifact directory.
  Include that report, the referenced `review-N.txt`, and any
  `review-N-status.json` diagnostics when filing a RevRem bug report.
- `revrem bundle-bug-report` includes `review-N-status.json` status diagnostics
  by default, so you can share the structured status evidence without adding
  the raw transcript unless it is necessary for debugging.
- Use `--terminal-title` in a watched terminal to update the window/tab title as
  the loop moves between review and remediation phases, for example
  `rev 1/2 RevRem` and `rem 1/2 RevRem`. The tool uses terminal title-stack
  escape sequences to restore the previous title on exit where the terminal
  supports them, and emits both common window-title escape forms for broader
  terminal compatibility. In Rich progress mode, phase title updates are
  suppressed to avoid leaking OSC bytes into the live progress panel; use
  compact or verbose progress when terminal-tab title updates are more valuable
  than the Rich panel.
  Terminals that ignore those sequences will still run normally. RevRem also
  emits the cursor-show control on normal exit, termination, and terminal
  suspension signals so a forced stop is less likely to leave the cursor hidden.
- If a subprocess refresh times out while a remediation prompt is still being
  written, the loop retries without manually closing stdin so the child can
  keep receiving the buffered prompt while title updates continue.

### Development checks

Ruff is part of the required development gate. Install the project with dev
extras and run:

```bash
./scripts/dev-check
```

The wrapper runs tests, `ruff check .`, `mypy src`, and DocOps checks when
`meminit` is available.

## Release Dry Runs And Rollback

RevRem is published on PyPI as `revrem`. Maintainers validate each future
package release in three stages:

1. `workflow_dispatch` dry run builds, checks, signs, attests, and uploads
   artifacts without publishing.
2. `vX.Y.Z-rcN` tags publish to TestPyPI.
3. `vX.Y.Z` tags publish to PyPI and create the GitHub Release.

The release workflow validates that the tag matches `__version__` (including
`vX.Y.Z-rcN` tags for PEP 440 `X.Y.ZrcN` release-candidate versions), writes
`SHA256SUMS`, emits build-provenance attestations, and signs artifacts with
Sigstore. Rollback, yanking, and hotfix steps live in
`REVREM-RUNBOOK-001`; the release trust decision is `REVREM-ADR-011`.

### Related documents

- `REVREM-ADR-001` records why this is a Python CLI with companion skill
  guidance rather than a copied script or skill-only implementation.
- `REVREM-ADR-011` records the Trusted Publishing, provenance, and rollback
  release policy.
- `REVREM-RUNBOOK-001` gives the operator checklist for release dry runs,
  TestPyPI/PyPI publication, provenance checks, and rollback.
- `REVREM-PRD-001` defines the profile, progress, and TUI milestones.
- `REVREM-TEST-001` defines the verification gates for this utility.

## Version History

| Version | Date | Author | Changes |
|---|---|---|---|
| 1.84 | 2026-12-29 | Codex | Documented the default Action source install and explicit PyPI selection |
| 1.83 | 2026-09-01 | Codex | Documented repository-scoped profile editing, safety-preserving last-run replay, and durable inherited-map deletions |
| 1.82 | 2026-09-01 | Codex | Clarified that Codex automatic approval and explicit sandbox flags are mutually exclusive |
| 1.81 | 2026-09-01 | Codex | Documented current Codex automatic-approval mapping and text-only watched dogfood output |
| 1.80 | 2026-07-12 | Codex | Documented editable Run Settings, truthful built-in checks, detected/recent check selection, contextual phase actions, and modal help |
| 1.79 | 2026-07-11 | Codex | Documented atomic TUI bootstrap, focused Next Run presentation, explicit initial-review state, and stale-review validation selection |
| 1.78 | 2026-07-11 | Codex | Documented structured last-run replay, pending-review selection, effective timeout labels, and asynchronous TUI startup |
| 1.77 | 2026-07-10 | Codex | Documented the layered model catalog and local model invocation statistics |
| 1.76 | 2026-06-28 | Codex | Documented stale-review validation ordering before triage/routing/remediation |
| 1.75 | 2026-06-23 | Codex | Documented bundled expert profiles, examples, completions, demo regeneration, and the failure diagnostics guide |
| 1.74 | 2026-06-23 | Codex | Aligned the example paid dogfood workflow with the documented `run-dogfood` label gate |
| 1.73 | 2026-06-23 | Codex | Documented the no-provider GitHub Action smoke workflow and `run-dogfood` label gate before paid dogfood runs |
| 1.72 | 2026-06-23 | Codex | Documented scoped report artifact loading and missing-stderr tolerance in the GitHub Action exit mapper |
| 1.71 | 2026-06-23 | Codex | Documented the portable GitHub Action diagnostics fallback for setup-crash reports on Linux and macOS runners |
| 1.70 | 2026-06-23 | Codex | Documented CI cost risk, budgeted Action usage, and report-index failure summaries for quota/billing exhaustion |
| 1.69 | 2026-06-23 | Codex | Documented Codex Action proxy quota exhaustion classification as non-retryable `provider quota exhausted` |
| 1.68 | 2026-06-23 | Codex | Documented phase-failure diagnostics, bounded redacted provider excerpts in HTML reports, and explicit Action handling for typed exit code `1` errors |
| 1.67 | 2026-06-23 | Codex | Documented that typed failure outcomes still honor `--summary-format`, allowing CI automation to parse `artifact_dir` and render failed-run reports for exit code `1` |
| 1.66 | 2026-06-21 | GitCmurf | Documented the reference GitHub Action (`action.yml`): hands-off CI usage, least-privilege permissions, fork-PR model, redacted upload, comment-before-fail exit mapping, and the generic-provider path |
| 1.65 | 2026-06-21 | GitCmurf | Documented headless/CI output hardening: `--no-tty` + auto-trigger on `CI=true`, the recommended CI invocation, and the always-write-before-exit guarantee |
| 1.64 | 2026-06-21 | GitCmurf | Documented the `revrem report` subcommand: static self-contained HTML report + `--format json` machine index (reads summary.json/events.jsonl only; redacted by default) |
| 1.63 | 2026-06-18 | GitCmurf | Added a dedicated Interactive wizard section consolidating wizard run-shape preview, per-phase model/timeout, and routing-preview guidance migrated from the README |
| 1.62 | 2026-06-17 | Codex | Documented stale Codex triage minimal-effort repair when profile/current is selected |
| 1.61 | 2026-06-17 | Codex | Documented all-scope clear review prose classification with appended provider stderr |
| 1.60 | 2026-06-17 | Codex | Documented fail-fast triage/routing CLI overrides when triage is disabled |
| 1.59 | 2026-06-17 | Codex | Documented Codex provider-default model handling in the wizard |
| 1.58 | 2026-06-16 | Codex | Documented non-de-escalatable safety routes and proposal-accepted routing artifacts |
| 1.57 | 2026-06-16 | Codex | Documented transcript-only provider output stopping as unknown before triage |
| 1.56 | 2026-06-16 | Codex | Documented rule-backed frontier routing for routing-policy/model-escalation safety |
| 1.55 | 2026-06-16 | Codex | Documented triage routing escalation boundaries for local timeout/config findings |
| 1.54 | 2026-06-15 | Codex | Documented Codex triage effort guard and unbounded route timeout wording |
| 1.53 | 2026-06-15 | Codex | Documented route-aware triage prompts, non-routed triage handoff guidance, and timeout override semantics |
| 1.52 | 2026-06-11 | Codex | Documented native Codex provider observations and final-review failure diagnostics |
| 1.51 | 2026-06-11 | Codex | Documented native Codex review sandbox enforcement through config |
| 1.50 | 2026-06-10 | Codex | Documented recoverable triage diagnostics, check retry history, and symlink-safe hook handling |
| 1.49 | 2026-06-10 | Codex | Documented saved truncation-policy persistence and routed timeout caps |
| 1.48 | 2026-06-10 | Codex | Documented doctor check suggestions, hook installation, and Kilo run-contract boundaries |
| 1.47 | 2026-06-10 | Codex | Documented PyPI install smoke evidence and read-only check suggestions |
| 1.46 | 2026-06-07 | Codex | Documented block-local stale-validation status parsing and fail-closed ambiguous validation |
| 1.45 | 2026-06-07 | Codex | Documented read-only stale validation preflight and non-retryable provider model availability failures |
| 1.44 | 2026-06-07 | Codex | Documented deterministic stale-validation no-edits guard and configurable provider retries |
| 1.43 | 2026-06-07 | Codex | Documented stale-review marker scoping and check-only untracked cleanliness failure |
| 1.42 | 2026-06-07 | Codex | Documented triage v2 info-request normalization, fallback review-comment fingerprints, and Gemini Pro prompt-cap default |
| 1.41 | 2026-06-07 | Codex | Documented commit-message self-commit adoption, side-effect summary artifacts, and operator warning |
| 1.40 | 2026-06-06 | Codex | Documented clear stale-review validation status, compact validation evidence, and resolved-marker no-edit invariant |
| 1.39 | 2026-06-06 | Codex | Documented prompt, path-boundary, subdirectory HEAD refresh, and commit-message side-effect hardening |
| 1.38 | 2026-06-06 | Codex | Documented stale pending-review validation and resolved no-op handling |
| 1.37 | 2026-06-06 | Codex | Documented in-run auto-commit guard before first remediation |
| 1.36 | 2026-06-06 | Codex | Documented enforced auto-commit clean-start preflight before provider calls |
| 1.35 | 2026-06-06 | Codex | Documented startup pending-review detection and --pending-review modes |
| 1.34 | 2026-06-06 | Codex | Documented retry-attempt exclusion from latest review selection and triage fragment trust policy |
| 1.33 | 2026-06-06 | Codex | Documented worktree cleanliness clean-start and auto-staging policy |
| 1.32 | 2026-06-06 | Codex | Documented worktree cleanliness auto-staging of legitimate new files |
| 1.31 | 2026-06-05 | Codex | Documented timeout-only check retry suppression and latest-review ordering |
| 1.30 | 2026-06-05 | Codex | Documented bounded inner check retries and worktree cleanliness checks |
| 1.29 | 2026-06-05 | Codex | Documented Gemini argv prompt delivery guard and non-retryable provider timeouts |
| 1.28 | 2026-06-05 | Codex | Documented system-suspend wait interpretation and prompted-harness status diagnostics |
| 1.27 | 2026-06-03 | Codex | Documented OpenCode file attachment plus positional message invocation |
| 1.26 | 2026-06-03 | Codex | Documented Gemini review context cap and external review quiet-run diagnostics |
| 1.25 | 2026-06-03 | Codex | Documented provider-failure review retry and commit-message prose rejection |
| 1.24 | 2026-06-02 | Codex | Documented OpenCode prompt-file delivery and waiting progress diagnostics |
| 1.23 | 2026-06-02 | Codex | Documented compact phase-start progress, OpenCode debug logs, and dedicated external review prompt cap |
| 1.22 | 2026-06-02 | Codex | Documented prompt-size bounds, progress prompt summaries, and provider-specific remediation failure wording |
| 1.21 | 2026-06-02 | Codex | Documented external review diff-context artifacts and no-diff clear evidence |
| 1.20 | 2026-06-01 | Codex | Documented external review prompts and Gemini read-only review invocation |
| 1.19 | 2026-06-01 | Codex | Documented per-phase harness CLI parity and forced Gemini dogfood route selection |
| 1.18 | 2026-06-01 | Codex | Documented Gemini workspace trust and live secondary auth prerequisite behavior |
| 1.17 | 2026-05-31 | Codex | Documented credential-gated secondary harness live smoke tests and routed artifact expectations |
| 1.16 | 2026-05-30 | Codex | Documented model-specific commit-effort promotion and the credential-gated live Codex smoke |
| 1.15 | 2026-05-30 | Codex | Documented repository-generic fallback subjects, visible commit-effort promotion, and broader command-line redaction |
| 1.14 | 2026-05-29 | Codex | Documented resume override fidelity, wrapped progress prefix behavior, and temp-root ancestor exclusion |
| 1.13 | 2026-05-29 | Codex | Documented triage/routing CLI overrides, executable-route validation modes, model-escalation controls, and commit-message harness override |
| 1.12 | 2026-05-29 | Codex | Documented the project-local dogfood profile, resolved phase configuration summaries, and commit-message fallback hardening |
| 1.11 | 2026-05-21 | Codex | Documented positive iteration validation and finite TOML numeric output |
| 1.10 | 2026-05-21 | Codex | Documented temp-root `.git` marker handling during project profile discovery |
| 1.9 | 2026-05-13 | Codex | Documented profile-level suppression scope policy |
| 1.8 | 2026-05-13 | Codex | Documented optional redaction extra alongside progress and TUI extras |
| 1.7 | 2026-05-13 | Codex | Documented live CLI preflight diagnostics before first model invocation |
| 1.6 | 2026-05-13 | Codex | Documented release dry runs, Trusted Publishing stages, provenance artifacts, and rollback runbook linkage |
| 1.5 | 2026-05-12 | Codex | Documented suppression CLI, repo/user suppression scope, critical suppression guardrails, and structured-triage suppression behavior |
| 1.4 | 2026-05-12 | Codex | Documented commit hook failure policies, default bounded remediation retry, and explicit `--no-verify` recording |
| 1.3 | 2026-05-06 | Codex | Clarified that the profile wizard prompts separately for review and remediation models |
| 1.2 | 2026-05-06 | Codex | Documented the `config new` interactive wizard, non-interactive automation path, and current stable smoke expectations |
| 1.1 | 2026-05-06 | Codex | Documented CLI-backed TUI profile lifecycle actions, `config clone`, and current TUI controls |
| 1.0 | 2026-05-03 | Codex | Documented negative boolean CLI overrides, `.revrem/runs` artifact namespace, commit-message harness profile setting, Rich live progress, terminal recovery, timeout diagnostics, and import-default preservation semantics |
| 0.9 | 2026-05-03 | Codex | Documented the completed first TUI slice with profile selection, operator sections, and dry-run launch action |
| 0.8 | 2026-05-03 | Codex | Documented adaptive pytest skipping for non-Python repositories and native TypeScript check guidance |
| 0.7 | 2026-05-03 | Codex | Documented TUI launch-plan and run-monitor artifact state |
| 0.6 | 2026-05-03 | Codex | Added release/version promotion guidance and documented sandbox tagging behavior |
| 0.5 | 2026-05-02 | Codex | Documented harness adapter boundary and TUI profile command previews |
| 0.4 | 2026-05-02 | Codex | Documented Rich progress column styling and current dependency-gated TUI shell behavior |
| 0.3 | 2026-05-02 | Codex | Added profile-based usage, config commands, current harness/triage boundary, history/progress hardening, and verified commit-after-remediation guidance |
| 0.2 | 2026-05-01 | Codex | Updated usage guidance for stable `revrem` entry point, dev/stable install boundary, terminal title progress, and current CLI limitations |
| 0.1 | 2026-04-30 | GitCmurf | Initial draft |
