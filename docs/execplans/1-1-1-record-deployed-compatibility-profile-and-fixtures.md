# 1.1.1 Record the deployed compatibility profile and capture fixtures

This ExecPlan (execution plan) is a living document. The sections `Constraints`,
`Tolerances`, `Risks`, `Progress`, `Surprises & discoveries`, `Decision log`,
`Outcomes & retrospective`, `Conformance basis`, and `Verification plan` must
be kept up to date as work proceeds.

Status: DRAFT (design review applied; awaiting owner approval)

Branch: `1-1-1-record-deployed-compatibility-profile-and-fixtures`

Roadmap item: `1.1.1` in `docs/roadmap.md`.

No implementation may begin until the owner approves this plan and answers the
pre-probe decisions (1, 2, 5, 6, 9 and 10) in `Owner decisions and actions`.
The owner-run `EP-M0` deployment probe and the agent-run Kani smoke probe are
planning probes and may run before approval. Decision 4 is answered after
`EP-M0` produces its outputs and before `EP-M2` begins or any capture command
runs. Decision 11 is answered after `EP-M4` drafts ADR 0002 and before pull
request A is complete. The roadmap checkbox stays unchecked until `EP-M4`
records the accepted evidence.

## Purpose / big picture

Youxia is a native Rust command-line interface (CLI) and daemon that must
interoperate with the existing Lody service. Every later task assumes facts
about that service: which client and server versions are deployed, whether
workspace content is encrypted, which history backend sessions use, how the
Flock metadata format is encoded, what the Streams transport offers, which
token endpoints exist, and how presence is published. Today those facts are
inherited from source inspection of an old revision. Nothing in this repository
records what is actually deployed, and nothing stops a later document from
presenting an inherited assumption as an observed fact.

After this work a contributor can do three things that are impossible today.

1. Open `docs/compatibility-profile.md` and read a matrix in which every row
   states a claim about the deployed Lody profile, the class of evidence behind
   it, and the fixture or pinned source that supports it. A row that rests on
   an undocumented assumption says so and names the roadmap task that will
   resolve it.
2. Run `make test` and have the build fail if the matrix claims an observation
   without a resolvable fixture, cites source that is not pinned to a commit,
   carries a fixture without provenance, or omits a required dimension.
3. Load sanitized, version-pinned text fixtures from `tests/fixtures/compat/`
   in later tasks without touching a live service.

A small example shows the intended behaviour. Suppose a contributor edits the
matrix to claim that long-poll reads are observed, without adding a fixture:

```toml
[[row]]
id = "streams.live-long-poll"
dimension = "streams-capabilities"
slice = "observation"
claim = "The deployed Streams service serves live reads by long-poll"
evidence = "observed"
verdict = "exhibited"
fixtures = []
```

Today nothing happens. After this change `make test` fails with a diagnostic
naming the row and the rule:

```plaintext
row streams.live-long-poll: observed-without-fixture
  an observed claim must cite at least one fixture that resolves in the manifest
```

This plan closes the "Actual deployed profile" gate in RFC 0001 §12.2 to the
extent that evidence can be gathered without intended mutation of the deployed
service. It does not qualify murder (1.1.2), integrate a catalogue reader
(1.1.3), build the differential corpus (1.1.4), or choose the supported profile
(1.3.4).

## Constraints

- Implementation begins only after the owner approves this plan and answers the
  pre-probe decisions. The owner-run `EP-M0` deployment probe and the agent-run
  Kani smoke probe are planning probes and may run before approval. No capture
  command runs until decision 4 is answered after `EP-M0`.
- Capture makes no intended mutation of workspace-visible state. It must not
  create streams, publish presence, mark messages read, create, rename,
  archive, or delete sessions or workspaces, change the default workspace, log
  in or out, or upgrade, stop, start, or restart the Lody daemon. RFC 0001 §1.1
  governs this. Every `lody` invocation is nevertheless a second process beside
  the live daemon and may have side effects (local log, cache and token writes;
  server access records). `EP-M0` enumerates those per command, and the owner
  accepts them before any capture command runs.
- The owner runs every capture, sanitization and sealing command. The agent
  may run only `lody --version` and `lody <command> --help`. The agent must not
  use `lody` or the Lody Model Context Protocol tools to capture or provision
  anything.
- The agent never reads the quarantine directory `<Q>`, the projected directory
  `<P>` before the owner stages it into the worktree, the private term list, or
  `~/.lody/credentials.json`, and is never told the first three paths. The
  agent and the daemon share a user account, so this is a procedural control,
  not an enforced one.
- The agent must not modify the configuration of `lody-daemon.service`, manage
  the service, or signal its processes.
- `leynos/youxia` is a public repository. No committed file may contain a
  credential, token, account subject, e-mail address, personal name, hostname,
  workspace, session, machine or peer identifier, Internet Protocol address,
  home-directory path, exact capture time, or conversation content. This covers
  fixtures, manifests, snapshots, documentation, this plan, commit messages and
  pull-request text.
- No binary captured from the owner's account or host is committed in this
  task. Such captures are recorded as private descriptors only (D4).
- No Flock-encoded bytes are committed before task 1.1.2 settles the Flock
  licence question (RFC 0001 §2.3).
- Upstream source is cited by permalink to a commit. No upstream source text
  is copied into this repository.
- No commit that adds or changes a file under `tests/fixtures/compat/` is
  pushed until the owner has reviewed it and approved the push in writing.
- No output of a capture-stage command is written to `/tmp` or to any gate
  log. Raw quarantine output in `<Q>` is never scanned, sealed or exported;
  `project`, `summarize` and `describe` write only to the separate projected
  directory `<P>`, and `scan` and `seal` accept only files under `<P>`.
- This task creates no cursor, queue, or long-lived process. The capture tool
  bounds every command by an absolute deadline and an output byte cap. It
  reserves a shutdown window before the deadline for `SIGTERM`, a bounded
  `cancel_grace` period, `SIGKILL` and reaping: `SIGTERM` is sent at
  `deadline - shutdown_reserve`, `SIGKILL` at
  `deadline - shutdown_reserve + cancel_grace`, and the remaining reserve is
  for reaping. If the host cannot reap the child by the deadline, the tool
  reports the child as unreaped and hands cleanup to the owner; it never claims
  a hard return together with synchronous reaping.
- No row may cite an experimental software development kit (SDK) adapter, a
  surviving process, or replayable bytes as evidence of transparent turn
  restoration (RFC 0001 §14).
- The production binaries gain no new dependency. The evidence kernel in
  `src/compat_evidence/` uses only the standard library. Every new crate is a
  development dependency.
- No JavaScript, WebAssembly or TypeScript runtime enters the production path
  (RFC 0001 §12.1, "Production fallback").
- `unsafe` stays forbidden. No lint is silenced except by an item-scoped
  `#[expect(lint, reason = "...")]` as a last resort.
- No code file exceeds 400 lines (`AGENTS.md`).
- Every `assert!`, `assert_eq!` and `assert_ne!` carries a diagnostic message.
- Tests inject their environment; `clippy.toml` disallows `std::env::var` and
  its relatives.
- File access in Rust uses `cap_std::fs_utf8` and `camino`.
- All dependency requirements use caret syntax.
- Formal proofs contain no `assume`, `admit`, `external_body`, or other
  trusted shortcut. An unproved lemma stays in this plan as a statement.
- Kani and Verus are installed and version-checked through
  `leynos/rust-prover-tools` only. No recipe embeds `cargo install`,
  `cargo kani setup`, `curl`, `unzip`, `sha256sum` or
  `rustup toolchain install`, and no prover script is added under `scripts/`.
  `RUSTUP_TOOLCHAIN` is never overridden for Kani.
- `make kani`, `make kani-full` and `make verus` stay out of `make all`,
  `make test` and `make lint`.
- Completed ExecPlans are historical and must not be edited. RFC 0001's
  original baseline citations are preserved (RFC 0001 §14).
- `typos.toml` is generated; `scripts/uv_gate.py` is vendored. Neither is
  edited by hand.

If the objective cannot be met without violating a constraint, stop, record the
conflict in `Decision log`, and escalate.

## Tolerances (exception triggers)

The comparison base is `origin/main` at
`30ab7c3fe7f8cec3a2432a406ac9f0af3e4ca882`. Every limit measures net lines
(additions minus deletions) of committed work. This ExecPlan file is excluded
from every count. Insta snapshots (`tests/compat_profile/snapshots/**`), text
fixtures (`tests/fixtures/compat/**` except the two hand-authored TOML files),
and the generated `Cargo.lock` and `typos.toml` are excluded from line counts.

Classification is by path and is whole-file:

- Code: `src/**`, `tests/**/*.rs`, `tests/**/*.py`, `tests/features/**`,
  `verus/**`, `scripts/**`, and `Makefile`.
- Configuration: `Cargo.toml`, `.github/**`, `.cargo/**`, `tools/**`,
  `.config/**`, `typos.local.toml`, `.gitignore`,
  `tests/fixtures/compat/profile.toml` and
  `tests/fixtures/compat/*/manifest.toml`.
- Documentation: `docs/**` except `docs/execplans/**`, plus `README.md`.

Count with the following, substituting the base of the pull request being
measured:

```bash
BASE=30ab7c3fe7f8cec3a2432a406ac9f0af3e4ca882
PLAN=docs/execplans/1-1-1-record-deployed-compatibility-profile-and-fixtures.md
net() { git diff --numstat "$BASE"...HEAD -- "$@" \
  | awk '{ a += $1; d += $2 } END { print a - d }'; }
net src tests verus scripts Makefile ':(exclude)tests/fixtures' \
  ':(exclude)tests/compat_profile/snapshots'
net Cargo.toml .github .cargo tools .config typos.local.toml .gitignore \
  tests/fixtures/compat/profile.toml 'tests/fixtures/compat/*/manifest.toml'
net docs README.md ':(exclude)docs/execplans'
git diff --name-only "$BASE"...HEAD -- . ":(exclude)$PLAN" \
  ':(exclude)tests/compat_profile/snapshots' | wc -l
```

The one comparable plan, `docs/execplans/import-rust-template-repo-checks.md`,
budgeted 24 files, 1,200 code lines, 450 configuration lines and 250 prose
lines. It finished at 40 files, 3,046 code lines, 315 configuration lines and
1,193 prose lines: 2.5 times the code budget and 4.8 times the prose budget.
The limits were never revised; the owner's instruction to fix and merge was
recorded as the approval. The cause was missed scope: tests and documentation
for imported tooling were not estimated. The other two completed plans carry no
budgets. The budgets below are bottom-up estimates of every artefact named in
`Plan of work`, including tests and prose, with roughly 40% contingency for
code and 60% for prose, and they are set per pull request (D13).

Pull request A (`EP-M0` to `EP-M4`):

- Files: more than 55.
- Code: more than 4,500 net lines. Estimate: kernel 300, Rust adapters and
  tests 1,600, capture tool 650, Python tests 650; total 3,200.
- Configuration: more than 600 net lines. Estimate: `Cargo.toml` 35, matrix
  and manifest 350; total 385.
- Documentation: more than 1,500 net lines. Estimate: profile document 350,
  Architectural Decision Record (ADR) 160, developers' guide 200, design
  document 80, repository layout 40, contents 10, users' guide 10, RFC pointer
  5; total 855.
- Fixture bytes: more than 256 KiB committed in total, or any single fixture
  above 64 KiB.

Pull request B (`EP-M5`):

- Files: more than 20. Code: more than 800 net lines (harnesses 250, contract
  tests 250, Makefile 50). Configuration: more than 300 (workflows 180, pins 5,
  other 20). Documentation: more than 400 (inventory, ledger, commands).

Pull request C (`EP-M6`):

- Files: more than 15. Code: more than 800 net lines (proof 400, contract
  test 80, Makefile 20). Configuration: more than 200. Documentation: more than
  250.

All pull requests:

- Interface: any public item outside `youxia::compat_evidence`.
- Dependencies: any crate beyond those listed in
  `Interfaces and dependencies`, or any normal (non-development) dependency.
- Architecture: any need to open the live daemon's store directly (for
  example through SQLite), intercept Transport Layer Security (TLS), or run a
  command outside the approved allowlist.
- Profile: `EP-M0` finds that the workspace the owner names for Ishiban is
  encrypted, or needs Roost history for essential coverage. RFC 0001 §2.4 makes
  that a prerequisite decision for the owner.
- Sanitization: any scan finding in a file staged for commit, or any
  projection failure. Stop; never edit a file by hand to clear a finding.
- Side effects: `EP-M0` shows that an allowlisted command changes
  workspace-visible state or rewrites a credential file.
- Iterations: a focused test or proof still fails after three attempts.
- Solver: a Kani harness exceeds 10 minutes or 8 GiB, or the Verus proof set
  exceeds 5 minutes, after one bounded attempt at decomposition.
- Time: a milestone exceeds four hours of agent effort, excluding queueing for
  compile admission and waiting for the owner.
- Ambiguity: two valid readings of a requirement lead to materially different
  outcomes.

Each category is enforced independently. Spare capacity in one does not offset
another.

## Risks

- Risk: a committed file leaks private data into a public repository.
  Severity: high. Likelihood: medium. Mitigation: no binary captures are
  committed (D4); text fixtures are produced by allowlist projection, which
  keeps only enumerated non-identifying values and object keys (D14); a scan
  runs as a second layer; the owner stages fixtures and approves the push (D15).
- Risk: an unprojected raw capture is exported or blocks the tripwire.
  Severity: high. Likelihood: low. Mitigation: `project`, `summarize` and
  `describe` write to `<P>`; `scan` and `seal` accept only `<P>` and refuse
  paths outside it; `<Q>` is never scanned or exported.
- Risk: a `lody` command has a side effect the plan did not expect, such as a
  token refresh that races the daemon's refresh owner. Severity: high.
  Likelihood: low to medium. Mitigation: `EP-M0` builds a per-command
  side-effect table from source at the deployed tag and an owner-run
  before-and-after listing; the capture tool sends `SIGTERM` at
  `deadline - shutdown_reserve`, escalates to `SIGKILL` after a bounded
  `cancel_grace`, and reaps within the reserve; if the child remains unreaped
  at the deadline, the tool reports it and leaves cleanup to the owner; the
  owner accepts the table, the shutdown reserve and the unreaped-child
  trade-off before capture.
