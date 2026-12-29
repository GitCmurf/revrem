# Changelog

All notable changes to this project will be documented in this file.

This project follows Semantic Versioning once public releases begin.

## [Unreleased]

### Added

- Current Codex catalog entries for GPT-6 Astra, GPT-6.1 Sol, GPT-6 Sol and
  GPT-6 Luna, a bounded cross-repository example profile, and opt-in live probes.
- Isolated wheel promotion with dependency checks, source/wheel manifests,
  failure recovery, preserved legacy launchers and offline rollback.
- Installed-package acceptance in CI and promotion: catalog, doctor, deterministic
  clear/findings loops, report generation and bundled expert-profile loading.

### Fixed

- The GitHub Action installs its own source by default so it works before
  publication. Set `revrem-version` to request a published PyPI version.
- Release candidates stay off the GitHub Latest link. Stable releases use
  GitHub's version and release date ordering, including when rerunning an older tag.
- Stable publication now requires a dated changelog entry with release notes.
- The import check covers the terminal adapter through the adapters package
  and no longer looks for the removed top-level terminal module.

- Update the pinned setuptools build backend to 84.0.0, incorporating dependency
  PR #51 alongside the newer dependency versions already included in this branch.

- Saved empty route-effort markers remain valid at launch with routing enabled
  or disabled. Recovery commit subjects skip final-review artifact headings.

- Wizard replay retains restored triage routes and prompts through a private
  profile snapshot under `.revrem/tmp/wizard`, shared by preview and launch commands.

- Forced cancellation retains current output and reports incomplete cleanup if
  the process still cannot exit. Recovery commit messages retain final-review
  findings, and long provider errors retain references from their diagnostic tail.
- Check presets require actual Ruff/mypy configuration, malformed catalog errors
  identify their file, and preset hints explain where cloning is available.
- Invalid effort values are rejected before profile saving, including inactive
  phases and providers without effort support. Boolean token values are ignored.

- Clearing route fields keeps inherited defaults cleared after saving. Effort
  cycling uses each saved model's supported choices, and the Checks timeout
  editor now reads and saves the pipeline timeout.
- The live monitor tracks the running check and resets results between inner
  retries; malformed process-output bytes no longer interrupt draining or
  cancellation.
- Installed acceptance isolates operator profiles, catalogs and Git settings.
- CLI help now describes explicit `latest` selection accurately, and providers
  that ignore reasoning effort no longer receive irrelevant catalog warnings.
- Optional model telemetry no longer prevents summary output when its event
  stream is unreadable or has sequence gaps. Summaries discard stale token
  totals and preserve event-level phase and iteration over payload fields.
- Wizard startup skips pending-review discovery for settings rejected by the
  argument parser, allowing the wizard to continue.
- TUI regression fixtures now own their profiles and fake remediation harnesses,
  so tests and profile snapshots work without personal configuration or Codex.
- Updated locked development dependencies to urllib3 2.8.0 and virtualenv
  21.7.13 to address the outstanding HTTP decompression and environment-creation
  dependency alerts.
- Empty-comparison confirmation checks untracked files across the repository
  when invoked from a subdirectory, using root-relative artifact exclusions.
- Installed-package acceptance checks remain active under Python optimization.
- Codex no-changes claims now require Git confirmation of the committed,
  staged and working trees, with no non-artifact untracked files, before clearing
  otherwise unknown reviews. Provider output and confirmation evidence are retained.
- The TUI cancellation test waits for a phase event rather than an events file
  created before the child's cancellation handler is active.

- Legacy triage now gives explicit string IDs to uniquely identifiable review
  comments without stable fingerprints, matching the v2 guidance.
- Local development gates require mypy and import contracts; the editor test
  uses the running Python interpreter instead of assuming a `python` alias.

- Newly emitted event streams use schema version 1.1 for `model_invocation`,
  while readers retain support for immutable v1.0 artifacts.
- Live-run cancellation now gives a child that has emitted its cancellation
  event one additional bounded grace interval to finish `summary.json` before
  escalating to `SIGTERM`.
- The locked development and release toolchain has been refreshed to its latest
  compatible versions, including mypy 2.3, Ruff 0.16, pytest 9.1, and Twine 7.
- Pre-commit now uses `pre-commit-hooks` 6.0.0 and a Ruff hook aligned with the
  locked Ruff 0.16.5 toolchain.
- Active GitHub workflows now use checkout 7.0.1, setup-python 7.0.0, and
  upload-artifact 7.0.1; reusable action steps use immutable commit pins.
- Release and security workflows now use current immutable pins for SBOM,
  provenance, Sigstore, PyPI publishing, GitHub Releases, Scorecard, and CodeQL.
- The development lockfile now uses `cryptography` 50.0.1, closing
  CVE-2026-69247 in the transitive `twine`/`keyring` toolchain.
- Remediation providers are now explicitly forbidden from staging or committing;
  RevRem detects unexpected `HEAD` changes, preserves full-auto mode in resume
  commands, and retains an omission marker when mandatory prompt instructions
  leave only a small review-context budget.
- TUI follow-up profile saves now preserve map-entry deletions from the effective
  live-run settings, including route rows and harness-executable overrides.
- The TUI now restores the newest repository run from structured resume data,
  keeps the active profile and launch command consistent, shows effective
  timeout values, and preselects an actionable Git-compatible final review.
  Startup mounts before discovery, avoids duplicate catalog/profile parsing,
  and retains visible loading feedback until the workbench is ready.
- Clearing an inherited route reasoning effort now preserves the explicit
  empty-string profile marker while still rejecting unknown non-empty efforts.
- Codex and catalog-backed harness flows now preserve actionable provider-failure
  signals for post-assistant JSON error events, resolve relative model telemetry
  summaries against each run record's working directory, and validate catalog
  `[[harness]]` / `[[model]]` records for required identifying fields before
  indexing.
- Model telemetry now resolves remediation and stale-validation phases to the
  configured `remediation`/`review` model and effort fields, and model
  validation now skips disabled triage/remediation-routing/commit post-review
  phases at startup.
- Catalog aliases now resolve to their declared driver for model validation and
  remediation/triage protocol selection, malformed scalar Codex cache reasoning
  metadata is ignored in favor of packaged model metadata, and `revrem models`
  now exits cleanly with an actionable error when catalog files are invalid.

### Added

- Optional bounded final-review recovery can route final-audit findings through
  triage, remediation, verification, and commit before running a fresh final
  review. CLI and TUI settings expose a separate recovery-pass limit; the
  default remains zero, while the project dogfood profile enables one pass.