- Risk: a child cannot be reaped by the command deadline. Severity: medium.
  Likelihood: low. Mitigation: the shutdown reserve sends `SIGTERM` early
  enough for `cancel_grace` and `SIGKILL`; the tool reports `shutdown_timeout`
  and hands cleanup to the owner rather than claiming a hard return; the owner
  accepts the trade-off (decision 4).
- Risk: the deployed profile differs from the profile the design assumes.
  Severity: high. Likelihood: high for versions (already observed), unknown for
  encryption and backend. Mitigation: `EP-M0` records counts by protection and
  backend first, with `unknown` where a field is not exposed; the profile
  tolerance stops work.
- Risk: wire-level facts (Streams capabilities, token endpoints, presence)
  cannot be observed without TLS interception. Severity: medium. Likelihood:
  high. Mitigation: record them as `inspected-source` at the deployed tag or
  `assumed`, each with a resolving task; never promote them to `observed`.
- Risk: the server version is not exposed to clients. Severity: low.
  Likelihood: high. Mitigation: record `unknown` with the probes attempted.
- Risk: task 1.1.2 needs Flock bytes that this task does not commit.
  Severity: medium. Likelihood: high. Mitigation: owner decision 1 states the
  consequence; the private descriptor records format and codec; committed Flock
  samples come from the upstream implementation with synthetic input in 1.1.4,
  or from a throwaway account on a throwaway host under a separate approval.
- Risk: Kani's bundled toolchain rejects this crate's pinned nightly,
  `.cargo/config.toml` unstable keys (`codegen-backend`, `embed-metadata`), or
  the `clang` and mold linker settings. Severity: medium. Likelihood: medium.
  Mitigation: an agent-run scratch probe in `EP-M0`, before the kernel API is
  fixed; netsuke's remedy is an environment gate in the Cargo configuration
  plus explicit `RUSTFLAGS`; pull request B cannot block the roadmap item.
- Risk: the Verus model drifts from the Rust kernel. Severity: medium.
  Likelihood: medium. Mitigation: the row rule is checked exhaustively on the
  shipped function; Kani drives the shipped `assess`; the ledger states the
  relation as "model proof; correspondence sampled".
- Risk: the harness module is never compiled by the ordinary gates, so lint
  failures hide there. Severity: low. Likelihood: high. Mitigation: `EP-M5`
  adds an explicit `cfg(kani)` lint pass.
- Risk: `mdtablefix` reformats the matrix table. Severity: low. Likelihood:
  high. Mitigation: the documentation check compares parsed cell tuples.
- Risk: the profile goes stale when Lody upgrades again. Severity: medium.
  Likelihood: high. Mitigation: profiles are keyed by identifier; recapture
  adds a new profile directory; `INV-PROFILE-MATCH` stops an old fixture
  grounding a new claim. Automatic drift detection is out of scope.
- Risk: budgets are exceeded as in the one comparable plan. Severity: medium.
  Likelihood: medium. Mitigation: per-pull-request budgets with larger
  contingency; prover work is stacked and separable.

## Progress

- [x] (2026-12-17 17:11Z) Confirmed branch, base and the absence of a remote
  branch; renamed the session branch; loaded the `codegraph-mcp`, `kani`,
  `rust-router`, `verus`, `execplans` and `firecrawl-mcp` skills.
- [x] (2026-12-17 17:40Z) Reconnaissance by four Wyvern scouts and direct
  reading of RFC 0001 §§1, 2, 5, 6, 8.1, 10, 12 and 14.
- [x] (2026-12-17 18:05Z) First draft committed as a checkpoint.
- [x] (2026-12-17 19:00Z) Three-member expert review received and applied
  (D12 to D18).
- [ ] Owner answers the pre-probe decisions (1, 2, 5, 6, 9 and 10).
- [ ] `EP-M0` owner-run deployment probe and agent-run Kani smoke probe.
- [ ] Owner approves this plan and answers decision 4 after `EP-M0`; no
  capture command or `EP-M2` work starts before then.
- [ ] `EP-M1` evidence kernel, adapters, gate and initial honest matrix.
- [ ] `EP-M2` capture, projection, scan and sealing tool.
- [ ] `EP-M3` owner-run capture and committed text fixtures.
- [ ] `EP-M4` documentation and roadmap closure; the owner accepts ADR 0002
  (decision 11) before pull request A is complete.
- [ ] `EP-M5` prover tooling on-ramp and Kani harnesses (pull request B).
- [ ] `EP-M6` Verus proof of the gate model (pull request C).

## Surprises & discoveries

- Observation: the deployed client is far ahead of the design baseline.
  Evidence: `lody --version` printed `0.122.0` on 2026-12-17; RFC 0001 pins CLI
  0.104.0 at commit `d3179e1f7538b61d0a6acc6be0a324281be4e3c0`. Impact: every
  library version in RFC 0001 §2.5 must be re-read at the deployed tag.
- Observation: three different Lody revisions are in play. Evidence: RFC 0001
  pins `d3179e1f…`; `docs/youxia-design.md` §2.1 pins `61bd9701a5ed…`; the tag
  `lody-cli-v0.122.0` resolves to `17b1ca1703011460d5b1571dfe3c0bd1b9ff0ec4`.
  Impact: the matrix needs a drift column rather than a single baseline.
- Observation: protocol libraries moved at the deployed tag. Evidence:
  `pnpm-workspace.yaml` at `lody-cli-v0.122.0` pins `loro-crdt` 1.21.1,
  `@loro-dev/streams-client` 0.17.2, `@loro-dev/streams-crdt` 0.26.2,
  `@loro-dev/flock-wasm` ^0.5.0 and `@loro-dev/roost` 0.4.0. RFC 0001 §2.5
  records 1.17.0, 0.12.2 and 0.20.0 for the first three. Impact: source
  evidence only; recorded as `inspected-source`.
- Observation: the native Streams client has not moved. Evidence: crates.io
  lists `loro-streams-client` 0.1.0 as its only version, while `loro` is at
  1.21.1. Impact: Streams parity risk grows; it stays a later gate (2.2.4).
- Observation: both `leynos/youxia` and `LodyAI/Lody` are public, and Lody is
  Apache-2.0. Evidence: `gh repo view` and `gh api repos/LodyAI/Lody`. Impact:
  a public-repository sanitization bar; source is citable by permalink.
- Observation: this repository has no Rust test framework, fixture directory,
  dependency or prover tooling. Evidence: `Cargo.toml` has an empty
  `[dependencies]` table; `tests/stub.rs` is the only Rust test. Impact: this
  plan introduces the first of each.
- Observation: `docs/contracts/storage.sql` lists `loro`, `flock` and `roost`
  as room backends, while `docs/contracts/ishiban-session.schema.json` lists
  `loro`, `roost` and `unknown` as history backends. Impact: out of scope;
  recorded for 1.3.4.
- Observation: neither model repository uses a `tools/rust-prover-tools/REF`
  file or a `FORMAL-SKIP` stub. Evidence: netsuke and chutoro pin
  `PROVER_TOOLS_SOURCE` in their Makefiles at
  `b7e3c3e1b42f74b0b4742367f2972f813f66d69c`; the string `FORMAL-SKIP` occurs
  in neither. Impact: this plan follows the model repositories (D9).
- Observation: the host Python is 3.12 and `tests/tooling/` is deliberately
  standard-library only, while `rust-prover-tools` requires Python 3.14.
  Evidence: `python3 --version`; `docs/developers-guide.md`, "Repository check
  boundaries". Impact: the capture tool is a `scripts/` uv script targeting
  Python 3.14 through its PEP 723 block and is tested under `scripts/tests/`
  (D7); `uv` supplies the 3.14 interpreter for both it and `prover-tools`.
- Observation: the review panel showed that a byte scan cannot clear a
  Conflict-free Replicated Data Type (CRDT) snapshot, because identifiers and
  timestamps are stored in columnar, delta and variable-length encodings.
  Impact: D4 was rewritten; no captured binary is committed.

## Decision log

- D1. Decision: evidence is classified by a closed set of six classes,
  defined in `Abstract model`. Rationale: the roadmap requires that the matrix
  "distinguishes observed support from undocumented assumptions"; fewer classes
  would hide the difference between reading the deployed tag's source and
  guessing, and free text cannot be checked. Date/Author: 2026-12-17, planning
  agent.
- D2. Decision: the gate's decision rules live in a dependency-free library
  module, `youxia::compat_evidence`; parsing, hashing and file access live in
  the integration test target. Rationale: Kani must drive shipped code, and a
  pure kernel keeps the production dependency graph empty. This is the sole
  reason for a library module; the ADR records it. Its location is provisional:
  task 1.2.1 may relocate it with no compatibility shim. Rejected: a test-only
  helper (Kani could only check a mirror) and a new workspace crate (1.2.1 owns
  workspace creation). Date/Author: 2026-12-17, planning agent.
- D3. Decision: the machine-readable matrix
  `tests/fixtures/compat/profile.toml` is the source of truth; the table in
  `docs/compatibility-profile.md` is checked against it by parsed cell tuples.
  Rationale: one source prevents drift; tuple comparison survives `mdtablefix`.
  Date/Author: 2026-12-17, planning agent.
- D4. Decision: no binary captured from the owner's account or host is
  committed. Each is recorded as a private descriptor marked uncommitted:
  format, codec, size class, an owner attestation and a retention statement,
  with no digest and no exact length. A row grounded only by private
  descriptors is rendered "observed (private fixture)". Committed binary
  fixtures come from the pinned upstream implementation with synthetic input in
  task 1.1.4. Rationale: a clean byte scan does not establish that a CRDT
  snapshot is free of identifiers; a digest of a private blob is unverifiable
  by readers and is a stable correlator. Rejected: committing snapshots from a
  disposable workspace after scan and sign-off, which still embeds the real
  account's member and machine records. Date/Author: 2026-12-17, review panel;
  owner to confirm (owner decision 1).
- D5. Decision: no TLS interception in this task. Rationale: it needs a
  private certificate authority and a second client against the live account.
  Wire-level rows stay `inspected-source` or `assumed`. Date/Author:
  2026-12-17, planning agent; owner may overrule.
- D6. Decision: sanitization has one implementation, in the Python capture
  tool, run at capture time and again in `make test-scripts` (and the `verify`
  subcommand for the branch). The Rust gate checks structure, provenance and
  digests only. Rationale: two scanners would diverge. Date/Author: 2026-12-17,
  planning agent; revised 2026-12-23 (review).
- D7. Review revision (scripting standards): `scripts/compat_fixtures.py`
  follows `docs/scripting-standards.md`: Python 3.14 through
  `#!/usr/bin/env -S uv run --script` with a PEP 723 block pinning
  `cyclopts>=2.9` and `cuprum==0.2.0b2`, a Cyclopts command tree,
  `pathlib.Path` and `shutil` for file operations, and external processes
  through cuprum's typed `Program` catalogue and `ExecutionContext`. Its tests
  are `pytest` modules under `scripts/tests/` mirroring the script name, using
  `pytest-mock`, `cmd-mox` and `pytest-bdd` where they fit, and a new
  `test-scripts` Makefile target runs them through `$(UV_GATE) tool` with pinned
  `pytest` and plugins. The `tests/tooling/` standard-library rule in
  `docs/developers-guide.md` is not changed; a script under `scripts/` is a
  different estate. Rationale: `docs/scripting-standards.md` is the repository
  standard for scripts that launch external processes, and cuprum supplies the
  allowlisted, deadline-aware execution this tool needs. Rejected: the earlier
  standard-library and `argparse` design, which would either hand-roll process
  groups and deadlines or deviate from the scripting standard. Date/Author:
  2026-12-23, review response; owner may overrule (owner decision 9).
- D8. Decision: Kani and Verus are both used, on the evidence kernel only, in
  stacked pull requests that do not gate the roadmap item. Rationale: see
  `Formal verification decision`. Date/Author: 2026-12-17, planning agent,
  following the owner's instruction to use `leynos/rust-prover-tools` modelled
  on netsuke and chutoro.
- D9. Decision: prover wiring copies the model repositories: a
  `PROVER_TOOLS_SOURCE` commit pin in the Makefile; `tools/kani/VERSION`;
  `tools/verus/VERSION` and `tools/verus/SHA256SUMS`; delegated `install-kani`,
  `kani-check`, `install-verus` and `verus` targets; `kani` and `kani-full`
  invoking `cargo kani` directly after `kani-check`, as both models do; proofs
  under `verus/<kernel>/main.rs` (netsuke); and a verification ledger (chutoro).
  `PROVER_TOOLS` is invoked through this repository's `$(UV_GATE)` helper with
  Python 3.14, because the Makefile routes uv tools through
  `scripts/uv_gate.py`. Date/Author: 2026-12-17, planning agent.
- D10. Decision: `tests/stub.rs` is deleted in `EP-M1`, and
  `docs/repository-layout.md` is corrected in the same milestone. Rationale:
  the file's documentation says to delete it once real tests exist.
  Date/Author: 2026-12-17, planning agent.
- D11. Decision: `Cargo.lock` is committed when the first dependencies land.
  Rationale: RFC 0001 §2.5 requires a pinned graph, and this is an application
  crate. Task 1.2.1 still owns review of the production graph; this task adds
  development dependencies only. Date/Author: 2026-12-17, planning agent.
- D12. Review revision (verification): the row rule now constrains every
  class; citation resolution, profile matching and uniqueness became named
  invariants with tests; the kernel moved to enumerable types (`CitationState`,
  `SourceState`, `DimensionSet`) with a per-clause `has_defect` instead of a
  first-defect function; a proof-only entry point was removed; lemmas that
  restated definitions were replaced by postconditions of the executable
  function. Date/Author: 2026-12-17, review panel and planning agent.
- D13. Review revision (scope): delivery is three stacked pull requests. Pull
  request A satisfies and ticks roadmap 1.1.1. Pull requests B (Kani) and C
  (Verus) stack on A and do not gate it. The Kani smoke probe moved into
  `EP-M0`, before the kernel API is fixed. Date/Author: 2026-12-17, review
  panel and planning agent.
- D14. Review revision (privacy): text fixtures are produced by allowlist
  projection, not denylist substitution. The tool parses each file, keeps
  values only for paths on an enumerated per-fixture allowlist, replaces every
  other scalar with a typed placeholder, and fails closed on input it cannot
  parse. Object keys are not values and receive the same treatment: a key not
  on the fixture's key allowlist is removed or replaced by a typed placeholder
  such as `<key:2>`, so a private name cannot survive as a key. `project`
  writes only into the projected directory `<P>`; `scan` and `seal` read only
  `<P>`, never the raw quarantine `<Q>`. Rationale: listings and logs are
  host-wide; a term list will miss values, and a raw file that happens to have
  no finding would otherwise be exported. Date/Author: 2026-12-17, review
  panel; revised 2026-12-23 (review).
- D15. Review revision (privacy): the owner stages sealed fixtures into the
  worktree; the agent never reads the quarantine `<Q>` or the projected
  directory `<P>` before staging. Only `<P>` is scanned or sealed. Fixture
  commits have a push hold point. A blanket read-only axiom was replaced by an
  `EP-M0` side-effect table that the owner accepts. Date/Author: 2026-12-17,
  review panel; revised 2026-12-23 (review).
- D16. Decision: the acceptance floor for "capture fixtures" is the committed
  text fixture set listed in `EP-M3`, plus private descriptors for the Flock
  and Loro stores. If any floor fixture cannot be committed, the roadmap item
  stays unchecked and Status becomes BLOCKED. Rationale: reconciles the scope
  review (a dependant must be able to load something) with the privacy review
  (no captured binary may be published). Date/Author: 2026-12-17, planning
  agent; owner to confirm (owner decision 1).
- D17. Decision: `verdict` describes what the deployed service or client
  exhibits, never what Youxia supports; its values are `exhibited`, `partial`,
  `absent` and `undetermined`. Each row also carries a delivery slice
  (`observation`, `hosting` or `fleet`). Rationale: keeps read-only Ishiban
  observation separate from agent hosting and fleet rollout in the matrix
  itself. Date/Author: 2026-12-17, review panel.
- D18. Decision: `googletest` matchers are used for assertions over
  collections (`GateReport::findings()` and manifest violations);
  `pretty_assertions` is used for whole-value comparisons; `insta` is used for
  rendered diagnostics only. Date/Author: 2026-12-17, planning agent.
- D19. Review revision (process control): the capture tool bounds every
  command by an absolute deadline and reserves a shutdown window before it.
  Against cuprum v0.2.0-beta2 (`cuprum==0.2.0b2`),
  `SafeCmd.run(…, timeout=T,
  context=ExecutionContext(cancel_grace=G, process_group=OWN_GROUP,
  env=…, env_mode=EnvMode.REPLACE))`
  passes `timeout=T` to the run method and keeps `ExecutionContext` for
  directory, environment and process-group settings; `cancel_grace` is an
  `ExecutionContext` field in that release (the run method takes only
  `timeout`), and `timeout` on the run method overrides the context's default.
  `T = deadline - shutdown_reserve` and
  `shutdown_reserve = G + reap_allowance`, for example a 60 s deadline with
  `G = 2 s` and `reap_allowance = 3 s`, so `T = 55 s`. On expiry cuprum sends
  `SIGTERM` to the child's process group at `deadline - 5 s`, waits `G`, sends
  `SIGKILL` at `deadline - 3 s`, and reaps the direct child and settles the
  group within the remaining reserve. Cuprum's own post-`SIGKILL` wait on the
  direct child is unbounded, so the tool also runs its own deadline check and
  reports `shutdown_timeout` with the child's process group if the child is
  still unreaped at the deadline; it hands cleanup to the owner rather than
  claiming a hard return with synchronous reaping. A child in an
  uninterruptible state (D-state) cannot be reaped by `SIGKILL`; the owner
  accepts that trade-off and the cleanup responsibility. Acceptance tests cover
  a child that ignores `SIGTERM` and is killed and reaped, and a simulated reap
  that exceeds the deadline and yields `shutdown_timeout`. Date/Author:
  2026-12-23, review response; revised 2026-12-24 (timeout placement).

## Outcomes & retrospective

Not yet started. At completion, compare the result with
`Purpose / big picture`, reconcile every discovery with RFC 0001,
`docs/youxia-design.md` and the new ADR, and record budget use against
`Tolerances`.

## Context and orientation

### The repository today

The inspected base is `30ab7c3fe7f8cec3a2432a406ac9f0af3e4ca882` on `main`. The
repository is a single Cargo package named `youxia`, edition 2024, with no
dependencies. `src/lib.rs` exposes `greet()`, `src/main.rs` prints it, and
`tests/stub.rs` is a disposable placeholder. The toolchain is
`nightly-2026-11-12`, which enables the Polonius alpha borrow checker; see
`docs/polonius.md`. The new code is not borrow-sensitive.

Lint policy is strict and applies to tests. `Cargo.toml` denies `unwrap_used`,
`expect_used` (tests are exempt through `clippy.toml`), `indexing_slicing`,
`string_slice`, `missing_assert_message`, `shadow_*`, `print_stdout`,
`self_named_module_files`, `missing_docs` and `unsafe_code`. `clippy.toml` caps
cognitive complexity at 9, arguments at 4, and function length at 70 lines.

Python tooling tests live in `tests/tooling/`, use only the standard library's
`unittest`, and import helpers with `from support import ...`. There is no
`__init__.py`, so a single module is run by discovery with a `-p` pattern, as
shown in `Concrete steps`. Scripts under `scripts/` follow
`docs/scripting-standards.md`: Python 3.14, a PEP 723 uv script block,
Cyclopts, cuprum and pytest tests under `scripts/tests/`. Every definition under
`scripts` and `tests` needs a docstring; `make interrogate` enforces 100%.

The Makefile routes uv tools through `UV_GATE ?= python3 scripts/uv_gate.py`,
in the form `$(UV_GATE) tool --python <version> --from '<source>' -- <tool>`.

The gate commands at the base revision, plus the `EP-M2` addition, are:

- `make check-fmt`: `cargo fmt --all -- --check` and `mdtablefix --check`.
- `make lint`: `interrogate`, build-tool checks, YAML, Actions and shell
  lints, `cargo doc`, `cargo clippy` and `whitaker`.
- `make typecheck`: `cargo check --all-targets --all-features`.
- `make test`: `cargo nextest run` (or `cargo test`) then workspace doctests.
- `make test-ui`: compile-time contract targets; none exist today.
- `make test-tooling`: the Python `unittest` suite.
- `make test-scripts`: the `scripts/tests/` pytest suite (added in `EP-M2`).
- `make test-workflow-contracts`: the pinned `cv005-contracts` check.
- `make markdownlint`: `markdownlint-cli2` then `make spelling`.
- `make nixie`: Mermaid diagram validation.
- `make fmt`: applies `cargo fmt` and `mdtablefix`; run it after every
  documentation change.

`make all` does not include `typecheck`, `markdownlint` or `nixie`. There is no
prover target today. Continuous integration (CI) runs job `build-test` in
`.github/workflows/ci.yml` on pull requests.
`.github/workflows/mutation-testing.yml` is a thin caller of a shared reusable
workflow with an `extra-args` input and no exclusion list.

### The design documents

RFC 0001 (`docs/rfcs/rfc-0001-native-rust-cli-and-daemon.md`) states that its
findings "do not establish the currently deployed CLI/server profile" and that
"Implementation must requalify that profile". Its §2.2 lists the independent
protocols; §2.3 makes native Flock a blocking gate and leaves its licence
unresolved; §2.4 sets the first supported profile as "an authorized,
unencrypted workspace with Loro history" and requires inspecting "its
protection and backend distribution" first; §5.2 defines cursor, offset and
producer-identity obligations for Streams; §8.1 describes authentication at the
inspected revision; §10.1 calls for "licensed, minimized fixtures from the
pinned TypeScript implementation"; §12.2 lists the "Actual deployed profile"
gate, whose evidence is "CLI version, supported cloud endpoints, workspace
protection/backend mix".

`docs/youxia-design.md` §1.2 defines a compatibility profile as "Selected
client/service versions, data formats, capabilities, and workflows that
qualification covers". Its §2.1 says "source-level client expectations need
live qualification". No document fixes a location or format for the profile,
matrix or fixtures.

Ownership boundaries this plan respects: `arun` owns agent pipes and transport
continuity and does not interpret the Agent Client Protocol (ACP); Magitek
supplies bounded ACP inside `youxiad`; murder owns the Flock-compatible
metadata model and codecs; Ishiban is a read-only consumer of resumable
observations. This task records evidence about the upstream service. It
qualifies none of those components and hosts no agent.

### What reconnaissance already established

These public facts were gathered on 2026-12-17. They are planning evidence, not
committed fixtures.

```plaintext
$ lody --version
0.122.0
$ gh api repos/LodyAI/Lody/commits/lody-cli-v0.122.0 --jq .sha
17b1ca1703011460d5b1571dfe3c0bd1b9ff0ec4
$ gh api repos/LodyAI/Lody --jq .license.spdx_id
Apache-2.0
```

The installed `lody` is a shim that sets `LODY_DATA_DIR` and executes a managed
service binary. Its help text documents `lody session observe` as observing
"without executing or marking messages read", `lody doctor` with `--sync-log`
as analysing `sync_trace_v1` logs, and `lody sync` as writing the local cache;
`lody sync` is therefore excluded from capture. Whether the list commands accept
`--json` is not yet known.

The host has `zstd` and `sqlite3`. It has neither `gitleaks` nor `mitmproxy`.

### Prover tooling in the model repositories

`leynos/rust-prover-tools` provides a `prover-tools` CLI and requires Python
3.14. Its `kani install` subcommand reads `tools/kani/VERSION`. Its
`kani check-version` subcommand takes `--kani-command` and compares the running
verifier with that pin. Its `verus install` subcommand reads
`tools/verus/VERSION` and `tools/verus/SHA256SUMS` and unpacks under `.verus/`.
Its `verus run` subcommand takes repeatable `--proof-file` and `--extra-arg`
flags and returns the verifier's exit status.

netsuke (inspected at `c238994f`) pins Kani `0.67.0` and Verus
`0.2026.10.04.426d8b0`. Its checksum file holds the digest
`624018662868563a7bec0dd07be5e4dd0c3d61124b4b55105765884bf2d4d1a0` for the
archive `verus-0.2026.10.04.426d8b0-x86-linux.zip`. Its Makefile pins
`PROVER_TOOLS_SOURCE` to commit `b7e3c3e1b42f74b0b4742367f2972f813f66d69c`.
Harnesses sit beside the code in a `verification.rs` module gated by
`#[cfg(kani)]`. Proofs live at `verus/<kernel>/main.rs`. A test asserts that
every proof root is named in the proofs workflow. Its proofs workflow filters on
`verus/**`, `tools/verus/**`, `Makefile` and the workflow file, and has a
weekly schedule. CI installs the tools with the shared action
`leynos/shared-actions/.github/actions/install-prover-tools`.

chutoro (inspected at `9591451b`) uses the same pin and delegated targets. A
contract test replaces `PROVER_TOOLS` with a recording script and asserts the
exact delegated subcommand and that a failing tool fails the target. Its
`docs/formal-verification-ledger.md` records, for each proof, the production
symbol, the model symbol, the representation relation and an evidence class.
Its Verus proofs verify an independent model and say so.

### Signposts

Read these before implementing: `docs/rust-testing-with-rstest-fixtures.md`,
`docs/rstest-bdd-users-guide.md`, `docs/rust-doctest-dry-guide.md`,
`docs/reliable-testing-in-rust-via-dependency-injection.md`,
`docs/lessons-on-daemon-design-and-hot-path-preservation.md`,
`docs/polonius.md`, `docs/scripting-standards.md` and
`docs/documentation-style-guide.md`. Load these skills as the work reaches them:
`rust-router`, `rust-unit-testing`, `rust-types-and-apis`, `rust-errors`,
`proptest`, `kani`, `verus`, `rust-verification`, `arch-decision-records`,
`en-gb-oxendict`, `commit-message`, `pr-creation` and `github-stacks`. Use
`codegraph-mcp` for structural code questions.

## Conformance basis

Upstream artefacts, all inspected at base revision `30ab7c3`:

- `docs/roadmap.md`, task 1.1.1 and its dependants 1.1.2, 1.1.3, 1.1.4, 1.2.1
  and 1.3.4.
- `docs/rfcs/rfc-0001-native-rust-cli-and-daemon.md`, status Proposed, §§1.1,
  2, 5.2, 8.1, 10.1, 12.2 and 14.
- `docs/youxia-design.md`, §§1.1, 1.2, 2.1, 2.2 and 12.
- `docs/adrs/adr-0001-linux-supervision-and-agent-transport.md`, status
  Proposed; constrains ownership only.
- `AGENTS.md` and `docs/documentation-style-guide.md` as governing standards.

There is no Terms of Reference document. Requirements derived for this plan:

- `REQ-DIMENSIONS`: the profile records client version, server version,
  content mode, history backend, Flock format, Streams capabilities, token
  endpoints and presence protocol (roadmap 1.1.1).
- `REQ-PROVENANCE`: every fixture carries source and version provenance
  (roadmap 1.1.1).
- `REQ-SANITIZED`: committed fixtures are sanitized (roadmap 1.1.1).
- `REQ-MINIMIZED`: fixtures are licensed and minimized; each has a stated
  reason to exist (RFC 0001 §10.1).
- `REQ-DISTINGUISH`: the matrix distinguishes observed support from
  undocumented assumptions (roadmap 1.1.1).
- `REQ-NO-MUTATION`: gathering evidence makes no intended mutation upstream
  (RFC 0001 §1.1).
- `REQ-NO-HEAD-ASSUMPTION`: source at a revision is not treated as deployment
  (RFC 0001 §12.2).
- `REQ-DEPLOYED-GATE`: CLI version, supported cloud endpoints, and workspace
  protection and backend mix are recorded (RFC 0001 §§2.4 and 12.2).