- The experimental TUI now opens on an editable Loop screen backed by real
  Textual widgets. Operators can adjust phase harness/model/effort/timeout and
  loop metadata in an in-memory working copy, see a dirty `*`, save through the
  shared profile writer, and launch via the same `revrem --profile NAME` path.
  SVG snapshot tests lock representative LoopDiagram states for showcase-facing
  regressions.
- The experimental TUI Run workspace now renders live runs as the same loop
  diagram shape used for editing, with event-derived phase status glyphs,
  iteration and inner-retry counters, event/log toggling, artifact-directory
  feedback, graceful degraded states for missing or unreadable `events.jsonl`,
  and SVG snapshots for representative live-run states.
- The experimental TUI now has a grouped Profiles picker, a Prompts library,
  scalar prompt-field editing/apply flows, and editable triage route rows that
  all route through the Loop working copy and explicit profile Save.
- `revrem ui --skip-splash` starts directly in the Loop workspace; without it,
  the experimental TUI shows a brief terminal-native retro splash while Textual
  mounts. The Loop workspace can seed its unsaved working copy from the last
  replayable profile-based run command, renders numbered segmented phase bands
  with explicit loop return labels, shows long origin details in a labeled
  commands panel instead of the top bar, and keeps current-phase actions
  visible below the diagram.
- `revrem config set <profile> <key> <value>` — non-interactive single-field profile edits (foundation for the loop-first TUI, REVREM-DESIGN-001 / PLAN-009).
- Manual no-provider GitHub Action smoke workflow
  (`.github/workflows/revrem-action-smoke.yml`) that exercises the local
  composite action with the gated fake harness and asserts generated
  summary/report artifacts before any paid dogfood run is attempted.
- The credentialed dogfood PR workflow now requires an explicit `run-dogfood`
  PR label before starting Codex/provider-backed review, preventing ordinary PR
  pushes from spending API budget.
- `revrem report` now loads absolute triage artifact paths when they resolve
  inside the run directory, matching production summaries while still rejecting
  out-of-scope paths. Empty diagnostic artifact values now render as blank
  cells instead of `.` in phase-failure tables.
- Experimental `revrem ui` live runs: the Textual TUI can now confirm-start a
  real run, read the same `events.jsonl` rows used by replay into the Run
  Monitor, and cancel the child process without blocking the UI. The controller
  runs the normal `revrem` entry point as a managed subprocess with `--no-tty`,
  `--pending-review ignore`, and JSON summaries; reused explicit artifact
  directories ignore stale `events.jsonl` and `summary.json` files until the
  child replaces them. Tests prove CLI/TUI artifact equivalence across clear,
  findings, unknown, review-failure, setup-failure, check-failure, and
  budget-ceiling fake-harness scenarios; Pilot tests now drive confirmed
  launch, visible monitor updates, and cancellation through the real Textual
  widget tree.
- The experimental TUI now uses a denser operator-console layout instead of
  plain tabbed text snapshots: a persistent status bar, profile/pipeline and
  run-monitor columns, contextual live-run controls, and an on-demand help panel
  make run state and keybindings visible without changing the execution path.
  Quitting during a live run now requires confirmation and cancels the managed
  child before the app exits. `Esc` clears input focus so single-key operator
  actions are available again after editing profile/path fields.
- The experimental TUI now presents a command-bar/workbench/footer layout with
  four explicit workspaces: profiles, loop, prompts, and run. The middle of the
  screen is always a focused navigation pane plus detail pane, `Tab` switches
  pane focus, `j`/Down and Up move selections, and the footer shows only the
  keys that apply to the current workspace.

### Fixed

- Explicit `--initial-review-file latest` now uses the newest usable unresolved
  review artifact without treating a post-run cleanup commit as stale pending
  review discovery. Compatibility filtering remains available with
  `--initial-review-mode compatible`, and explicit `latest` fails clearly when
  no usable review artifact exists.

- The CLI wizard now performs pending-review discovery before its run-shape
  editing menus. Accepted compatible/stale feedback is serialized as
  `--initial-review-file` plus `--initial-review-mode`, and fresh starts add
  `--pending-review ignore` to avoid a second prompt after the wizard exits.
- Auto-commit message drafting now includes context from earlier uncommitted
  iterations when checks previously failed and skipped commits, so the drafted
  subject can describe the whole staged change.
- The experimental TUI Loop workspace now keeps expansion attached to the
  selected phase, hides triage route details until triage is explicitly
  expanded, and gives `Tab` contextual behavior instead of toggling hidden
  left/right pane state.
- Live-run `events.jsonl` now flushes every progress event, so cancellation
  cannot leave a replay-breaking sequence gap by flushing the terminal
  cancellation event while an earlier phase-start row is still buffered.
- The route-edit modal SVG snapshot now ignores nondeterministic Textual theme
  color drift while still comparing layout and text, avoiding stale-validation
  dogfood failures caused by focused vs. unfocused widget palette races.
- Direct remediation retries now keep review findings before failed-check
  context and cap oversized check logs before inserting them into prompts, so
  snapshot/SVG diffs cannot bury the actionable task. Dry-run v2 triage no
  longer fails under `triage.on_invalid = "stop"`, staged TUI routing header
  edits render before Save, and provider timeouts with no assistant output now
  say so explicitly.
- The experimental TUI now keeps prompt inventory view-models free of prompt
  resolution I/O, rejects applying triage contract prompt assets to commit
  message prompts, and validates route row edits before mutating the Loop
  working copy.
- The experimental TUI route editor now offers a reliable `Ctrl+S` keyboard
  save path from Select-backed fields, and the live-run nested-child
  cancellation regression test tolerates slow CI scheduling while still
  cleaning up launched children on failure.
- The experimental TUI now warns when a bundled preset is loaded into the Loop
  editor as read-only, renders newly added triage routes immediately before
  Save, edits route rows through constrained Select controls for enumerated
  fields, and keeps Run footer/help dry-run hints consistent.
- Live TUI status now requires a fresh summary with `final_status = "clear"` before
  reporting exit code `0` as `completed-clear`, and malformed reasoning-effort
  values in profiles/CLI args are rejected against the global effort vocabulary
  before model-specific validation.
- Provider subprocess failures now classify local network/DNS outages as
  `provider_network_unavailable` instead of the less actionable generic
  `provider_transient_error`, and suggested continuation commands now start
  with `revrem` instead of a source-checkout-specific `./.venv/bin/revrem`
  path.
- TUI working-copy route saves now materialize inherited routing/default-route
  and fallback context before writing, so route-cell edits remain loadable and
  match the `revrem config set` route materialization path.
- Route clear actions in the Loop route editor now persist as field removals
  (instead of empty strings), and loop refresh/reload paths now keep the
  in-session profile model when on-disk profile config is invalid.