- `REQ-SLICES`: observation evidence is kept apart from hosting and fleet
  evidence, and nothing implies turn restoration (roadmap phases 2 to 4; RFC
  0001 §14).
- `REQ-OFFLINE`: fixtures support offline compilation and contract checks
  (roadmap 1.2.1; RFC 0001 §10.3).

Observed gaps:

- `GAP-NO-PROFILE`: no profile document, matrix or fixture exists.
- `GAP-NO-GATE`: nothing mechanically prevents an unsupported claim.
- `GAP-DRIFT`: the deployed client is 18 minor versions past the baseline.
- `GAP-NO-PROVERS`: no Kani or Verus tooling exists in this repository.

Trace links:

```plaintext
REQ-DIMENSIONS    -> INV-COVERAGE       -> EP-M1 -> gate::every_dimension_is_recorded
REQ-DISTINGUISH   -> INV-ROW-RULE       -> EP-M1 -> row_rule::exhaustive_table
REQ-DISTINGUISH   -> INV-GATE           -> EP-M1 -> tests/features/compat_profile.feature
REQ-DISTINGUISH   -> INV-GATE (bounded) -> EP-M5 -> make kani
REQ-DISTINGUISH   -> V-ASSESS (model)   -> EP-M6 -> make verus
REQ-NO-HEAD-ASSUMPTION -> INV-ROW-RULE (source pinned) -> EP-M1 -> row_rule
REQ-PROVENANCE    -> INV-PROVENANCE, INV-DIGEST, INV-PROFILE-MATCH -> EP-M1, EP-M3
REQ-PROVENANCE    -> INV-RESOLVE, INV-UNIQUE -> EP-M1 -> facts::*, load::*
REQ-SANITIZED     -> INV-PROJECT, INV-TRIPWIRE -> EP-M2, EP-M3 -> scripts/tests
REQ-MINIMIZED     -> manifest field `reason` -> EP-M3 -> manifest::every_fixture_has_a_reason
REQ-NO-MUTATION   -> INV-ALLOWLIST      -> EP-M0, EP-M2 -> scripts/tests/test_compat_fixtures_capture.py
REQ-DEPLOYED-GATE -> EP-M0, EP-M3       -> rows citing protection-backend-mix
REQ-SLICES        -> row field `slice`  -> EP-M1 -> model::slice_is_required
REQ-OFFLINE       -> EP-M3              -> CARGO_NET_OFFLINE=true make test
GAP-NO-PROVERS    -> EP-M5              -> make kani-check, contract tests
GAP-DRIFT         -> EP-M4              -> docs/compatibility-profile.md drift table
```

## Verification plan

### Abstract model

The model is independent of file formats and of Rust.

Evidence classes, from strongest to weakest:

- `observed`: produced by the deployed client while talking to the deployed
  service, and backed by a fixture.
- `inspected-artefact`: read from the installed client without exercising the
  service (for example its version or help text), and backed by a fixture.
- `inspected-source`: read from upstream source at a named commit. It shows
  what the code says, not what is deployed.
- `documented`: stated in a published document.
- `assumed`: an undocumented assumption.
- `unknown`: not determined.

A verdict says what the deployed service or client exhibits: `exhibited`,
`partial`, `absent` or `undetermined`. `Dimension` is the set of eight required
dimensions.

A row carries a dimension, a class, a verdict, a citation state, a source
state, and two flags saying whether a rationale and a resolving roadmap task
are present. The citation state summarizes the row's fixture citations against
the manifest of its own profile:

- `uncited`: the row cites nothing.
- `committed`: every citation resolves, and at least one resolves to a
  committed fixture.
- `private-only`: every citation resolves, all to private descriptors.
- `dangling`: at least one citation does not resolve.

The source state is `none`, `unpinned` (a source is given, but not at a
40-character commit) or `pinned`.

The row rule `ok(r)` holds exactly when none of these defects holds:

- `dangling-citation`: the citation state is `dangling`.
- `observed-without-fixture`: the class is `observed` and the citation state
  is `uncited`.
- `artefact-without-fixture`: the class is `inspected-artefact` and the
  citation state is `uncited`.
- `source-not-pinned`: the class is `inspected-source` and the source state
  is not `pinned`.
- `documented-without-source`: the class is `documented` and the source state
  is `none`.
- `unknown-with-determined-verdict`: the class is `unknown` and the verdict
  is not `undetermined`.
- `missing-rationale`: the class is `assumed` or `unknown` and no rationale
  is present.
- `missing-resolving-task`: the class is `assumed` or `unknown` and no
  resolving task is present.

Each defect is an independent predicate, so a row can have several. A matrix is
a finite sequence of rows of any length. Write `gate_ok(m)` when every row
satisfies `ok` and every dimension appears in at least one row.

A row is presented as "observed (private fixture)" exactly when its class is
`observed` and its citation state is `private-only`.

Malformed input never reaches the model: the loader rejects it with a typed
error first. The row domain is finite: 8 dimensions, 6 classes, 4 verdicts, 4
citation states, 3 source states and two flags give 9,216 rows.

### Invariants and lemmas

- `INV-ROW-RULE`: for every row and every defect, `has_defect` returns true
  exactly when that defect's predicate above holds. Establishes
  `REQ-DISTINGUISH` and `REQ-NO-HEAD-ASSUMPTION` per row.
- `INV-GATE`: `assess(rows)` reports a finding `(i, d)` exactly when row `i`
  has defect `d`, with findings in ascending row order and a fixed defect order
  within a row; it reports a dimension missing exactly when no row has it; and
  `is_accepted()` is true exactly when there are no findings and no missing
  dimension.
- `INV-COVERAGE`: `Dimension::ALL` contains every variant exactly once, and
  the dimension set built from it is full. Without this, a ninth variant
  omitted from `ALL` would silently drop from coverage.
- `INV-PRIVATE-VISIBLE`: the rendered evidence cell of a row is "observed
  (private fixture)" exactly when the model says so; such rows are also listed
  in the profile document's open-gaps section.
- `INV-RESOLVE`: citations resolve only against the manifest of the row's own
  profile; the citation state computed by the adapter equals the model's
  definition over the set of distinct cited identifiers.
- `INV-PROFILE-MATCH`: every manifest entry's `client_version` and
  `source_commit` equal the profile's.
- `INV-UNIQUE`: the loader rejects duplicate row identifiers, duplicate
  fixture identifiers, and two entries sharing a path.
- `INV-PROVENANCE`: committed fixture files and committed manifest entries
  are in one-to-one correspondence; every entry has every provenance field
  required for its kind; a private descriptor has an attestation and a
  retention statement and has no digest or length.
- `INV-DIGEST`: each committed file's SHA-256 digest and byte length equal
  its manifest entry.
- `INV-DOC-SYNC`: the matrix table in `docs/compatibility-profile.md` has the
  same rows, in the same order, as `profile.toml`.
- `INV-PROJECT`: projection output contains a source value only at a path on
  the fixture's value-path allowlist; every other scalar is a typed
  placeholder; object keys not on the fixture's key allowlist do not appear in
  the output and are removed or replaced by a typed placeholder; equal source
  values map to equal placeholders within one capture; input that cannot be
  parsed is refused. `project` writes only into the projected directory `<P>`;
  `scan` and `seal` read only `<P>`.
- `INV-TRIPWIRE`: no file changed on the branch, and no committed fixture,
  raw or decompressed, matches a generic rule; at capture time none contains an
  owner-supplied private term in any supported encoding. This is a tripwire for
  known shapes. It does not establish absence.
- `INV-ALLOWLIST`: the capture tool executes only argument vectors on its
  closed allowlist, and refuses any path matching `credentials*`.

Verification conditions proposed for the Verus milestone. They are hypotheses
about the proof structure and may be refined, merged or split.

- `V-ASSESS`: the verified executable `exec_assess(rows)` ensures that its
  report is accepted exactly when `gate_ok(rows@)` holds, where `gate_ok` is
  the quantified specification and acceptance is computed from the report. This
  is a postcondition of executable code with loop invariants, not an unfolding
  of a definition.
- `L-FINDINGS-EXACT`: the findings sequence contains `(i, d)` exactly when
  row `i` has defect `d`, once each, in the stated order.
- `L-COVERAGE-FOLD`: the bit-set fold over rows has a bit set exactly when
  some row has that dimension.
- `L-PREFIX-STABLE`: the findings of a matrix are a prefix of the findings of
  any extension of it, and extension never clears a coverage bit. A reviewer
  may therefore trust a finding on a partial matrix.
- `L-WITNESS`: an explicit eight-row matrix is accepted, and named
  single-fault variants are rejected with exactly the intended finding. This
  shows the antecedents are inhabited.

### Axioms (trusted, not verified here)

- `AXIOM-SHA256`: the `sha2` crate and Python's `hashlib` compute SHA-256.
  Boundary: digest checks in the adapter and the sealing step.
- `AXIOM-TOML`: the `toml` crate and Python's `tomllib` parse TOML
  faithfully. Boundary: adapter and tool.
- `AXIOM-DECOMPRESS`: `zstd`, `gzip` and `zlib` decompress faithfully.
  Boundary: the tripwire scan; exercised by scanning planted compressed terms.
- `AXIOM-SCAN-INCOMPLETE`: a scan cannot see identifiers or timestamps held
  in binary, delta, variable-length or unsupported compressed encodings.
  Boundary: every sanitization claim. This is why binaries are not committed.
- `AXIOM-SIDE-EFFECTS`: the allowlisted commands have only the side effects
  listed in the `EP-M0` table. Boundary: capture. It rests on source reading
  and one before-and-after listing, and on the owner's acceptance.
- `AXIOM-TAG`: the tag `lody-cli-v0.122.0` identifies the source of the
  installed 0.122.0 client. Boundary: every `inspected-source` row. The profile
  document states this assumption.
- `AXIOM-PROVERS`: Kani, the C Bounded Model Checker (CBMC), Verus and Z3 are
  sound for the features used. Boundary: `EP-M5` and `EP-M6`.

### Methods per obligation

- Obligation: `INV-ROW-RULE`.
  Method: exhaustive enumeration in an `rstest`-driven test, later repeated by
  Kani. Rationale: the domain has 9,216 rows and 8 defects, so enumeration is
  complete rather than sampled. Domain: every row crossed with every defect.
  Artefact: `tests/compat_profile/row_rule.rs`; later
  `src/compat_evidence/verification.rs`, harness
  `has_defect_matches_each_clause`. Evidence: red against a stub kernel that
  reports no defect; green after implementation. Non-vacuity: the test counts,
  per defect, how many rows have it and asserts each count is non-zero and
  below the total. The expected predicate is written clause by clause from
  `Abstract model`, while the kernel is written as a `match`; the two shapes
  differ on purpose. Negative control: make `source-not-pinned` accept
  `unpinned`; the table must fail; revert.
- Obligation: `INV-GATE`, `INV-COVERAGE`.
  Method: `rstest` cases and behaviour-driven scenarios; `proptest`; later Kani
  with eight symbolic rows. Rationale: examples fix the contract; `proptest`
  samples long matrices; Kani exhausts short ones on shipped code. Domain:
  `proptest`, 0 to 64 arbitrary rows; Kani, 0 to 8 rows built with
  `rows.get(..n)`, unwind bound derived from the loop and confirmed by
  unwinding assertions. Artefact: `tests/compat_profile/gate.rs`,
  `gate_properties.rs`, `behaviour.rs`; later harnesses
  `assess_findings_are_exact_8_rows`,
  `assess_accepts_exactly_clean_full_matrices_8_rows` and
  `dimension_all_is_complete`. Evidence: `make test`; later `make kani`.
  Non-vacuity: the `proptest` oracle is a quantifier-style function written
  independently of the kernel (`all`, `any` and `filter` over the rows) and
  compared on arbitrary matrices; a classifier asserts that accepted,
  defect-only, missing-only and mixed matrices all occur; a second property
  checks prefix stability. Kani covers require an accepted matrix and a
  rejected one for each reason. One-off mutations: drop a row from the loop;
  invent a finding; both must be rejected.
- Obligation: `INV-RESOLVE`, `INV-PROFILE-MATCH`, `INV-UNIQUE`.
  Method: `rstest` table on the adapter and loader; `proptest` against a
  set-based oracle for citation state. Rationale: this is the step the kernel
  abstracts away; a defect here would defeat the gate while every proof stays
  green. Artefact: `tests/compat_profile/facts.rs` and `load.rs`. Non-vacuity:
  cases for a duplicate citation, an identifier present only in another
  profile's manifest, an empty manifest, a mismatched client version, and each
  kind of duplicate, each rejected with its own typed error.
- Obligation: `INV-PROVENANCE`, `INV-DIGEST`, `INV-PRIVATE-VISIBLE`.
  Method: `rstest` cases over small trees built in temporary directories, plus
  one test on the real tree. Artefact: `tests/compat_profile/manifest.rs` and
  `render.rs`. Non-vacuity: an orphan file, a dangling entry, a missing field,
  a flipped byte, a wrong length, a private descriptor without attestation, and
  a private descriptor that carries a digest are each rejected.
- Obligation: `INV-DOC-SYNC`.
  Method: one test comparing parsed tuples with `pretty_assertions`; the parser
  skips the table caption. Artefact: `tests/compat_profile/doc_sync.rs`.
  Non-vacuity: a unit case with one altered cell must differ.
- Obligation: `INV-PROJECT`, `INV-TRIPWIRE`, `INV-ALLOWLIST`, and bounded
  shutdown. Method: `pytest` cases under `scripts/tests/`, with `pytest-mock`
  for Python-level seams and `cmd-mox` shims for external executables; seeded
  generated cases cover projection. Rationale: `docs/scripting-standards.md`
  requires pytest for scripts. Artefact:
  `scripts/tests/test_compat_fixtures_project.py`,
  `test_compat_fixtures_scan.py`, `test_compat_fixtures_capture.py`,
  `test_compat_fixtures_seal.py` and `test_compat_fixtures_cli.py`. Evidence:
  `make test-scripts`. Non-vacuity: a value off the allowlist never survives
  projection, for generated nested documents; a private name used as an object
  key is removed or replaced by a placeholder; a raw file under `<Q>` is
  refused by `scan` and `seal` and a projected file under `<P>` is accepted; a
  term planted as plain text, case-folded, UTF-16, base64 at three alignments,
  percent-encoded, JSON-escaped, and inside zstd, gzip and zlib frames at a
  non-zero offset is detected each time; a manifest stanza containing a home
  path is refused; a mutating argument vector (for example the
  `session archive` subcommand) is refused before any process starts; output
  above the byte cap ends the command; a child that ignores `SIGTERM` is
  escalated to `SIGKILL` and reaped before the deadline; a simulated reap that
  exceeds the deadline yields `shutdown_timeout` with cleanup handed to the
  owner.
- Obligation: `V-ASSESS`, `L-FINDINGS-EXACT`, `L-COVERAGE-FOLD`,
  `L-PREFIX-STABLE`, `L-WITNESS`. Method: Verus, on verified executable loops
  over a sequence model. Rationale: the claims quantify over matrices of any
  length. Domain: all finite sequences of rows. Artefact:
  `verus/compat_evidence/main.rs` and sibling modules. Evidence: `make verus`
  reports zero errors; record the verified count. Non-vacuity: `L-WITNESS`; a
  scratch edit that weakens one clause of the model's row rule must make
  `V-ASSESS` fail, then be reverted; acceptance uses `--no-cheating` if the
  pinned binary offers it. Residual gap: the proof is about a model. Verifying
  `src/` directly would need a `vstd` or macro dependency in the production
  crate, which the no-dependency constraint forbids. Correspondence with the
  Rust kernel is checked by the exhaustive table and Kani, not proved.

### Formal verification decision

The evidence gate is the contractual logic of this task: a false acceptance
silently turns an assumption into an observation, and every later compatibility
claim is read through it. It is small, pure and stable, so it is the one place
formal methods are proportionate.

For shipped code, the evidence is the exhaustive table for the row rule and
Kani for `assess` up to eight rows. Kani adds exhaustive exploration of the
real loop, report construction and bit-set arithmetic that sampling cannot give.

Verus adds one thing the others cannot: the gate claim for matrices of any
length. That claim is about an independent model, and the ledger records its
evidence class as "model proof; correspondence sampled". It is included because
the owner asked for Verus support through `rust-prover-tools`, and because
establishing the on-ramp on a small kernel is cheaper than doing so later on
recovery state machines. It is stacked last so that it cannot delay the roadmap
item, and the owner may drop it (owner decision 9).

Neither tool is warranted elsewhere. TOML parsing, digest comparison, file
enumeration and Markdown rendering are integration plumbing over trusted
libraries. Projection, scanning and capture run in Python against host state.
Diagnostics are covered by snapshots.

What remains unverified: the model-to-code relation is tested, not proved; the
adapter that computes citation state is tested, not proved; the claims in the
matrix are only as true as the evidence gathered; and `AXIOM-TAG`,
`AXIOM-SIDE-EFFECTS` and `AXIOM-SCAN-INCOMPLETE` rest on judgement.

### Suggested BDD features

Behaviour-driven development (BDD) scenarios run under `rstest-bdd`. The
feature file is `tests/features/compat_profile.feature`, bound from
`tests/compat_profile/behaviour.rs`, and runs under `make test`.

```gherkin
Feature: Compatibility evidence gate
  The matrix may make a claim only when its class of evidence is grounded.

  Scenario: A fully grounded matrix is accepted
    Given a profile with one row for every required dimension
    And every row is grounded as its evidence class requires
    When the profile is checked
    Then the profile is accepted

  Scenario: An observed claim without a fixture is rejected
    Given an accepted profile
    And the row "streams.live-long-poll" is observed and cites no fixture
    When the profile is checked
    Then the check reports "observed-without-fixture" for "streams.live-long-poll"

  Scenario: A citation of a missing fixture is rejected
    Given an accepted profile
    And the row "client.cli-version" cites the fixture "no-such-fixture"
    When the profile is checked
    Then the check reports "dangling-citation" for "client.cli-version"

  Scenario: Source evidence must be pinned to a commit
    Given an accepted profile
    And the row "flock.library-version" is inspected-source with a branch link
    When the profile is checked
    Then the check reports "source-not-pinned" for "flock.library-version"

  Scenario: An assumption must name the task that will resolve it
    Given an accepted profile
    And the row "presence.transport" is assumed with no resolving task
    When the profile is checked
    Then the check reports "missing-resolving-task" for "presence.transport"

  Scenario: A row with two defects reports both
    Given an accepted profile
    And the row "server.version" is unknown with verdict "exhibited" and no rationale
    When the profile is checked
    Then the check reports "unknown-with-determined-verdict" for "server.version"
    And the check reports "missing-rationale" for "server.version"

  Scenario: Every required dimension must be recorded
    Given an accepted profile
    And every row for the dimension "token-endpoints" is removed
    When the profile is checked
    Then the check reports the missing dimension "token-endpoints"

  Scenario: A fixture whose bytes changed is rejected
    Given an accepted profile with a committed fixture "cli-version"
    And one byte of that fixture file is altered
    When the profile is checked
    Then the check reports "digest-mismatch" for "cli-version"

  Scenario: A private descriptor grounds an observation visibly
    Given an accepted profile
    And the row "flock.store-codec" cites only the private descriptor "flock-store"
    When the profile is checked
    Then the profile is accepted
    And the row "flock.store-codec" is rendered as "observed (private fixture)"

  Scenario: A private descriptor needs an owner attestation
    Given an accepted profile
    And the private descriptor "flock-store" has no attestation
    When the profile is checked
    Then the check reports "missing-provenance-field" for "flock-store"

  Scenario: A fixture from another profile cannot ground a claim
    Given an accepted profile for client version "0.122.0"
    And the fixture "cli-version" records client version "0.104.0"
    When the profile is checked
    Then the check reports "profile-mismatch" for "cli-version"
```

Scenarios 1 to 7 trace to `REQ-DISTINGUISH`, `REQ-NO-HEAD-ASSUMPTION` and
`REQ-DIMENSIONS`; 8 to 11 to `REQ-PROVENANCE` and D4. All belong to `EP-M1`.

## Plan of work

Delivery is three stacked pull requests (D13). Pull request A carries `EP-M0` to
`EP-M4`, satisfies roadmap 1.1.1 and ticks it. Pull request B carries `EP-M5`
and stacks on A. Pull request C carries `EP-M6` and stacks on B. Neither B nor
C gates the roadmap item. Use the `github-stacks` skill.

Gates for every milestone that changes Rust or Python: `make check-fmt`,
`make lint`, `make typecheck`, `make test`, `make test-ui`, `make test-tooling`
and `make test-scripts`. Gates for every milestone that changes Markdown:
`make fmt`, then `make check-fmt`, `make markdownlint` and `make nixie`.
Milestones that change workflows also run `make test-workflow-contracts`. Proof
gates are named in the milestones that own them.

### `EP-M0` deployment probe and Kani smoke probe (prototype)

Question 1 (owner-run): what does the deployed client expose, what are its side
effects, and does the named workspace fit the first supported profile?

Question 2 (agent-run): does Kani accept this crate's toolchain and Cargo
configuration?

Both probes may run before the owner approves this plan (Action 3). No capture
command runs until Decision 4 is answered after `EP-M0`.

For question 1 the agent first reads upstream source at commit `17b1ca17…` and
drafts a side-effect table: for each candidate command, its code path, local
writes, network calls and token-refresh behaviour, and whether any identifier
it prints acts as a bearer capability. The owner then runs the probe commands in
`Concrete steps`, which print only keys, kinds and counts, and reports those.
The owner names the workspace Ishiban needs.

`EP-M0` ends by writing into this plan: the final command allowlist; the
side-effect table; the per-fixture field and key allowlists; the source of each
floor fixture; the counts by protection and by history backend; the named
workspace's protection and history backend; whether a server version is
exposed; and the shape of the local store (file kinds only). The owner approves
that list before `EP-M2`.

The counts come from bounded read-only probes in `Concrete steps`. Each probe
prints only key names, kinds and counts, is capped at 20 s (kill-after 5 s) and
256 KiB of output per command, and records `unknown` when the deployed client
exposes no field, a probe times out, hits the byte cap, exits non-zero or
returns invalid JSON. In particular: `workspace list --json` may omit
`contentMode`, so a protection count is derived from workspace objects only
when they expose it, and otherwise recorded as `unknown`; `session list --json`
and `session show --json` carry `historyBackend` on session metadata when
exposed, so a backend count is derived from those and recorded as `unknown`
when the field is absent; the session probe is capped at a 500-session sample,
so reaching the cap reports the backend distribution as incomplete rather than
claiming a complete mix, with `backend_counts_note` set to `incomplete`,
`unknown` or `complete` and a separate detail line explaining the limit; the
named workspace's protection and backend are read from the same responses; and
server-version exposure is probed through `doctor --sync-log --json`,
`daemon status` and `session show --json` key names, with `unknown` when a
probe is incomplete or no version field appears. The store listing reports
`store_files_status` as `complete`, `incomplete` at 100,000 files or `unknown`
when `find` fails, and prints extension counts only when the listing is
complete. The file-extension count is derived from each basename only, with
`(none)` for files without an extension (including extensionless dotfiles),
only a fixed set of known non-identifying extensions counted by label,
`(other)` for any other suffix, and no store path or file identifier printed.
The whole `EP-M0` probe runs in a subshell whose `EXIT` trap removes its
private scratch directory and whose `INT` and `TERM` traps remove it and exit
with 130 or 143, so an interrupted probe does not continue to later commands.

For question 2 the agent, on a scratch branch that is never merged, adds one
trivial harness and runs Kani through `prover-tools`. If Kani rejects the
pinned nightly or `.cargo/config.toml`, record the error and revisit D2 before
`EP-M1` fixes the kernel API. Delete the scratch branch afterwards.

Failure cases: a list command lacks `--json` (record it; capture its help text
only); the before-and-after listing shows a credential file rewritten
(side-effect tolerance); the named workspace is encrypted or Roost-backed
(profile tolerance); a probe field is absent, a probe times out, hits the byte
cap, exits non-zero or returns invalid JSON (record `unknown` and continue).

### `EP-M1` evidence kernel, adapters, gate and initial honest matrix

Requirements: `REQ-DIMENSIONS`, `REQ-PROVENANCE`, `REQ-DISTINGUISH`,
`REQ-NO-HEAD-ASSUMPTION`, `REQ-SLICES`. Decisions: D1, D2, D3, D10, D11, D17,
D18.

Red first. Add the development dependencies. Create `src/compat_evidence/` with
the types in `Interfaces and dependencies` and a stub in which `has_defect`
returns `false` and `assess` reports nothing. Write the feature file, the
exhaustive row-rule test and the gate cases. Run the focused command and record
scenarios 2 to 7 failing because no finding is reported.

Green. Implement `row.rs` (`has_defect`, `RowDefect::ALL`), `dimension.rs`
(`Dimension::ALL`, `DimensionSet`) and `gate.rs` (`assess`, `GateReport`).
Every public item has Rustdoc with an example. Then build the test-side
adapters under `tests/compat_profile/`, whose root is
`tests/compat_profile/main.rs` (Cargo discovers it as test target
`compat_profile`): `model.rs` (serde types), `load.rs` (capability-based
loading, typed errors, uniqueness), `manifest.rs` (correspondence, digests,
profile match), `facts.rs` (citation and source state), `render.rs` (row tuples
and diagnostics) and `doc_sync.rs`.

Add insta snapshots for the rendered diagnostics of a multi-defect profile,
paired with `googletest` assertions on the finding set. Add the `proptest`
module.

Create the real tree: `tests/fixtures/compat/profile.toml` with rows for every
dimension, classed honestly from reconnaissance. No row is `observed` or
`inspected-artefact` yet, because no fixture exists. Library versions at the
deployed tag are `inspected-source` rows under `client-version`, with
permalinks to commit `17b1ca17…`. Cloud endpoint hosts are rows under
`token-endpoints` and `streams-capabilities`. Streams rows record offset and
resume, producer identity, and live-read modes separately (RFC 0001 §5.2).
Create `tests/fixtures/compat/lody-cli-0.122.0/manifest.toml` with no fixtures,
and `docs/compatibility-profile.md` with the captioned table between
`<!-- compat-matrix:start -->` and `<!-- compat-matrix:end -->`.

Delete `tests/stub.rs`; correct `docs/repository-layout.md`; commit
`Cargo.lock`. Refactor under the clippy thresholds and rerun the gates.

Failure cases covered: each defect; several defects on one row; each missing
dimension; every loader rejection; every manifest violation.

### `EP-M2` capture, projection, scan and sealing tool

Requirements: `REQ-SANITIZED`, `REQ-NO-MUTATION`. Decisions: D6, D7, D14, D15,
D19.

Red first: write the `pytest` modules under `scripts/tests/`; they fail on
import. Then create `scripts/compat_fixtures.py` as a PEP 723 uv script
(`cyclopts>=2.9`, `cuprum==0.2.0b2`; Python 3.14) with a Cyclopts command tree
and these subcommands. Add a `test-scripts` Makefile target that runs pytest
through `$(UV_GATE) tool`, wire it into `make all`, the ordinary gate list and
CI after `setup-uv`, and record the new suite in `docs/developers-guide.md`.

- `capture`: runs only allowlisted argument vectors through cuprum with an
  explicit environment mapping (`EnvMode.REPLACE`), a deadline per command
  (default 60 s), a shutdown reserve of 5 s, a `cancel_grace` of 2 s on the
  `ExecutionContext`, an owned process group and an output cap of 512 KiB per
  command; exceeding the cap closes the stream and applies the same shutdown
  sequence. The run method receives `timeout = deadline - 5 s` (D19), so on
  expiry it sends `SIGTERM` at `deadline - 5 s`, waits `cancel_grace`, sends
  `SIGKILL` at `deadline - 3 s`, and reaps the direct child with up to 1 s for
  group settlement inside the reserve. A guard at the absolute deadline reports
  `shutdown_timeout` and an unreaped child if reaping has not completed (for
  example in uninterruptible sleep), refuses to start another command until the
  owner confirms cleanup, and never claims both a hard return and synchronous
  reaping. Raw output is written with mode 0600 to a fresh timestamped
  quarantine directory `<Q>` outside any worktree, created with `umask 077`
  under the user's state directory; it is never scanned, sealed or exported.