- The experimental TUI Run workspace now keeps rendering the profile that
  launched the live run even if the operator browses or selects a different
  profile while the run is still visible.
- The experimental Loop TUI now keeps the advertised `i` key workspace-dispatched
  instead of shadowing max-iteration editing with profile import, reports
  built-in profiles as clone-to-edit on Save/save-and-run, reloads the loop
  diagram when another profile is selected without discarding dirty edits, and
  renders the loop through real row/gutter/card widgets with `●`/`○` state
  glyphs and box-drawing return rails.
- Codex review status detection now treats the clear-prose form "No actionable
  correctness, safety, or maintainability defects were found" as clear while
  still refusing contrastive prose that reports a later defect.
- Codex review status detection now also accepts the narrower clear-prose form
  "No actionable correctness issues were found", including when a read-only
  sandbox prevented an otherwise optional build, while still rejecting later
  contrastive security or maintainability findings.
- Codex review status detection now recognizes "I did not identify any
  discrete, actionable correctness issues" plus negated "did not reveal
  blocking defects" caveats as clear, while preserving fail-closed behavior for
  contrastive bug prose.
- v2 triage runs now record `revrem.triage.unstructured_output` when a triage
  model returns prose instead of the required JSON payload. With
  `triage.on_invalid = "continue"` RevRem still falls back to direct
  remediation, but routing is explicitly reported as skipped; with
  `triage.on_invalid = "stop"` the run fails before remediation.
- Profile `triage.prompt` text is now appended to the selected structured
  triage contract instead of replacing it, so bundled expert profiles keep the
  v2 JSON schema instructions required for routing.
- Routed remediation now inherits the remediation phase timeout when a route
  omits `timeout_seconds`, so `--remediation-timeout-seconds` applies to routed
  runs instead of falling back to the shared default timeout.
- Stale initial-review validation now runs before triage, routing, or
  remediation. If the old finding is already resolved, RevRem records only the
  validation/check artifacts and exits `stale_review_already_resolved` without
  misleading routing or remediation artifacts.
- Saved summaries now include a compact `command` string when a sanitized
  command line is available, matching the existing `command_line` and
  `invocation.json` metadata.

## [0.5.0] - 2026-06-21

The "showcase & hands-off adoption" release: a static HTML report for finished
runs, headless/CI output hardening, a reference GitHub Action that posts a
single updatable PR comment, bundled expert profiles, and public DevEx polish.
Full Tier 2 of `REVREM-PLAN-005`; TUI live-run launch remains deferred to
v0.6.0.

### Added

- `revrem report <run-dir>`: renders a finished run's `summary.json` +
  `events.jsonl` into a single self-contained HTML file (plain HTML5 + inline
  CSS, no JavaScript or external assets, safe to upload as a CI artifact and
  open offline). Never invokes a model or touches the network. Redacted by
  default; `--no-redact` requires `--i-understand-the-risks`. `--format json`
  prints a machine-readable index to stdout (the `--output` flag is ignored in
  that mode). Truncated or malformed events render what is available and warn
  rather than failing — the report is diagnostic.
- `report-index-v1` JSON schema: the frozen cross-boundary contract describing
  the machine index's fields and nullability (`cost_usd` null for dry-runs /
  fake harnesses; `top_findings` empty when none; `artifact_paths` empty when
  unavailable). `finding_counts` now machine-enforces the baseline severity keys
  (`critical`, `high`, `medium`, `low`) that the prose contract already
  promised. Added with a `_history/` baseline.
- Reference GitHub Action (`action.yml`): runs a revrem profile on a pull
  request, uploads the redacted HTML report, and posts a single updatable PR
  comment. Composite action with inputs for base, profile, budgets, checks,
  comment/upload/fail-on-findings toggles, and install-mode (`pypi` |
  `local`). Runs revrem headless, discovers the run directory from the JSON
  `artifact_dir` on stdout, and maps the exit code last (after artifacts and
  comment land). Its setup-crash diagnostic fallback uses Python/pathlib rather
  than GNU-only `find -printf`, so macOS runners can still print the latest
  `diagnostics.json`. Fork-PR safe and least-privilege.