- `summarize`: reads raw listings from `<Q>` and writes counts only, for
  example workspaces by protection and sessions by history backend, to the
  projected directory `<P>`.
- `project`: reads selected raw files from `<Q>`, applies the per-fixture
  value-path and object-key allowlists (D14), and writes projected files to the
  separate projected directory `<P>` given by `--out`. Non-allowlisted object
  keys are removed or replaced by typed key placeholders such as `<key:2>`;
  values outside the value-path allowlist become typed placeholders such as
  `<id:1>`, `<string:3>` and `<time>`; equal source values or keys map to equal
  placeholders within one capture; records outside the selected workspace are
  dropped. It refuses unparsable input and refuses to write outside `<P>`.
- `describe`: reads the leading bytes and size of a store file and writes a
  private descriptor file to `<P>`: format, codec and size class only. It does
  not copy the store file.
- `scan`: the tripwire, run on `<P>` only and never on `<Q>`. It searches
  projected files and their decompressed bytes for private terms in the
  encodings listed under `INV-TRIPWIRE` and for generic rules (bearer and JSON
  Web Token shapes, e-mail addresses, private-key headers, common key prefixes,
  universally unique identifiers, Internet Protocol addresses, host names,
  credentials in query strings, Git remote addresses and home-directory paths).
  It prints the rule and byte offset, never the matched text or a term,
  including in errors.
- `seal`: runs on `<P>` only. It refuses any input path outside `<P>` and any
  file with a finding; otherwise it copies the projected file to a separate
  export directory `<E>` and writes `stanzas.toml` there with normalized
  provenance (D15). It scans its own stanzas.
- `verify`: reruns the generic rules over `tests/fixtures/compat/` and over
  every file changed against the base. A `pytest` case invokes it.

Failure cases covered: an argument vector off the allowlist; a deadline; the
output cap; a child that ignores `SIGTERM` and is escalated to `SIGKILL` and
reaped within the reserve; a simulated reap that exceeds the deadline and yields
`shutdown_timeout` with cleanup handed to the owner; a resumption attempt
before the owner confirms cleanup; unparsable input; a private name as an
object key; a raw quarantine file that is never scanned or sealed; a scan
finding; a stanza with a home path.

### `EP-M3` owner-run capture and committed text fixtures

Requirements: `REQ-PROVENANCE`, `REQ-SANITIZED`, `REQ-MINIMIZED`,
`REQ-DEPLOYED-GATE`, `REQ-OFFLINE`. Decisions: D4, D15, D16.

The owner runs `capture` into the quarantine directory `<Q>`, then `summarize`,
`project` and `describe` into the separate projected directory `<P>`, then
`scan` and `seal` on `<P>` only. The owner reviews the export directory `<E>`,
copies it into `tests/fixtures/compat/lody-cli-0.122.0/`, and deletes `<Q>`,
`<P>` and `<E>`. The agent then adds the stanzas to the manifest, upgrades the
rows that the fixtures ground, updates the documentation table, runs the gates,
and commits locally. The owner reviews `git show --stat` and the staged bytes
and approves the push in writing.

The acceptance floor (D16) is these committed text fixtures, each with a
`reason`: the client version output; the client command inventory from help
text; one projected workspace listing; one projected session listing; one
projected `session observe` output; one projected sync-log excerpt showing
stream naming and operation kinds; and the protection and backend counts. The
Flock and Loro stores are recorded as private descriptors. Rows that capture
cannot ground stay as they are.

Verify offline with `CARGO_NET_OFFLINE=true make test`.

Failure cases: a scan finding or projection failure (stop; sanitization
tolerance); a command ends at its deadline, cap or `shutdown_timeout` (record;
do not retry more than once; a `shutdown_timeout` waits for the owner to
confirm cleanup); a floor fixture cannot be produced (leave 1.1.1 unchecked,
set Status to BLOCKED, record the gap).

### `EP-M4` documentation, ADR and roadmap closure

Write
`docs/adrs/adr-0002-compatibility-evidence-classes-and-fixture-provenance.md`
(status Proposed until the owner accepts under decision 11). It decides the
evidence taxonomy, fixture provenance, the private-descriptor rule, and why the
kernel is a library module. It selects no supported mode; that is task 1.3.4.
Record the owner's acceptance and set the status to Accepted before ticking
roadmap 1.1.1.

Add a new §2.3 to `docs/youxia-design.md` documenting the kernel's interface,
ownership and reuse policy, with a pointer to the profile document and ADR. Add
one sentence near RFC 0001's preamble pointing at the profile, leaving baseline
citations unchanged.

Complete `docs/compatibility-profile.md`: profile identity; the three revisions
and a drift table; evidence-class definitions; the captioned matrix with a
slice column; open gaps, including every private-fixture row and every
assumption with its resolving task; a "Non-claims" section stating that nothing
here is evidence of hosting, fleet behaviour or turn restoration; licence and
attribution notes; and the recapture procedure.

Update `docs/developers-guide.md` (fixture conventions, the capture tool as a
scripting-standards script with a `scripts/tests/` pytest suite, the kernel's
permitted callers), `docs/repository-layout.md` (`tests/fixtures/`,
`tests/features/`, `tests/compat_profile/`, `scripts/tests/`), and
`docs/contents.md` (the profile document and ADR). `docs/users-guide.md`
describes the generated template; state there that application behaviour is
unchanged.

Tick roadmap item 1.1.1 and its sub-items only after the owner accepts ADR 0002
(decision 11). Reconcile discoveries with the conformance basis and set Status
to COMPLETE for pull request A's scope.

Failure cases: a stale claim elsewhere in `docs/` (search for `0.104.0` and
`d3179e1f` and reconcile, excluding completed ExecPlans and RFC citations).

### `EP-M5` prover tooling on-ramp and Kani harnesses (pull request B)

Requirements: `GAP-NO-PROVERS`; bounded `INV-GATE`. Decisions: D8, D9.

Add `tools/kani/VERSION` (`0.67.0`). Add to the Makefile a
`PROVER_TOOLS_SOURCE` variable pinned to a 40-character commit (start from
`b7e3c3e1…`), a `PROVER_TOOLS` variable as shown in `Concrete steps`, and four
targets: `install-kani` (delegates `kani install`), `kani-check` (delegates
`kani check-version` with the Cargo Kani command), `kani` (named harnesses,
prerequisite `kani-check`) and `kani-full`. Apply whatever remedy `EP-M0` found
necessary for the Cargo configuration.

Declare the `kani` configuration name under `[lints.rust]` as shown in
`Concrete steps`. Add `src/compat_evidence/verification.rs` behind
`#[cfg(kani)]` with the harnesses named in `Verification plan`. Derive
`kani::Arbitrary` on the kernel types with `cfg_attr`. Run a `cfg(kani)` lint
pass, because the ordinary gates never compile this module.

Add `tests/tooling/test_prover_targets.py`: a recording fake `prover-tools`;
one assertion per delegated target; a failing-tool case; a check that the pin
is a 40-character commit and equals the workflow's `prover-tools-sha`; a check
that no recipe contains a forbidden installer string; a check that no prover
script exists under `scripts/`; and a check that the `#[kani::proof]` names in
`src/` equal the `--harness` names in the Makefile.

Add CI jobs modelled on chutoro: `kani` on pull requests (30-minute timeout,
one named commit of `install-prover-tools` with `tools: kani`, then
`make kani`) and a scheduled `kani-full`. Exclude the harness module from
mutation testing by passing an `--exclude` flag for
`src/compat_evidence/verification.rs` through the existing `extra-args` input.

Create `docs/formal-verification-ledger.md` and add the harness inventory and
commands to `docs/developers-guide.md`. Run the one-off mutations and record
their transcripts.

Failure cases: an unsatisfied cover; an unwinding assertion failure; a timeout
or memory breach (solver tolerance); a harness missing from the Makefile
inventory.

### `EP-M6` Verus proof of the gate model (pull request C)

Add `tools/verus/VERSION` (`0.2026.10.04.426d8b0`) and
`tools/verus/SHA256SUMS`, re-verifying the digest against the upstream release
before committing. Add `.verus/` to `.gitignore`. Add Makefile targets
`install-verus` and `verus`, the latter delegating `verus run` with
`--proof-file verus/compat_evidence/main.rs`.

Create `verus/compat_evidence/main.rs` with sibling modules for the row rule
and the gate. Define the model exactly as in `Abstract model`, write the
verified executable loop, then the verification conditions. Each file begins
with a `//!` comment; each `pub(super) proof fn` has a doc comment stating its
property in words.

Add `.github/workflows/proofs.yml` with a `verus` job filtered as in netsuke,
and a `tests/tooling` case asserting that every `verus/*/main.rs` is named in
that workflow and every named file exists. Extend the prover-target contract
test to `install-verus` and `verus`. Update the ledger and inventory.

If a condition proves unnecessary or needs decomposition, update
`Verification plan` first, then the proof.

Failure cases: an open goal after three attempts (escalate; do not add a
trusted body); a proof set over 5 minutes (solver tolerance).

## Milestones and plateaus

Each milestone is a coherent state. Compatibility decision for all of them:
none. Every interface is new, pre-1.0 and unreleased; no shim is prescribed.

- `EP-M0`. Outcome: recorded probe facts, an approved allowlist and owner
  decision 4; no tracked change but this plan. Evidence: the tables in
  `Artefacts and notes`. Conformance: no capture command ran before owner
  acceptance. Recovery: rerun. Remaining: everything else.
- `EP-M1`. Outcome: a gate that fails `make test` on an ungrounded claim, and
  an honest matrix with no observed rows. Evidence: eleven scenarios pass; the
  red transcript is recorded. Conformance: no normal dependency; public surface
  limited to `compat_evidence`. Recovery: revert the milestone commits.
  Remaining: capture, fixtures, proofs.
- `EP-M2`. Outcome: a tested capture tool; no fixture yet. Evidence:
  `make test-scripts` passes, including refusals and shutdown cases.
  Conformance: allowlist closed; scripting-standards script with cuprum and
  Cyclopts. Recovery: revert. Remaining: capture, proofs.
- `EP-M3`. Outcome: the floor fixtures committed with provenance; grounded
  rows upgraded. Evidence: `make test` passes offline; `verify` reports no
  finding; the owner's push approval is recorded. Conformance: no binary
  committed; byte limits held. Recovery: before push, `git reset` the local
  commit; after push, follow the leak procedure in `Idempotence and recovery`.
  Remaining: documentation, proofs.
- `EP-M4`. Outcome: documentation, ADR and roadmap agree with the tree.
  Evidence: all ordinary gates pass; roadmap 1.1.1 is ticked. Conformance: ADR
  selects no supported mode. Recovery: revert. Remaining: proofs.
- `EP-M5`. Outcome: pinned prover tooling and Kani evidence on the shipped
  kernel. Evidence: `make kani-check` and `make kani` pass with required covers
  satisfied; contract tests pass. Conformance: formal targets absent from `all`,
  `test` and `lint`. Recovery: close pull request B; A is unaffected.
  Remaining: the unbounded model proof.
- `EP-M6`. Outcome: the gate model proved for any length. Evidence:
  `make verus` reports zero errors with no trusted bodies. Conformance: ledger
  records "model proof; correspondence sampled". Recovery: close pull request
  C; A and B are unaffected. Remaining: none in this plan.

## Concrete steps

All commands run from the repository root. Gates run one at a time, in this
order, each through `tee` with `pipefail` so that a failure is not hidden.
Prefer delegating a full gate run to the designated gate-runner.

```bash
set -o pipefail
B=$(git branch --show-current)
make check-fmt 2>&1 | tee "/tmp/check-fmt-youxia-$B.out"
make lint 2>&1 | tee "/tmp/lint-youxia-$B.out"
make typecheck 2>&1 | tee "/tmp/typecheck-youxia-$B.out"
make test 2>&1 | tee "/tmp/test-youxia-$B.out"
make test-ui 2>&1 | tee "/tmp/test-ui-youxia-$B.out"
make test-tooling 2>&1 | tee "/tmp/test-tooling-youxia-$B.out"
make test-scripts 2>&1 | tee "/tmp/test-scripts-youxia-$B.out"
make test-workflow-contracts 2>&1 | tee "/tmp/contracts-youxia-$B.out"
make markdownlint 2>&1 | tee "/tmp/markdownlint-youxia-$B.out"
make nixie 2>&1 | tee "/tmp/nixie-youxia-$B.out"
```

Rust builds queue for a shared compile slot on this host. A line such as
`[build-limits] CRATE: waiting for a compile slot` means the build is queued,
not hung. Do not kill, retry or duplicate it.

`EP-M0`, owner-run. These print keys, kinds and counts only. Do not paste
anything else back.

```bash
(
set -o pipefail
umask 077
D="${XDG_STATE_HOME:-$HOME/.local/state}/youxia-probe-$$"
mkdir -m 700 "$D"
cleanup() { rm -rf -- "$D"; }
trap 'cleanup' EXIT
trap 'cleanup; exit 130' INT
trap 'cleanup; exit 143' TERM
CAP=262144
probe() {
  local name=$1
  shift
  set +e
  timeout --kill-after=5s 20s "$@" 2>/dev/null | head -c "$CAP" > "$D/$name"
  local -a status=("${PIPESTATUS[@]}")
  printf '%s %s\n' "${status[0]}" "${status[1]}" > "$D/$name.status"
  set -e
}
probe version lody --version
for c in "workspace list" "session list" "session show" "session observe" "machine list"; do
  name="help-${c// /-}"
  probe "$name" lody $c --help
  printf 'help %s --json count: ' "$c"
  grep -c -- '--json' "$D/$name" || true
done
probe workspaces lody workspace list --json
probe sessions lody session list --workspace <selector> --all --limit 500 --json
probe show lody session show <session-id> --workspace <selector> --json
probe doctor lody doctor --sync-log --json
probe daemon-status lody daemon status
python3 -I - "$D" <<'PY'
import json
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
CAP = 262144


def complete(name):
    try:
        codes = (root / f"{name}.status").read_text().split()
        return codes == ["0", "0"] and (root / name).stat().st_size < CAP
    except OSError:
        return False


def load_json(name):
    if not complete(name):
        return None
    try:
        return json.loads((root / name).read_text())
    except (OSError, ValueError):
        return None


def load_text(name):
    if not complete(name):
        return None
    try:
        return (root / name).read_text(errors="replace")
    except OSError:
        return None


def keys(obj):
    return sorted(obj) if isinstance(obj, dict) else []


def first_keys(rows):
    if not isinstance(rows, list):
        return "unknown"
    return keys(rows[0]) if rows else []


def counts(rows, field):
    if not isinstance(rows, list):
        return "unknown"
    values = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        value = row.get(field)
        values.append(value if isinstance(value, str) else "unknown")
    if not values or all(value == "unknown" for value in values):
        return "unknown"
    return {value: values.count(value) for value in sorted(set(values))}


def has_key(obj, needle):
    if isinstance(obj, dict):
        return any(needle in str(k).lower() or has_key(v, needle)
                   for k, v in obj.items())
    if isinstance(obj, list):
        return any(has_key(item, needle) for item in obj)
    return False


def has_text(text, *needles):
    lowered = text.lower()
    return any(needle in lowered for needle in needles)


def exposure(obj, *needles):
    if obj is None:
        return "unknown"
    return any(has_key(obj, needle) for needle in needles)


def section_keys(parent, field):
    if not isinstance(parent, dict):
        return "unknown"
    value = parent.get(field)
    return sorted(value) if isinstance(value, dict) else "unknown"


def section_value(parent, field):
    if not isinstance(parent, dict):
        return "unknown"
    value = parent.get(field)
    return value if isinstance(value, str) else "unknown"


version = load_text("version")
print("version", version.strip() if version else "unknown")

workspaces_doc = load_json("workspaces")
workspaces = (workspaces_doc.get("workspaces")
              if isinstance(workspaces_doc, dict) else None)
print("workspace_count", len(workspaces) if isinstance(workspaces, list) else "unknown")
print("workspace_keys", first_keys(workspaces))
print("protection_counts", counts(workspaces, "contentMode"))

sessions_doc = load_json("sessions")
sessions = (sessions_doc.get("sessions")
            if isinstance(sessions_doc, dict) else None)
session_limit = 500
print("session_count", len(sessions) if isinstance(sessions, list) else "unknown")
print("session_keys", first_keys(sessions))
if not isinstance(sessions, list):
    print("backend_counts", "unknown")
    print("backend_counts_note", "unknown")
elif len(sessions) >= session_limit:
    print("backend_counts", "incomplete")
    print("backend_counts_note", "incomplete")
    print("backend_counts_detail",
          f"at least {session_limit} sessions may exist; limit reached")
else:
    print("backend_counts", counts(sessions, "historyBackend"))
    print("backend_counts_note", "complete")

show = load_json("show")
print("show_workspace_keys", section_keys(show, "workspace"))
print("named_workspace_protection",
      section_value(show.get("workspace") if isinstance(show, dict) else None,
                    "contentMode"))
print("named_workspace_backend",
      section_value(show.get("session") if isinstance(show, dict) else None,
                    "historyBackend"))
print("show_keys", sorted(show) if isinstance(show, dict) else "unknown")
print("show_exposes_server_version",
      exposure(show, "serverversion", "server_version"))
doctor = load_json("doctor")
print("doctor_exposes_server_version",
      exposure(doctor, "serverversion", "server_version"))
status = load_text("daemon-status")
if status is None:
    print("daemon_status_encrypted_lines", "unknown")
    print("daemon_status_exposes_server_version", "unknown")
else:
    print("daemon_status_encrypted_lines",
          sum(1 for line in status.splitlines()
              if line.strip().startswith("Encrypted:")))
    print("daemon_status_exposes_server_version",
          has_text(status, "server version", "serverversion"))
PY
store_status=0
find "${LODY_DATA_DIR:-$HOME/.lody}/loro-repo" -type f \
  > "$D/store-files" 2>/dev/null || store_status=$?
python3 -I - "$D/store-files" "$store_status" <<'PY'
import pathlib
import sys
from collections import Counter

limit = 100000
known_extensions = {
    "bin", "csv", "db", "flat", "gz", "json", "jsonl", "lock", "log", "lz4",
    "md", "raw", "snap", "sqlite", "sqlite3", "toml", "txt", "yaml", "yml",
    "zst",
}
counts = Counter()
try:
    lines = pathlib.Path(sys.argv[1]).read_text(errors="replace").splitlines()
except OSError:
    lines = []
status = sys.argv[2] if len(sys.argv) > 2 else "1"
if status != "0":
    print("store_files_status", "unknown")
    print("extension_counts", "unknown")
elif len(lines) >= limit:
    print("store_files_status", "incomplete")
    print("extension_counts", "incomplete")
else:
    print("store_files_status", "complete")
    for line in lines:
        name = pathlib.PurePosixPath(line).name
        suffix = pathlib.PurePosixPath(name).suffix
        ext = suffix[1:] if suffix.startswith(".") else ""
        if not ext:
            counts["(none)"] += 1
        elif ext in known_extensions:
            counts[ext] += 1
        else:
            counts["(other)"] += 1
    for key, count in sorted(counts.items()):
        print("extension_count", key, count)
PY
rm -rf "$D"
)
```

Expected: a version line; five counts of 0 or 1; workspace, session and show
key names; `protection_counts` and `backend_counts`, or `unknown` when the
field is not exposed; `backend_counts_note` reporting `complete`, `incomplete`
at the 500-session sample limit (the distribution is then never reported as
complete, and `backend_counts_detail` explains the limit), or `unknown` when
the session probe fails or returns invalid JSON; the named workspace's
protection and backend, or `unknown`; server-version exposure as `True`,
`False`, or `unknown`; the number of `Encrypted:` lines, or `unknown`;
`store_files_status` reporting `complete`, `incomplete` if the store listing
reaches 100,000 files, or `unknown` if the listing fails, with
`extension_counts` set to `incomplete` or `unknown` in those cases; and
otherwise a count per file extension from a fixed set of known non-identifying
labels, or `(none)`/`(other)`, derived from each basename only. A probe that
times out, hits the byte cap, exits non-zero or returns invalid JSON reports
`unknown` from every field derived from it, never `False`. The probe runs in a
subshell whose `EXIT` trap removes the directory, and its `INT` and `TERM`
traps remove the directory and exit 130 or 143 so later commands do not run.
Report only that summary, never the raw JSON. For the side-effect table, the
owner creates a marker file, runs one candidate command, and counts the entries
under the data directory that are newer than the marker.

`EP-M1` focused commands:

```plaintext
Red:      cargo nextest run --test compat_profile
          -> scenarios 2 to 7 fail: expected a finding, found none
Green:    cargo nextest run --test compat_profile
          -> all pass, including 11 scenarios and the 9,216-row table
Refactor: the ordinary gates above -> all exit 0
```

`EP-M2` focused commands:

```plaintext
Red:      make test-scripts
          -> collection error: no module named compat_fixtures
Green:    make test-scripts -> all pass
```

`EP-M3`, owner-run. `<Q>`, `<P>` and `<E>` are the quarantine, projected and
export directories; the agent is not told them.

```bash
umask 077
mkdir -m 700 <P>
uv run --script scripts/compat_fixtures.py capture --out <Q>
uv run --script scripts/compat_fixtures.py summarize <Q> --out <P>
uv run --script scripts/compat_fixtures.py project --workspace <selector> <Q> --out <P>
uv run --script scripts/compat_fixtures.py describe <store file> --out <P>
uv run --script scripts/compat_fixtures.py scan --terms <private terms file> <P>
uv run --script scripts/compat_fixtures.py seal --profile lody-cli-0.122.0 <P> --out <E>
cp -r <E>/. tests/fixtures/compat/lody-cli-0.122.0/
rm -rf <Q> <P> <E>
```

Expected: `scan` on `<P>` prints `0 findings` and exits 0; `seal` exports only
files from `<P>` and prints one line per exported file. Then, agent-run:

```plaintext
uv run --script scripts/compat_fixtures.py verify -> 0 findings
CARGO_NET_OFFLINE=true make test                  -> all pass
```

`EP-M5` additions and focused commands. The Makefile variables are:

```makefile
PROVER_TOOLS_SOURCE ?= git+https://github.com/leynos/rust-prover-tools@<40-hex commit>
PROVER_TOOLS ?= $(UV_GATE) tool --python 3.14 --from '$(PROVER_TOOLS_SOURCE)' -- prover-tools
```

The lint table entry is:

```toml
[lints.rust]
unexpected_cfgs = { level = "warn", check-cfg = ["cfg(kani)"] }
```

```plaintext
Red:      python3 -m unittest discover -s tests/tooling -p 'test_prover_targets.py' -v
          -> fails: No rule to make target 'kani-check'
Green:    the same command -> OK
Proof:    make install-kani && make kani-check && make kani
          -> each named harness: VERIFICATION:- SUCCESSFUL; covers SATISFIED
```

`EP-M6` focused commands:

```plaintext
Before:   make verus -> No rule to make target 'verus'
After:    make install-verus && make verus
          -> verification results:: N verified, 0 errors
```

Commit after each coherent change. Push after each commit over SSH, except
fixture commits, which wait for the owner's approval. End each checkpoint
commit message body with the line `[skip ci]`; omit it from the commit that
completes a milestone, after the full local gates pass.

## Validation and acceptance

Pull request A is accepted, and roadmap 1.1.1 ticked, when all of the following
are observable.

- `make test` fails when a row in `tests/fixtures/compat/profile.toml` is
  edited to claim `observed` with an empty `fixtures` list, and passes when the
  edit is reverted. The diagnostic names the row and the rule.
- `make test` fails when an `inspected-source` row's link is changed from a
  commit permalink to a branch link.
- `make test` fails when one byte of a committed fixture is changed.
- `docs/compatibility-profile.md` shows at least one row for each of the
  eight dimensions, each with an evidence class and slice, and its table matches
  `profile.toml`.
- Every `assumed` or `unknown` row names a roadmap task.
- The floor fixtures of `EP-M3` are committed, each with client version,
  source commit, capture date, normalized capture command, projection record,
  digest, length, licence, reason and attestation.
- The Flock and Loro stores have private descriptors, and the rows they
  ground read "observed (private fixture)".
- `make test-tooling` and `make test-scripts` pass, including the tripwire scan
  of the branch, the refusal of mutating commands, projected-only sealing and
  the shutdown acceptance cases.
- A child that ignores `SIGTERM` is escalated to `SIGKILL` and reaped within
  the reserve; a simulated reap exceeding the deadline reports
  `shutdown_timeout` and an unreaped child.
- No raw file under `<Q>` is scanned, sealed or exported; `seal` refuses any
  input outside `<P>`.
- The ten ordinary gates exit 0.

Pull request B is accepted when `make kani-check` and `make kani` pass with
every named harness successful and every required cover satisfied, the contract
tests pass, and each harness has a recorded rejecting mutation. Pull request C
is accepted when `make verus` reports zero errors with no trusted bodies and
the ledger entry is in place.

Quality criteria:

- Tests: `rstest` tables, `rstest-bdd` scenarios, `googletest` and
  `pretty_assertions` assertions, `insta` snapshots, `proptest` properties,
  Python `unittest` cases under `tests/tooling/` and `pytest` cases under
  `scripts/tests/`, all passing.
- Verification: as assigned in `Methods per obligation`.
- Lint and typecheck: `make lint` and `make typecheck` exit 0 with no new
  lint expectation.
- Performance: no threshold; the gate reads a few small files.
- Security: no tripwire finding; no raw file exported; no binary committed;
  owner approval recorded for each fixture push.

Human-only and host-only checks, kept apart from repository gates: the `EP-M0`
probe; acceptance of the side-effect table, command allowlist, field and key
allowlists, and shutdown reserve and unreaped-child trade-off (decision 4); the
capture, projection and sealing run; review of the export directory; deletion of
`<Q>`, `<P>` and `<E>`; push approval; and acceptance of the ADR (decision 11).

## Owner decisions and actions

Only the owner can decide or run the following. Decisions 1, 2, 5, 6, 9 and 10
gate implementation. Action 3 and the agent-run Kani smoke probe may run before
approval. Decision 4 gates `EP-M2` and every capture command, after `EP-M0`.
Decision 11 gates completion of pull request A, after `EP-M4` drafts ADR 0002.
Each item carries an explicit label because Markdown ordered lists renumber
their markers.

### Pre-probe decisions and plan approval (before implementation)

- **Decision 1.** Confirm D4 and D16: no captured binary is committed; the
  floor is text fixtures plus private descriptors; committed Flock and Loro
  samples come from the upstream implementation in 1.1.4. Consequence to
  accept: task 1.1.2 will not find Flock bytes in this repository. The
  alternative, a throwaway account on a throwaway host, needs a separate plan.
- **Decision 2.** Approve this plan, including the thirteen development
  dependencies, the new library module, and delivery as three stacked pull
  requests.
- **Decision 5.** Confirm that Lody's terms of service permit publishing
  projected command output, and choose the licence statement for committed
  fixtures. Recommendation: the repository's ISC licence, with attribution that
  the output was produced by Apache-2.0 upstream software.
- **Decision 6.** Keep the private term list in a mode 0600 file outside any
  worktree or synchronized directory.
- **Decision 9.** Confirm or overrule D5 (no TLS interception), D7 (capture
  tool follows `docs/scripting-standards.md` with a `scripts/tests/` pytest
  suite), and D8 (whether pull request C, the Verus proof, proceeds).
- **Decision 10.** State how long private captures are retained, for the
  descriptors' retention statements.

### `EP-M0` action (may run before approval)

- **Action 3.** Name the workspace Ishiban needs, and run the `EP-M0` probe,
  reporting keys, kinds and counts only, with explicit `unknown` where a field
  is not exposed. Expected result: the facts listed under `EP-M0`.

### Before `EP-M2` and any capture command (after `EP-M0` outputs)