- `revrem report` loads referenced triage artifacts only when the resolved path
  remains inside the run directory; absolute paths and `..` traversal are
  ignored so a crafted run summary cannot make the renderer read arbitrary
  files. Report path normalization also converts Windows-style `\` separators
  to `/` before rendering HTML or JSON, preserving the POSIX-normalized report
  contract across platforms.
- `--no-tty` flag: forces non-interactive (headless) output — suppresses ANSI
  escape sequences, progress spinners, and terminal-title writes on stderr.
  Auto-triggered when the `CI` environment variable is set (GitHub Actions,
  CircleCI, Travis, Jenkins), so a standard CI run needs no RevRem-specific
  flag. Also exposed as an additive profile key `[output] no_tty`.
- Finished-run fixture catalogue under `tests/fixtures/runs/<scenario>/` (8
  terminal-state scenarios: clear, findings_remediated, findings_remaining,
  timeout, check_failure, cost_ceiling, cancelled, all_suppressed), co-locating
  `summary.json` + `events.jsonl` for read-only consumers.
- Bundled expert profiles: `security`, `performance`, `refactor`, `test-gap`,
  and `docs`, resolved as read-only built-ins that user and project profiles can
  shadow. Built-ins enable no ecosystem checks by default; use
  `revrem checks suggest` and examples for stack-specific verification.
- `revrem completions bash|zsh|fish` for dependency-free shell completion
  scripts.
- Copyable profiles under `examples/` for Python, TypeScript, Go, triage
  routing, commit-after-remediation, and CI hands-off usage.
- Maintained demo regeneration via `scripts/record-demo` and
  `docs/assets/revrem-demo.cast`.
- `REVREM-GUIDE-001`, the failure diagnostics guide, covering exit codes,
  diagnostic families, CI triage, and artifact-first debugging.
- Three governed good-first-issue TASK stubs for GitLab CI, fish completions,
  and a migration expert profile.

### Changed

- The recommended CI invocation is
  `revrem --no-tty --progress-style compact --summary-format json` — compact
  progress is line-oriented and greppable, and `--summary-format json` prints
  canonical `summary.json` to stdout for downstream tooling.

### Fixed (corrective, post-peer-review)

- Findings now render from their authoritative source
  (`triage-N.json::confirmed_findings`, keyed by `summary.artifact_paths.triage`)
  instead of an invented `status_classification` severity payload that does not
  exist in the engine. Before this, the findings section, `finding_counts`, and
  `top_findings` were empty on every real run and the PR comment reported zero
  findings. (P0-1)
- The GitHub Action now wires `GITHUB_TOKEN` via a `github-token` input
  instead of an unset `env.GITHUB_TOKEN`, so the PR comment step actually
  authenticates and posts. (P0-3; default-token handling refined below.)
- Checks now render from `summary.iterations[].checks[]` (the engine's record),
  with `check_result` events as a fallback.
- The PR comment deep-links the uploaded report artifact
  (`REVREM_ARTIFACT_URL`) rather than always linking the workflow run.
- Added `tests/test_report_real_findings.py` — a standing gate that renders a
  real-engine-shaped fixture (a `status_classification` payload of
  `{message, summary}` plus a `triage-N.json` with a confirmed finding) and
  asserts the finding surfaces. This gate exists because the initial T0 fixtures
  were hand-authored against the renderer's assumptions rather than the engine's
  contract, producing self-confirming green tests. Registered in REVREM-TEST-001.

### Fixed (corrective, second peer-review iteration)

- **Reverted the P0-2 removal of the "Phase configuration" section** — the
  premise was wrong. `summary.phase_config` *is* written on every run by
  `reporting.add_summary_contract_fields` (present on 106/156 local runs, all
  recent ones), carrying per-phase `harness`/`model`/`reasoning_effort` for
  `review`/`triage`/`remediation`/`commit_message`. Deleting the section dropped
  a section that renders real data on every run. The section is restored,
  filtered to the model-bearing phases (`checks`/`runtime` carry no
  harness/model and are skipped, not rendered as blank rows), and now also
  surfaces reasoning-effort, timeout, and sandbox.
- **Documented `phase_config` in `summary-v1.schema.json`** (additive,
  non-breaking; `additionalProperties` was already `true`). The undocumented
  schema/engine drift is what led P0-2 to wrongly conclude the key did not
  exist. History baseline updated.
- **Fixed the inert fork-PR guard** in `action.yml`: `head.repo.fork != 'true'`
  always evaluated true under GitHub Actions' type coercion (boolean→1,
  `'true'`→NaN), so the comment step never actually skipped on fork PRs. Now
  `== false`. (Pending live verification on a real fork PR.)
- Findings rendering now also surfaces triage `rejected_findings` and
  `needs_more_info`, which were silently dropped; the outcome section surfaces
  per-iteration `iterations[].review_status`.
- The PR comment now labels the artifact deep-link `[Report]` (it was
  mislabelled `[Run]` while pointing at the artifact); the workflow-run link is
  used and labelled `[Run]` only as a fallback.
- `findings_with_triage` fixture is now representative of a real run (carries
  `phase_config` + `external_review_coverage`/`invocation`/`phase_failures`/
  `phase_observations`/`triage_diagnostics` in their real shapes), closing the
  self-confirming-fixture gap for the renderer paths under gate.

### Security & robustness (corrective, external review)

- **Script-injection hardening** in the reference Action: every workflow input
  is passed through `env:` and read as a shell variable, never interpolated as
  `${{ inputs.x }}` into a `run:` script (the latter is expanded into the script
  text before bash parses it). Budget inputs are validated as numeric; a test
  asserts no input is interpolated into any run script.
- **Token resolution** no longer depends on expression evaluation inside an
  input default: the `github-token` default is empty (not `${{ github.token }}`)
  and the comment step uses `${{ inputs.github-token || github.token }}`, so the
  fallback resolves the automatic token in the step context. A non-empty literal
  default would be truthy and silently defeat the fallback.
- **`raw-artifacts` honesty**: documented as uploading the run directory
  verbatim and **unredacted** (the prior "still-redacted" wording was false).
- **Report index** preserves array-valued `artifact_paths` (was flattening lists
  to repr strings) and redacts path values when `redact=True`.
- **PR comment** escapes Markdown table cells so a model-derived finding title
  containing `|`, a newline, or a backtick cannot break or inject formatting.
- Dogfood-found report/comment correctness fixes: error reports now display the
  documented exit code for budget/setup/cancelled stops, outcome check counters
  count summary-sourced checks instead of only event-sourced checks, and the PR
  comment's severity-count summary row escapes its internal `|` separators.
- Dogfood-found stale-triage fix: `revrem report` now uses only the latest
  `triage-N.json` artifact, so reports and PR comments do not resurrect stale
  findings from earlier triage passes.
- CLI JSON summaries are now emitted for typed failure outcomes such as
  `review_failed` instead of returning after stderr only. The composite Action
  can therefore parse `artifact_dir`, render the failed report, and upload the
  phase diagnostics for ordinary provider subprocess failures that still map to
  process exit code `1`.
- Failed-run HTML reports now render a bounded `Phase failures` section from
  `summary.phase_failures`, including the diagnostic artifact and retry command
  metadata that was previously present in `summary.json` but invisible in the
  uploaded report. Review failure diagnostics now also carry bounded, redacted
  stdout/stderr excerpts so provider CLI errors can be diagnosed without
  uploading raw run artifacts, and the Codex Action proxy's quota-exceeded
  wording is classified as non-retryable `provider_quota_exhausted`. The report
  index now carries a bounded redacted `failure_summary`, and the PR comment /
  GitHub Actions error annotation surface quota or billing exhaustion explicitly
  instead of requiring operators to open the full report. The Action now maps
  exit code `1` explicitly as a documented RevRem error instead of labelling it
  an unexpected code.
- **Dogfood Action workflow** now bootstraps Codex through
  `openai/codex-action@v1` before invoking RevRem, so GitHub-hosted runners
  have the `codex` executable/proxy that preflight requires. It also creates
  the repo-local `.venv` and passes explicit check commands for the dogfood
  gate, so preflight does not depend on tools that only exist on a developer
  workstation. The Action now has a constrained `routing` input for CI jobs
  that need to force routing on/off, and setup failures print the latest
  preflight `diagnostics.json` when RevRem writes one. The dogfood workflow
  configures a Git author before running RevRem so commit-mode remediation can
  create verified commits on GitHub-hosted runners, and now has both a RevRem
  wall-clock budget and GitHub job timeout so nested Codex execution is bounded
  in CI. It also carries a `max-usd` ceiling because provider-backed GitHub CI
  makes paid model API calls and can become too expensive for non-commercial
  hobby use. The credentialed dogfood job skips fork PRs where provider secrets
  are intentionally unavailable.
- The Action exit-code mapper now tolerates a missing `REVREM_STDERR` export
  under `set -u`, so setup failures before scratch-file creation report the
  action error instead of being masked by an unbound-variable shell failure.

### Stability

- **Frozen** (additive-only within v1): the artifact JSON schemas (`summary-v1`,
  `events-v1`, `report-index-v1`, and the others under `docs/52-api/schemas/`),
  the suppression-file surface, and the `summary.json` / `events.jsonl`
  artifacts.
- **Preview** (may change before the 0.9.0 freeze): the `revrem report` HTML
  layout and CSS are explicitly *not* a stable contract yet; only the
  `report-index-v1` fields are versioned. The expert-profile surface is
  deferred to v0.5.x and is also Preview.

### Deferred

- T12 (TUI launches real runs) is deferred to v0.6.0 per the plan's decision
  gate; the TUI keeps its current replay-from-events default.

## [0.4.0] - 2026-06-18

### Added

- Interactive CLI wizard: run `revrem` (or `revrem --wizard`) in a terminal to
  build a run command without memorising flags. It previews the exact provider
  CLI commands for each phase before any model call, with per-phase model,
  reasoning effort, and timeout selection. A stepping stone toward the planned
  TUI/GUI.
- Triage Stage upgrade to v2: enables deterministic routing, dynamic model
  selection, and structured handoffs between review and remediation phases.
- Routing Policy Engine: supports first-match rule sets based on domain tags,
  risk level, refactor depth, and module count.
- Deterministic safety signal detection: automatically detects sensitive
  keywords (auth, secrets, pii) in affected files to prevent de-escalation
  to cheaper models for high-risk changes.
- Multi-harness support: added thin CLI adapters for Claude, Gemini, OpenCode,
  and KiloCode to enable heterogeneous model routing.
- Remediation Prompt Composer: assembles prompts from deterministic fragments
  (e.g., engineering principles) and quoted triage drafts.
- `revrem policy lint --profile NAME`: validates routing configuration and
  rule logic without executing models.
- `revrem triage explain <run-dir>`: provides a human-readable explanation of
  how the policy engine resolved a specific routing decision.
- Triage v2 schema, routing-v1 schema, and routing-outcome-v1 schema added
  to the public API definition.
- OpenCode prompt-bearing phases now attach the saved prompt artifact with
  `opencode run --file` and emit a short positional instruction
  (`"Follow the attached RevRem prompt exactly."`) immediately before
  `--file`, since live `opencode run` rejects an attached prompt artifact
  without an accompanying positional message or `--command`. The behavior
  described in the `Changed` entry below is the canonical contract; the
  earlier "instead of using stdin" wording was superseded once the
  positional message was added. Model subprocesses also emit five-minute
  `waiting` progress diagnostics while they remain active.
- Kilo prompt-bearing phases now deliver the prompt via stdin instead of as a
  positional argv token, aligning Kilo with the Claude contract and matching
  the hermetic harness-adapter test that covers the stdin path. Gemini
  prompt-bearing phases use Gemini CLI's `--prompt` option for bounded
  prompts because live dogfood showed long-running stdin review invocations
  could hang until RevRem's subprocess timeout, while direct `gemini --prompt`
  probes completed successfully.
- External review harness subprocesses now classify common provider failures
  in operator errors and retry one transient provider-side review failure
  before failing the phase. Commit-message drafting now rejects explanatory
  model prose as an invalid subject, prefers a saved `commit-N-message-subject`
  sidecar when available, and falls back to the deterministic subject builder
  when the model output is not a usable subject. RevRem-enforced subprocess
  timeouts are classified as non-transient provider timeouts and are not
  retried.
- Prompted external review coverage is now recorded in `summary.json` as
  `external_review_coverage`, including generated context size, sent prompt
  size, delivery mode, truncation state, and truncation policy. Operators can
  set `--external-review-truncation-policy fail` or
  `runtime.external_review_truncation_policy = "fail"` to stop before a
  non-Codex review provider receives a truncated review prompt, and
  `--save-profile` preserves that fail-closed setting.
- `revrem checks suggest` now inspects repository markers without executing
  commands and returns structured check suggestions for profile authoring,
  including source, phase, confidence, estimated cost class, and network/setup
  notes. The same advisory output is available through `revrem doctor checks`,
  and Git hook suggestions now resolve hooks in linked worktrees and `.git`
  file layouts.
- `revrem install-hooks` installs and removes bounded RevRem-managed
  pre-commit/pre-push hook examples, refusing to overwrite unmanaged hooks
  unless `--force` preserves a backup. Hook installation now resolves Git's
  hook path so linked worktrees and `.git` file layouts are supported, and
  never treats symlink targets as RevRem-managed hooks to overwrite.
- Run artifacts now include `invocation.json`, mirrored under
  `summary.invocation`, so operators can inspect the redacted argv, cwd, and
  RevRem environment overrides that launched a saved run.
- Native Codex review now enforces RevRem's read-only review contract by
  passing `sandbox_mode="read-only"` through `codex review` config, keeping the
  saved argv aligned with progress and summary sandbox metadata.
- Triage v2 now recovers misplaced per-finding `definition_of_done` string
  lists by moving them into `prompt_requirements.definition_of_done`, recording
  the repair in parsing warnings and `summary.triage_diagnostics` so routing
  artifacts are preserved for recoverable model drift.
- Triage v2 now recovers route proposals that encode an unbounded route timeout
  as JSON `null` or text `none`, normalizing the value to `timeout_seconds = 0`
  before schema validation and reporting the repair as an info-level triage
  note.
- The project-local default and dogfood routing profiles now escalate
  review-classification/security findings and explicit routing-policy or
  model-escalation safety signals to non-de-escalatable `codex-frontier` rules
  while keeping localised medium-risk operator workflow fixes on `codex-midi`.
- Routing artifacts now reserve `policy_override` for real disagreements
  between the model proposal and the effective route; matching proposals backed
  by a rule are recorded as `proposal_accepted` with the matched rule IDs.
- The wizard now treats an omitted Codex model as a valid provider-default
  configuration instead of blocking dry-run/run/save-profile actions as
  unresolved.
- The wizard now keeps the repaired `low` Codex triage effort when stale
  profiles contain `triage.reasoning_effort = "minimal"` and the operator
  chooses the profile/current effort option.
- CLI config building now fails before provider execution when triage or
  routing-specific flags are supplied while triage is disabled; operators must
  add `--triage` or remove those flags instead of silently running without
  triage.
- Codex review-status classification now recognizes all-scope clear prose such
  as "No actionable correctness, security, or maintainability issues were
  identified" even when provider stderr/control transcript text is appended.
- Terminal summaries now hide info-only fallback-fingerprint bookkeeping;
  `triage-*.json` and `summary.json` still retain those notes for auditability.
- Triage v2 routing guidance now keeps ordinary local timeout/config precedence
  fixes on the default route unless the review describes active cancellation
  failure, runaway execution, finding-hiding, security, or multi-phase safety
  impact.
- Review status diagnostics now distinguish `clear_phrase=used` from
  `clear_phrase=seen_not_used:<reason>` so findings that mention clear-sounding
  prose no longer produce misleading status-debug lines.
- Review artifacts that contain only provider stderr/control transcripts are
  now treated as `unknown` review output instead of findings, preventing
  transcript text from being passed into structured triage as a giant prompt.
- Routed remediation now treats an explicit CLI `--timeout-seconds` value as
  an upper bound for route timeouts, including routes saved with
  `timeout_seconds = 0`, and `revrem doctor` warns on disabled route timeouts.
- Remediation/check hardening now supports bounded inner remediation-check
  retries via `runtime.inner_check_retries` / `--inner-check-retries`. The
  dogfood profile enables one retry so post-remediation check failures can be
  fed directly back to remediation before spending another full review pass.
  The checks phase also starts with a worktree cleanliness check that fails on
  untracked non-artifact files left by remediation, and check timeout progress
  now reports timeout evidence instead of misleading signal names when the
  captured artifact contains RevRem's timeout marker. Summaries retain
  per-attempt check history under `iterations[].check_attempts` while keeping
  `iterations[].checks` as the latest attempt. Timeout-only check
  failures do not trigger the inner remediation retry, preventing provider
  quota spend on test-runtime budget issues that need an operator rerun or a
  larger check timeout instead of another model edit.
- `--initial-review-file latest` now orders compatible runs by run/review
  modification time, not only artifact directory name, and keeps the "newest
  clear run means start fresh" contract so older unresolved reviews are not
  revived after a later successful run. When current git state is available,
  runs without recorded git state are no longer considered compatible `latest`
  candidates. Retry-attempt transcripts such as `review-1-attempt-1.txt` are
  excluded from latest-review discovery, including when a summary lists them as
  review artifacts, so provider diagnostics cannot seed a restart remediation.
- Remediation prompt composition now treats route/profile prompt fragments as
  trusted configuration that still fails hard when missing, while
  triage-generated `required_fragments` are advisory: unresolved names are
  ignored with a visible prompt warning instead of aborting remediation. The
  triage v2 prompt now lists the built-in fragment allowlist and tells models
  not to invent names such as `bounded-execution`.
- Startup pending-review detection now looks for non-clear review feedback when
  `--initial-review-file` was not supplied. Interactive TTY runs prompt the
  operator to reuse the review, inspect more detail, start fresh, or cancel
  before any provider call; reviews from a different `HEAD`/base are offered
  with an explicit warning. Non-interactive runs ignore the candidate unless
  `--pending-review auto` is supplied, and `auto` only uses compatible
  candidates. `--pending-review ignore` always starts fresh, and explicit
  `--initial-review-file` remains authoritative.
- When an operator chooses pending review feedback from a different `HEAD`/base,
  RevRem now treats the run as stale-review validation. A read-only validation
  pass using the configured review harness/model runs before write-capable
  remediation; if it emits `REVREM_STALE_REVIEW_STATUS: resolved`, remediation
  is skipped and the loop reports `clear (stale_review_already_resolved)` after
  checks pass and the non-artifact Git status snapshot remains unchanged. If the
  validator emits `still_applies`, RevRem proceeds to normal remediation; if it
  emits `unknown` or fails, RevRem stops before remediation. Normal remediation
  runs still ignore the marker text unless the run is actually validating stale
  review feedback. Stale-validation status is now parsed only from the first
  `STALE_REVIEW_VALIDATION:` block in provider stdout before any `[stderr]`
  transcript; echoed prompt templates or review context cannot override the
  validator's answer, and conflicting `status:`/marker values fail closed as
  `unknown`.
- Transient provider retry attempts and backoff are now runtime settings
  preserved in summaries and continuation commands. Defaults remain two
  attempts with one second of backoff, while the project-local dogfood profile
  uses three attempts with five seconds of backoff for watched expensive runs.
  Provider model availability errors such as OpenCode `Model not found` are now
  classified before generic server-error wrappers and are not retried.
- Commit-message drafting now detects repository mutations by read-only
  commit-message harnesses. If the harness already committed the staged patch
  and left the repository clean, RevRem adopts that commit, records
  `commit-N-message-side-effects.json`, and prints a warning that the model or
  harness is unsuitable for commit-message drafting; unsafe HEAD/index
  mutations still fail.
- Gemini Pro review runs now get a larger model-aware external review input
  cap when no CLI/profile cap is set, and prompted review progress now reports
  whether the supplied context is full or truncated. The Gemini Pro default
  stays below the current Gemini `--prompt` delivery guard so model-aware
  defaults do not create local argv-delivery failures. Long-running external
  review subprocesses add a stronger non-terminating waiting diagnostic after
  the configured quiet threshold.
- Public GitHub launch materials: README, contribution guidance, security
  policy, support policy, issue templates, pull request template, CODEOWNERS,
  NOTICE, CI hardening, Scorecard workflow, and release provenance/SBOM
  workflow.
- Release workflow dry-run controls, TestPyPI/PyPI Trusted Publishing routing,
  tag/version validation, SHA-256 checksum generation, Sigstore signing, and
  `REVREM-RUNBOOK-001` rollback guidance.
- Reference fixture repository for the post-launch foundation phase, with
  expected seeded findings and regression coverage to keep future profile,
  diagnostics, triage, and event work aligned.
- `revrem doctor` setup diagnostics for validating Git base refs, artifact
  writability, Codex availability, and check executables before the first model
  call.
- Shared finding fingerprint module and ADR-backed v1 algorithm for future
  diagnostics, triage, suppressions, bug bundles, and event schemas.
- Artifact helper for canonical JSON serialization, atomic writes, and
  run-directory path-safety checks.
- Initial `docs/52-api/schemas/` JSON Schema namespace with concrete
  diagnostics validation and reserved v1 skeletons for summary, triage, events,
  and bug bundles.
- `summary.json` now carries the v1 artifact envelope fields and is validated
  against `summary-v1.schema.json`.
- Added golden artifact scenario fixtures for clear, findings, setup-failure,
  timeout, check-failure, and unknown-review runs.
- Added `REVREM-ADR-004` for artifact schema v1, canonical JSON, atomic writes,
  and schema compatibility policy.
- Built-in redaction helpers for bug-report bundles, covering common API keys,
  authorization headers, private keys, sensitive environment assignments, home
  paths, and usernames.
- `revrem bundle-bug-report` creates deterministic redacted support bundles
  with manifest schema validation and raw-transcript opt-in.
- Added `REVREM-ADR-005` for redaction defaults and bug-report bundle privacy
  policy.
- Structured triage v1 support: JSON triage output is schema-validated, written
  to `triage-N.json`, and forwarded to remediation with original review context;
  invalid structured triage writes diagnostics and fails safe.
- Added `REVREM-ADR-006` for structured triage artifacts and invalid-output
  remediation policy.
- Commit hook failures in `--commit-after-remediation` mode now default to a
  bounded remediation retry, with configurable `stop` and explicit `no-verify`
  policies.
- `revrem suppress add|list|remove|expire|check` manages explicit finding
  suppressions, with audit logs, critical-finding guardrails, and
  structured-triage integration.
- Added `REVREM-ADR-007` for the suppression file and CLI contract.
- Suppression files are schema-tested, `revrem doctor` now warns about stale
  suppression entries, and bug-report bundles include redacted suppression
  audit summaries by default.
- Added the event envelope model, JSONL event sink/reader, compact offline
  `revrem replay`, and `REVREM-ADR-008` for the event/replay contract.
- Loop verification checks now emit explicit `check_result` events with
  command, status, return code, and artifact metadata.
- Phase-start events now include exact argv and prompt delivery/size metadata
  for provider debugging, with compact terminal summaries for external harness
  calls. They also carry a self-describing `payload_schema_version: "1.1"`
  field so external replay/diff tools can detect the richer payload shape
  without relying on event-envelope `schema_version` bumps.
- Replay fixtures now cover clear and fully suppressed runs, and warning
  progress statuses map to first-class `warning` events.
- Loop failure paths now emit structured `failure` events with stable reason
  payloads before writing the final summary.
- Added an asynchronous `RendererSink` event adapter so live renderers can
  consume sequenced events without blocking model/check execution.
- Run-monitor TUI state now derives event summaries from `events.jsonl`,
  including truncated and invalid stream diagnostics.
- Run summaries now emit `artifact_write` events for public artifact paths so
  replay/report consumers can discover artifacts from the event stream.
- Added initial budget ceilings: `--max-wall-seconds`, `--max-tokens`,
  `--max-usd`, `--soft-warn-fraction`, profile `[budgets]` defaults,
  wall-clock soft warnings, and exit code `3` for pre-model-call ceiling hits.
- Ctrl-C/SIGTERM cancellation now emits `cancellation`, writes run artifacts,
  restores terminal display state, and exits with stable code `5`.
- Added the v1 harness capability contract, JSON Schema, Codex capability
  metadata, and an explicit `REVREM_ALLOW_FAKE_HARNESS=1` gate for the future
  deterministic fake harness.
- Added the gated fake harness runner and fixtures for clear review,
  findings/remediation, and structured triage contract tests without Codex.
- Added a fake-vs-Codex summary structural-equivalence regression for the
  clear-review fixture path.
- Fake harness fixtures now cover timeout, cancellation, and unsupported
  negative paths.
- Summaries now record resume-safety Git state: `HEAD`, base ref, base commit,
  merge base, and availability.
- Added `revrem resume <run-dir>` precondition validation with stable exit code
  `4` for unsafe resumes.
- `revrem resume` now continues from the latest review artifact after passing
  safety checks, rebuilding the loop from recorded `resume_config`.
- Harness-reported token and USD charges now emit `cost_charge`, accumulate in
  summary budgets, and enforce `--max-tokens` / `--max-usd` ceilings before the
  next model call.
- Replay fixture coverage now spans clear, remediated, rejected-finding,
  timeout, check-failure, cancellation, cost-ceiling, and suppressed scenarios.
- The fake harness now exposes deterministic token-charge fixtures so budget
  ceilings can be tested through the same `CommandResult` accounting path used
  by model harnesses.
- Doctor diagnostics now include stable `f1:` fingerprints derived from the
  shared fingerprint algorithm without embedding absolute worktree paths.
- Live CLI runs now execute the doctor diagnostics path before the first model
  call and fail with setup exit code `4` plus `diagnostics.json` when blocking
  preflight issues are found.
- Doctor diagnostics now warn on explicitly disabled profile timeouts and
  non-UTF-8 locales, and `scripts/dev-render-diagnostics` renders the
  source-derived diagnostic code table for docs updates.
- The release build backend is pinned to `setuptools==80.9.0` for reproducible
  package builds.
- Fake harness fixtures now cover partial remediation output that fails while
  preserving the remediation artifact.
- Package smoke CI now covers Linux and macOS on Python 3.11 and 3.12, and the
  packaging metadata exposes the optional `redaction` extra.
- Package smoke CI now selects a single built wheel and uses the workspace path
  for installed CLI checks instead of relying on directory depth.
- Schema v1 reference files now have `_history` baselines guarded by artifact
  schema tests.
- V1 artifact schemas now validate timestamp formats, summary collection item
  shapes, suppression timestamps, and suppressed-finding payload structure more
  tightly.
- Bug-report bundles now include sanitized profile/preflight snapshot artifacts
  when a run records them.
- Failed or timed-out structured triage commands now write
  `diagnostics-N.json` before the loop exits, keeping triage failures
  inspectable from machine-readable artifacts.
- Operator cancellation now writes `diagnostics.json` alongside `summary.json`
  and `events.jsonl`.
- Profiles now support `[suppressions] scope = "repo" | "user"` so teams can
  declare their expected suppression write policy alongside review settings.

### Fixed

- Codex review-status interpretation now preserves same-sentence contrastive
  security and maintainability findings after negated clear correctness prose,
  so wording like "no correctness issues, but there is a security risk" no
  longer lets the remediation loop stop as clear.
- Auto-commit runs now enforce the documented clean-start invariant before any
  provider call. If `--commit-after-remediation` is enabled and `git status
  -z --untracked-files=all` reports non-artifact changes at startup,
  RevRem exits with the dirty paths instead of later allowing `git add -A` to
  sweep pre-existing local edits into a remediation commit.
- The post-remediation worktree cleanliness check now parses `git status -z`
  output (NUL-delimited, no quoting) instead of the line-oriented `--porcelain`
  variant, so untracked files whose names contain spaces, backslashes, or
  embedded newlines are decoded verbatim before being forwarded to
  `git add --intent-to-add`. The previous line parser passed Git's C-style
  quoted form (`"a b"`, `"back\\slash"`) to `git add`, which made the
  pathspec miss the file and rejected legitimate remediation output as a
  clean-state violation.
- Auto-commit runs now re-check `HEAD` and non-artifact worktree status before
  the first remediation attempt for each review finding. If another process
  edits or commits during the review/triage window, RevRem preserves the review
  artifact and stops before spending remediation work on a stale checkout.
- The public and packaged triage v2 schemas now accept the optional
  `suppressed_findings` array that RevRem already writes to triage artifacts
  after applying suppressions, so schema-validating consumers no longer reject
  valid suppressed v2 triage artifacts.
- Stale pending-review reuse now has a resolved no-op stop path. If the
  validation remediation emits `REVREM_STALE_REVIEW_STATUS: resolved`, checks
  pass, and the commit phase has no staged changes, RevRem stops with
  `stale_review_already_resolved` and surfaces the validation output instead
  of repeating the old stale finding as `no_changes_after_remediation`.
- Auto-commit safety guards now treat artifact exemptions as path-boundary
  exact, so sibling paths such as `artifacts2/...` are not ignored when the
  artifact directory is `artifacts`.
- Successful auto-commits now refresh the expected `HEAD` even when RevRem is
  launched from a repository subdirectory or linked-worktree-style checkout
  where `.git` is not directly under `cwd`.
- Commit-message drafting now detects read-only phase side effects. Newly
  created non-artifact helper files are removed with a diagnostic artifact and
  deterministic fallback subject; modifications to existing paths abort the
  commit phase instead of committing contaminated state.
- The post-remediation worktree cleanliness check no longer blocks legitimate
  patches that add new files. Untracked non-artifact files are now marked with
  `git add --intent-to-add` so the upcoming `git add -A` in the commit phase
  can pick them up, instead of failing the check before the commit flow can
  stage them. Auto-commit mode already refuses to start from a dirty
  worktree, so non-artifact files that appear after remediation are treated as
  intentional remediation output. Known generated paths should be covered by
  `.gitignore` or `--artifact-dir`, and secrets or policy violations remain the
  responsibility of configured verification and commit hooks. Auto-staged
  paths are recorded in the check artifact for visibility, and any
  `git add --intent-to-add` failure surfaces the underlying git error so the
  operator can clean up by hand.
- The post-remediation worktree cleanliness check no longer mutates the git
  index during check-only runs. `git add --intent-to-add` is now gated on
  `commit_after_remediation`, so a normal verification run leaves the
  operator's index and worktree untouched. Auto-commit behavior is unchanged:
  untracked non-artifact files are still intent-added so the upcoming commit
  phase can pick them up. In check-only mode, the check passes and lists the
  remaining untracked paths in the artifact so the operator can decide how to
  handle them.
- Provider subprocess timeouts enforced by RevRem are classified as
  non-transient even when the subprocess emitted partial stdout before
  RevRem's `Command timed out after ...` marker.
- Inner-check retry events now emit schema-compatible `iteration` labels
  (e.g. `1.1`, `1.1.1`) on `phase_start` and `phase_result` events instead
  of the `1-retry-1` / `1-retry-1.1` strings the events-v1 schema used to
  reject, so runs that actually exercise `--inner-check-retries` once
  again produce `events.jsonl` artifacts that validate against
  `docs/52-api/schemas/events-v1.schema.json`. The on-disk artifact stem
  keeps the operator-visible `remediation-1-retry-1.txt` /
  `check-1-retry-1-2.txt` shape documented in the devex guide; the
  events-v1 schema was widened from one to up to two dotted sub-indices
  (`[0-9]+(\.[0-9]+){0,2}`) so check sub-iterations under a retry still
  fit the contract.
- A no-op remediation that ends with an `unknown` last review status now
  exits with `final_status: "unknown"` (exit code 2) instead of being
  reported as `final_status: "clear"` (exit code 0). The
  `stopped_reason` remains `no_changes_after_remediation`, and the
  `clear` and `findings` mappings for that reason are unchanged. This
  preserves the prior non-clear exit for the case where RevRem never
  received a clear review signal.
- Stale-review validation now reports `stale_review_already_resolved`
  only after verification checks pass and a deterministic non-artifact
  Git status snapshot remains unchanged. This avoids a redundant final
  provider call when the stale finding is already resolved, while still
  failing the run if validation output claims resolution but leaves
  tracked edits, untracked files, or check-time side effects behind.
- The post-remediation worktree cleanliness check now fails (exit
  code 1) when untracked non-artifact files remain in a non-auto-commit
  run, instead of reporting `check_failures: 0` while leaving the
  files outside the reviewed `git diff` patch. The check stdout now
  starts with `Worktree cleanliness check FAILED`, lists the untracked
  paths, and tells the operator to remove scratch files, stage
  legitimate new files explicitly, or re-run with `--commit` to let
  RevRem stage them. The git index is still untouched in check-only
  mode; auto-commit mode keeps auto-staging untracked files via
  `git add --intent-to-add`.

### Changed

- Triage v2 and commit-message prompts are stricter for weaker secondary
  models: the triage prompt now includes exact `estimated_blast_radius`
  key names plus minimal valid JSON examples, and the commit-message prompt
  explicitly requires one output line with no explanatory prose.
- Structured triage now normalizes review priority severities (`P0`-`P4`) to
  schema severities before validation, preserving strict failure for unknown
  labels while allowing dogfood routing to proceed on common review output.
- Structured triage now also normalizes `needs_more_info.info_requested` values
  that are emitted as arrays of strings into a single newline-delimited string,
  and the v2 prompt clarifies fallback fingerprints for uniquely identifiable
  review comments without stable `f1:` IDs.
- Added a small captured-triage verification helper for replaying priority
  normalization evidence without shell heredocs or fragile pasted Python
  one-liners.
- Deterministic commit-message fallback subjects now strip repeated trigger
  verbs, avoid filename-derived scopes, and use deeper `src/code_review_loop`
  package scopes.
- README rewritten as the public project entry point.
- Package metadata now uses `revrem` as the public distribution identity while
  retaining `code-review-loop` as a compatibility console command.
- CI now builds the `revrem` wheel, validates package metadata, and smoke-tests
  the installed wheel on Linux and macOS.
- Local development gate expanded to include `git diff --check`.
- The CM2 commit-skip path now maps a `skipped_no_changes` outcome to
  `final_status: "clear"` only when the most recent review was `clear`, and to
  `final_status: "findings"` only when the most recent review explicitly found
  findings. An `unknown` review with no staged remediation remains
  `final_status: "unknown"` so an inconclusive review cannot become a clear
  exit. `stopped_reason` remains `no_changes_after_remediation`. The summary
  `schema_version` was bumped from `"1.0"` to `"1.1"` so scripted consumers
  that diff the schema can detect the contract change without reading the
  CHANGELOG; the on-disk shape of the summary is otherwise unchanged.
- Returncode-1 review results are now parsed for explicit/structured review
  status before provider-failure keyword classification. This preserves valid
  review findings that mention provider-like text such as "rate limit" or
  "API key" instead of misclassifying them as review invocation failures.

### Security

- Added detect-secrets baseline enforcement, gitleaks launch-scan guidance, and
  GitHub security reporting instructions.

## [0.3.2] - 2026-05-14

Release cut for the post-launch foundation work merged into `main`. This
release packages the public install smoke, diagnostics, artifact schemas,
fingerprints, suppressions, events, triage, budgets, and fake-harness
contracts that now back the stable foundation line.