- **Decision 4.** Accept the side-effect table, the command allowlist, the
  per-fixture field and object-key allowlists, and the bounded shutdown policy:
  the 5 s shutdown reserve (`SIGTERM` at `deadline - 5 s`, `cancel_grace` 2 s,
  `SIGKILL` at `deadline - 3 s`, reaping and group settlement inside the
  reserve), and the trade-off that a child unreaped at the deadline is reported
  as `shutdown_timeout` with cleanup handed to the owner.

### During `EP-M3`

- **Action 7.** Run capture into `<Q>`, summarize, project and describe into
  `<P>`, scan and seal `<P>` only; review the export directory `<E>`; copy it
  into the worktree; delete `<Q>`, `<P>` and `<E>`. Expected result:
  `0 findings`.
- **Action 8.** Review each fixture commit and approve its push in writing.
  Enable secret scanning and push protection on the repository beforehand.

### Before pull request A completes (after `EP-M4` drafts ADR 0002)

- **Decision 11.** Accept or amend ADR 0002. Expected result: ADR status
  Accepted, roadmap 1.1.1 ticked, and pull request A complete.

## Out of scope

- Qualifying murder against the Flock format (1.1.2) or reading the catalogue
  natively (1.1.3). Nothing here decodes Flock or Loro bytes.
- The Loro and protocol differential corpus, and every committed binary
  fixture (1.1.4).
- Creating the Cargo workspace or reviewing the production dependency graph
  (1.2.1).
- Choosing the supported profile or migration authority (1.3.4).
- Any authentication, Streams, presence or Convex adapter (phase 2), and the
  captured bootstrap, live, retry and producer tests of RFC 0001 §12.2.
- TLS interception, a second authenticated identity, a disposable workspace,
  and any intended upstream mutation.
- Agent hosting, `arun`, Magitek, fleet rollout, and any claim about turn
  restoration.
- Encrypted workspaces and Roost history beyond counting them.
- Automatic detection of future Lody upgrades.
- Reconciling `docs/contracts/storage.sql` with the session schema.
- Hypothesis for the tooling tests (issue #8).

## Idempotence and recovery

Every gate and focused command can be rerun. `capture` writes to a fresh
timestamped quarantine directory `<Q>` and never overwrites. `project`,
`summarize` and `describe` write to the projected directory `<P>` and refuse to
overwrite existing projected files; `scan` and `seal` read only `<P>`; `seal`
writes to `<E>`. Installing provers is idempotent and confined to `.verus/`,
the Cargo home and the uv cache.

To abandon the work, close the pull requests and delete the branches. To back
out one milestone, revert its commits. Do not rewrite shared history without
the owner's authorization.

If private data is pushed, treat it as disclosed and stop all other work. The
owner then, in order: revokes or rotates anything exposed; closes the pull
request and deletes the branch; authorizes a history rewrite; asks GitHub
Support to purge dangling commits, pull-request refs and cached views; and
sends deletion requests to any third-party review service that ingested the
branch.

## Artefacts and notes

Reconnaissance, 2026-12-17, base `30ab7c3`; public facts only:

```plaintext
deployed CLI            0.122.0  (lody --version)
deployed tag            lody-cli-v0.122.0 -> 17b1ca1703011460d5b1571dfe3c0bd1b9ff0ec4
RFC 0001 baseline       0.104.0 at d3179e1f7538b61d0a6acc6be0a324281be4e3c0
design baseline         61bd9701a5ed… (docs/youxia-design.md §2.1)
loro-crdt               1.21.1   (RFC: 1.17.0)
streams-client          0.17.2   (RFC: 0.12.2)
streams-crdt            0.26.2   (RFC: 0.20.0)
flock-wasm              ^0.5.0   (RFC: unresolved)
roost                   0.4.0
crates.io loro          1.21.1
crates.io loro-streams-client  0.1.0 (only version)
```

Candidate development dependency versions on crates.io on the same date, to be
confirmed when added: `rstest` 0.29.1, `rstest-bdd` 0.6.0, `rstest-bdd-macros`
0.6.0, `googletest` 0.14.4, `pretty_assertions` 1.4.1, `insta` 1.49.0,
`proptest` 1.12.0, `serde` 1.0.230, `toml` 1.2.3, `sha2` 0.11.3, `camino` 1.2.6,
`cap-std` 4.0.3, and the current `thiserror`.

The `EP-M0` tables, red and green evidence, Kani and Verus result lines, and
negative-control transcripts are added here as each milestone completes. Raw
probe or capture output is never pasted here.

## Interfaces and dependencies

### The evidence kernel

`src/compat_evidence/` is owned by the `youxia` library crate and has no
dependencies. Reuse policy: it is the only place that decides whether a
compatibility claim is admissible. Its permitted caller today is the
`compat_profile` integration test target; later fixture consumers must call it
rather than re-derive the rules. It performs no input or output and knows
nothing about TOML, paths or digests. Task 1.2.1 may relocate it.

```rust
/// How a compatibility claim is known.
pub enum EvidenceClass {
    Observed,
    InspectedArtefact,
    InspectedSource,
    Documented,
    Assumed,
    Unknown,
}

/// What the deployed service or client exhibits.
pub enum Verdict { Exhibited, Partial, Absent, Undetermined }

/// The dimensions roadmap task 1.1.1 requires.
pub enum Dimension {
    ClientVersion,
    ServerVersion,
    ContentMode,
    HistoryBackend,
    FlockFormat,
    StreamsCapabilities,
    TokenEndpoints,
    PresenceProtocol,
}

impl Dimension {
    /// Every required dimension, in documentation order.
    pub const ALL: [Self; 8];
}

/// A set of dimensions, one bit each.
pub struct DimensionSet(u8);

/// How a row's fixture citations resolve in its profile's manifest.
pub enum CitationState { Uncited, Committed, PrivateOnly, Dangling }

/// Whether a row names upstream source, and whether it is commit-pinned.
pub enum SourceState { None, Unpinned, Pinned }

/// The facts about one matrix row that the row rule needs.
pub struct RowFacts {
    pub dimension: Dimension,
    pub class: EvidenceClass,
    pub verdict: Verdict,
    pub citations: CitationState,
    pub sources: SourceState,
    pub has_rationale: bool,
    pub has_resolving_task: bool,
}

/// One way a row can be inadmissible.
pub enum RowDefect {
    DanglingCitation,
    ObservedWithoutFixture,
    ArtefactWithoutFixture,
    SourceNotPinned,
    DocumentedWithoutSource,
    UnknownWithDeterminedVerdict,
    MissingRationale,
    MissingResolvingTask,
}

impl RowDefect {
    /// Every defect, in reporting order.
    pub const ALL: [Self; 8];
}

/// Returns whether `facts` has the given defect.
#[must_use]
pub const fn has_defect(facts: RowFacts, defect: RowDefect) -> bool;

/// Returns whether the row must be shown as a private-fixture observation.
#[must_use]
pub const fn is_private_observation(facts: RowFacts) -> bool;

/// One defect found in one row.
pub struct RowFinding { pub row: usize, pub defect: RowDefect }

/// The outcome of assessing a whole matrix.
pub struct GateReport { /* findings; missing dimensions */ }

impl GateReport {
    #[must_use]
    pub const fn is_accepted(&self) -> bool;
    #[must_use]
    pub fn findings(&self) -> &[RowFinding];
    #[must_use]
    pub const fn missing(&self) -> DimensionSet;
}

/// Assesses every row and the coverage of all eight dimensions.
#[must_use]
pub fn assess(rows: &[RowFacts]) -> GateReport;
```

The small types derive `Clone`, `Copy`, `Debug`, `PartialEq` and `Eq`.
`RowFacts` is passed by value. The kernel never panics.

### Test-side adapters

`tests/compat_profile/load.rs` exposes a `load_profile` function that takes a
`cap_std::fs_utf8::Dir` root and returns a loaded profile or a `LoadError`.
`LoadError` is a `thiserror` enum that preserves parse and input/output errors
with the offending path, and has variants for each uniqueness failure.
`Violation` unifies kernel findings with manifest findings (`OrphanFile`,
`DanglingEntry`, `MissingProvenanceField`, `DigestMismatch`, `LengthMismatch`,
`ProfileMismatch`, `PrivateDescriptorHasDigest`) for rendering. These helpers
are private to the integration test target.

### File formats

`tests/fixtures/compat/profile.toml` holds a schema number, a `[profile]` table
(identifier, client version, source tag and commit, capture date), and
`[[row]]` tables with `id`, `dimension`, `slice`, `claim`, `evidence`,
`verdict`, `fixtures`, `sources`, `rationale`, `resolves_by` and `drift`.

`tests/fixtures/compat/<profile-id>/manifest.toml` holds a schema number and
`[[fixture]]` tables. Every entry has `id`, `committed`, `format`, `vantage`
(`client-output`, `client-artefact`, `client-cache` or `client-log`),
`captured_on` (a date), `capture_command` (a normalized template from the
allowlist with placeholders, never a real path or identifier), `client_version`,
`source_commit`, `reason`, `licence` and `sign_off` (the word "owner" and a
date). A committed entry adds `path`, `sha256`, `bytes` and a
`[fixture.projection]` table (`allowlist_version`, `placeholders`,
`scan_rules_version`). A private descriptor adds `codec`, `size_class` and
`retention`, and must not carry `path`, `sha256` or `bytes`.

### The capture tool

`scripts/compat_fixtures.py` is a PEP 723 uv script (`cyclopts>=2.9`,
`cuprum==0.2.0b2`; Python 3.14) with a Cyclopts command tree and `pathlib.Path`
and `shutil` for file operations. It exposes pure functions that the
`scripts/tests/` pytest suite imports: `project` (document and field/key
allowlists to projected document, typed placeholders and placeholder counts),
`scan_bytes` (data, terms and rules to findings), `is_allowed` (argument vector
to boolean), `describe` (leading bytes and size to descriptor),
`parse_shutdown` (timeout, `cancel_grace` and deadline to reserved shutdown
timings) and `manifest_stanza` (entry to text). Process execution goes through
cuprum with an explicit `Program` catalogue, an explicit environment mapping
(`EnvMode.REPLACE`), an owned process group, an absolute deadline, a shutdown
reserve, `cancel_grace` and a byte cap; it reports `shutdown_timeout` with the
child's process group when reaping has not completed by the deadline, and never
claims a hard return with synchronous reaping. `project`, `summarize` and
`describe` write to `<P>`; `scan` and `seal` refuse paths outside `<P>`.

The Makefile gains `test-scripts`, running the `scripts/tests/` suite through
`$(UV_GATE) tool` with pinned `pytest` and plugins; it joins `make all` and CI
after `setup-uv`, and `docs/developers-guide.md` records the suite beside
`test-tooling`.

### Dependencies

Development dependencies only, with caret requirements at the versions current
when added: `rstest`, `rstest-bdd`, `rstest-bdd-macros`, `googletest`,
`pretty_assertions`, `insta`, `proptest`, `serde` (with `derive`), `toml`,
`sha2`, `camino`, `cap-std` and `thiserror`. The owner's request authorizes
`rstest`, `rstest-bdd`, `googletest`, `pretty_assertions`, `insta` and
`proptest`; approving this plan authorizes the remaining seven. No normal
dependency is added.

External tools: `prover-tools` from `leynos/rust-prover-tools` at a pinned
commit, run through `$(UV_GATE)` with Python 3.14; Kani 0.67.0; Verus
`0.2026.10.04.426d8b0`; and the host `zstd` and `gzip` executables.

## Revision note

- 2026-12-17: initial draft. Reconciled the task against the tree at
  `30ab7c3`: task 1.1.1 is unchecked and has no prior work; its dependants
  1.1.2, 1.1.3, 1.1.4 and 1.2.1 remain blocked on it. Incorporated the owner's
  instruction to use `leynos/rust-prover-tools`, modelled on netsuke and
  chutoro.
- 2026-12-17: applied the expert review (D12 to D18). The row rule now
  constrains every evidence class; the kernel API changed to enumerable types;
  captured binaries are no longer committed; text fixtures use allowlist
  projection; the owner stages fixtures and approves each push; delivery became
  three stacked pull requests with the roadmap tick at `EP-M4`; milestones were
  renumbered so that Kani is `EP-M5` and Verus `EP-M6`. All implementation work
  remains.
- 2026-12-23: applied review feedback (D19): bounded capture shutdown with a
  grace period, `SIGKILL` escalation and process reaping charged to the command
  deadline.
- 2026-12-23: applied the second review round. Owner decisions are sequenced by
  phase: pre-probe decisions and approval, the `EP-M0` action, decision 4
  before capture, and decision 11 before pull request A completes. The capture
  tool now follows `docs/scripting-standards.md` (PEP 723, Cyclopts, cuprum,
  pytest under `scripts/tests/`, `make test-scripts`) rather than the earlier
  standard-library design (D7). `INV-PROJECT` covers object keys as well as
  values (D14). Raw output stays in quarantine `<Q>`; `project`, `summarize` and
  `describe` write to a separate projected directory `<P>`, and `scan` and
  `seal` read only `<P>`. `EP-M0` adds bounded probes for protection counts,
  history-backend counts, the named workspace's protection and backend, and
  server-version exposure, recording `unknown` when unavailable. Bounded
  shutdown specifies the 5 s reserve, `SIGTERM`/`SIGKILL` timings, unreaped
  child reporting, cleanup responsibility and acceptance tests (D19).
- 2026-12-23: follow-up review response. The `EP-M0` probes now cap each
  command at 20 s (kill-after 5 s) and 256 KiB, and any timeout, cap hit,
  non-zero exit or invalid JSON yields `unknown` rather than `False`. Owner
  decisions and actions use explicit labels instead of ordered-list markers so
  decision references remain unambiguous.
- 2026-12-25: third review round on `EP-M0`. The probe runs in a subshell whose
  `INT` and `TERM` traps clean up and exit, so an interrupt cannot continue to
  later commands. `backend_counts_note` stays `complete`, `incomplete` or
  `unknown`, with the limit explanation moved to `backend_counts_detail`. The
  store listing captures `find`'s status instead of piping through `head` with
  `|| true`, and reports `store_files_status` and `extension_counts` as
  `complete`, `incomplete` or `unknown`.
