# 1.1.1 Record the deployed compatibility profile and capture fixtures

This ExecPlan (execution plan) is a living document. The sections `Constraints`,
`Tolerances`, `Risks`, `Progress`, `Surprises & discoveries`, `Decision log`,
`Outcomes & retrospective`, `Conformance basis`, and `Verification plan` must
be kept up to date as work proceeds.

Status: DRAFT (design review applied; awaiting owner approval)

Branch: `1-1-1-record-deployed-compatibility-profile-and-fixtures`

Roadmap item: `1.1.1` in `docs/roadmap.md`.

No implementation may begin until the owner approves this plan. The roadmap
checkbox stays unchecked until `EP-M6` records the accepted evidence.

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
   it, and the fixture or source reference that supports it. A row that rests
   on an undocumented assumption says so and names the roadmap task that will
   resolve it.
2. Run `make test` and have the build fail if the matrix claims an observation
   without a resolvable fixture, if a fixture lacks provenance, if a fixture's
   bytes differ from its recorded digest, or if a required dimension is absent.
3. Load sanitized, version-pinned fixtures from `tests/fixtures/compat/` in
   later tasks (1.1.2, 1.1.3 and 1.1.4) without touching a live service.

A small example shows the intended behaviour. Suppose a contributor edits the
matrix to claim that long-poll reads are observed, without adding a fixture:

```toml
[[row]]
id = "streams.live-long-poll"
dimension = "streams-capabilities"
claim = "The deployed Streams service serves live reads by long-poll"
evidence = "observed"
verdict = "supported"
fixtures = []
```

Today nothing happens. After this change `make test` fails with a diagnostic
naming the row and the rule:

```plaintext
row streams.live-long-poll: observed-without-fixture
  an observed claim must cite at least one fixture that resolves in the manifest
```

This plan closes the "Actual deployed profile" gate in RFC 0001 §12.2 to the
extent that evidence can be gathered without mutating the deployed service. It
does not qualify murder (1.1.2), integrate a catalogue reader (1.1.3), build
the differential corpus (1.1.4), or choose the supported profile (1.3.4).

## Constraints

- Implementation begins only after the owner approves this plan.
- Capture is read-only against the deployed service. It must not create
  streams, publish presence, mark messages read, create, rename, archive, or
  delete sessions, change the default workspace, log in or out, or upgrade,
  stop, start, or restart the Lody daemon. RFC 0001 §1.1 and
  `docs/youxia-design.md` §8.2 govern this.
- The agent must not modify the configuration of `lody-daemon.service`, manage
  the service, or signal its processes. The agent must not read
  `~/.lody/credentials.json` or print any credential value.
- `leynos/youxia` is a public repository. No committed file may contain a
  credential, token, account subject, e-mail address, personal name, hostname,
  filesystem path under a home directory, or real conversation content.
- Binary fixtures are never rewritten to remove sensitive content. A binary
  that cannot be shown clean is not committed; only its descriptor is.
- The production binaries gain no new dependency. The evidence kernel in
  `src/compat_evidence/` uses only `core`, `alloc` and `std`. Every new crate
  is a development dependency.
- No JavaScript, WebAssembly or TypeScript runtime enters the production path
  (roadmap phase 1 idea; RFC 0001 §12.1 "Production fallback").
- `unsafe` stays forbidden. No lint is silenced except by an item-scoped
  `#[expect(lint, reason = "...")]` as a last resort.
- No code file exceeds 400 lines (`AGENTS.md`, "Keep file size manageable").
- Every `assert!`, `assert_eq!` and `assert_ne!` carries a diagnostic message.
- Tests inject their environment. No production or test-support code calls
  `std::env::var` or its relatives; `clippy.toml` already disallows them.
- File access in Rust uses `cap_std::fs_utf8` and `camino`, not `std::fs` and
  `std::path`.
- All dependency requirements use caret syntax.
- Formal proofs contain no `assume`, `admit`, `external_body`, or other trusted
  shortcut. An unproved lemma stays in this plan as a statement; it does not
  enter the tree as a trusted body.
- Kani and Verus run through `leynos/rust-prover-tools` only. No recipe embeds
  `cargo install`, `cargo kani setup`, `curl`, `unzip`, `sha256sum` or
  `rustup toolchain install`. No shell wrapper is added under `scripts/`.
- `make kani`, `make kani-full` and `make verus` stay out of `make all`,
  `make test` and `make lint`.
- Completed ExecPlans under `docs/execplans/` are historical and must not be
  edited. RFC 0001's original baseline citations are preserved (RFC 0001 §14).
- `typos.toml` is generated and must not be edited by hand.
- `scripts/uv_gate.py` is vendored and must not be edited.

If the objective cannot be met without violating a constraint, stop, record the
conflict in `Decision log`, and escalate.

## Tolerances (exception triggers)

The comparison base is `origin/main` at
`30ab7c3fe7f8cec3a2432a406ac9f0af3e4ca882`. Every limit measures net lines
(additions minus deletions). This ExecPlan file is excluded from every count.
Fixture data under `tests/fixtures/compat/`, insta snapshots under
`tests/snapshots/`, and the generated `Cargo.lock` and `typos.toml` are
excluded from line counts; fixture data has its own byte limits below.

Classification is by path and is whole-file:

- Code: `src/**`, `tests/**/*.rs`, `tests/**/*.py`, `tests/features/**`,
  `verus/**`, `scripts/**`, and `Makefile`.
- Configuration: `Cargo.toml`, `.github/**`, `tools/**`, `.config/**`,
  `typos.local.toml`, `.gitignore`.
- Documentation: `docs/**` except `docs/execplans/**`, plus `README.md`.

Count with:

```bash
BASE=30ab7c3fe7f8cec3a2432a406ac9f0af3e4ca882
PLAN=docs/execplans/1-1-1-record-deployed-compatibility-profile-and-fixtures.md
net() { git diff --numstat "$BASE"...HEAD -- "$@" \
  | awk '{ a += $1; d += $2 } END { print a - d }'; }
net src 'tests/*.rs' 'tests/**/*.rs' 'tests/**/*.py' tests/features verus \
  scripts Makefile
net Cargo.toml .github tools .config typos.local.toml .gitignore
net docs README.md ":(exclude)docs/execplans"
git diff --name-only "$BASE"...HEAD -- . ":(exclude)$PLAN" \
  ":(exclude)tests/fixtures/compat" ":(exclude)tests/snapshots" | wc -l
```

The one comparable plan, `docs/execplans/import-rust-template-repo-checks.md`,
budgeted 24 files, 1,200 code lines, 450 configuration lines and 250 prose
lines. It finished at 40 files, 3,046 code lines, 315 configuration lines and
1,193 prose lines. The limits were never revised; the owner's instruction to
fix and merge was recorded as the approval. The cause was missed scope: tests
and documentation for imported tooling were not estimated. The other two
completed plans carry no budgets. The budgets below therefore come from a
bottom-up estimate of every artefact named in `Plan of work`, including tests,
contract tests and documentation, plus roughly 30% contingency.

- Files: more than 75 changed non-ExecPlan, non-fixture, non-snapshot files.
- Code: more than 4,600 net lines. Estimate: kernel 350, Kani harnesses 200,
  Verus proof 350, Rust test support and tests 1,100, capture tool 500, Python
  tests 600, prover contract tests 300, Makefile 60; total 3,460.
- Configuration: more than 320 net lines. Estimate: `Cargo.toml` 35, workflow
  jobs 150, pin files 25, other 30; total 240.
- Documentation: more than 1,300 net lines. Estimate: profile document 320,
  Architectural Decision Record (ADR) 150, developers' guide 260, verification
  ledger 90, design document 40, repository layout 50, contents 15, users'
  guide 20, RFC pointer 10; total 955.
- Fixture bytes: more than 2 MiB committed in total under
  `tests/fixtures/compat/`, or any single fixture above 512 KiB.
- Interface: any public item outside `youxia::compat_evidence`.
- Dependencies: any crate beyond those listed in `Interfaces and dependencies`,
  or any normal (non-development) dependency.
- Architecture: any need to run a second process against the live daemon's
  data directory, intercept Transport Layer Security (TLS), or call a mutating
  Lody command.
- Profile: `EP-M0` finds that the workspace Ishiban needs is encrypted, or
  needs Roost history for essential coverage. RFC 0001 §2.4 makes that a
  prerequisite decision for the owner.
- Sanitization: any scan hit in a fixture staged for commit. Stop; never
  "fix" the hit by editing a binary.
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

- Risk: a committed fixture leaks private data into a public repository.
  Severity: high. Likelihood: medium. Mitigation: capture only from a
  disposable workspace holding synthetic content; substitute owner-supplied
  private terms in text; scan raw and decompressed bytes at capture time with
  the private term list and in continuous integration (CI) with generic rules;
  require owner sign-off recorded per binary fixture; default to
  descriptor-only when in doubt.
- Risk: capture disturbs the running Lody daemon or its data directory.
  Severity: high. Likelihood: low. Mitigation: a closed allowlist of read-only
  commands; no `lody sync`, no `lody export` without `--offline`; file copies
  only, never in-place reads through SQLite; the owner runs every capture
  command.
- Risk: the deployed profile differs from the profile the design assumes.
  Severity: high. Likelihood: high for versions (already observed), unknown for
  encryption and backend. Mitigation: `EP-M0` records protection and backend
  counts before anything else; the profile tolerance stops work.
- Risk: wire-level facts (Streams capabilities, token endpoints, presence)
  cannot be observed without TLS interception. Severity: medium. Likelihood:
  high. Mitigation: record them as `inspected-source` at the deployed tag or
  `assumed`, each with a resolving task; never promote them to `observed`.
- Risk: the server version is not exposed to clients. Severity: low.
  Likelihood: high. Mitigation: record `unknown` with the probes attempted.
- Risk: Kani's bundled toolchain rejects this crate's pinned nightly,
  `.cargo/config.toml` unstable keys, or mold linker flags. Severity: medium.
  Likelihood: medium. Mitigation: `EP-M2` begins with a one-harness smoke
  probe; netsuke's `KANI_RUSTFLAGS` override is the modelled remedy; a failure
  after three attempts triggers escalation, not a workaround.
- Risk: the Verus model drifts from the Rust kernel. Severity: medium.
  Likelihood: medium. Mitigation: an exhaustive correspondence table for the
  row rule, Kani harnesses on the shipped functions, and a ledger entry that
  states the relation as tested correspondence, not refinement.
- Risk: `mdtablefix` reformats the matrix table and breaks a byte comparison.
  Severity: low. Likelihood: high. Mitigation: compare parsed cell tuples.
- Risk: the profile goes stale when Lody upgrades again. Severity: medium.
  Likelihood: high. Mitigation: the profile is keyed by identifier; recapture
  creates a new profile directory; the developers' guide documents the
  procedure. Automatic drift detection is out of scope.
- Risk: budgets are exceeded as they were in the one comparable plan.
  Severity: medium. Likelihood: medium. Mitigation: bottom-up estimates that
  include tests and prose; milestones are separable pull requests if the owner
  prefers a stack.

## Progress

- [x] (2026-12-17 17:11Z) Confirmed branch, base and absence of a remote
  branch; renamed the session branch; loaded the `codegraph-mcp`, `kani`,
  `rust-router`, `verus`, `execplans` and `firecrawl-mcp` skills.
- [x] (2026-12-17 17:40Z) Reconnaissance by four Wyvern scouts and direct
  reading of RFC 0001 §§1, 2, 5, 6, 8.1, 10, 12 and 14.
- [x] (2026-12-17) Draft written and revised after a community-of-experts
  design review.
- [ ] Plan approved by the owner, with the decisions in
      `Owner decisions and actions` answered.
- [ ] `EP-M0` read-only deployment probe.
- [ ] `EP-M1` evidence kernel, loader, gate and initial honest matrix.
- [ ] `EP-M2` prover tooling on-ramp and Kani harnesses.
- [ ] `EP-M3` Verus proof of the gate model.
- [ ] `EP-M4` capture, sanitization and sealing tool.
- [ ] `EP-M5` owner-run capture and committed fixtures.
- [ ] `EP-M6` documentation, ADR and roadmap closure.

## Surprises & discoveries

- Observation: the deployed client is far ahead of the design baseline.
  Evidence: `lody --version` printed `0.122.0` on 2026-12-17; RFC 0001 pins CLI
  0.104.0 at commit `d3179e1f7538b61d0a6acc6be0a324281be4e3c0`. Impact: every
  library version in RFC 0001 §2.5 must be re-read at the deployed tag.
- Observation: three different Lody revisions are in play. Evidence: RFC 0001
  pins `d3179e1f…`; `docs/youxia-design.md` §2.1 pins `61bd9701a5ed…`; the tag
  `lody-cli-v0.122.0` resolves to `17b1ca1703011460d5b1571dfe3c0bd1b9ff0ec4`.
  Impact: the matrix needs a drift column rather than a single "baseline".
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
  fixtures need a public-repository sanitization bar; source at a tag is
  citable by permalink.
- Observation: this repository has no Rust test framework, no fixture
  directory, no dependencies and no prover tooling. Evidence: `Cargo.toml` has
  an empty `[dependencies]` table; `tests/stub.rs` is the only Rust test; the
  Makefile has no `kani` or `verus` target. Impact: this plan introduces the
  first of each.
- Observation: `docs/contracts/storage.sql` allows
  `backend IN ('loro', 'flock', 'roost')` while
  `docs/contracts/ishiban-session.schema.json` allows `loro`, `roost` and
  `unknown` for `history_backend`. Impact: out of scope here; recorded for task
  1.3.4.
- Observation: neither model repository uses a `tools/rust-prover-tools/REF`
  file. Evidence: netsuke and chutoro pin `PROVER_TOOLS_SOURCE` in their
  Makefiles at `b7e3c3e1b42f74b0b4742367f2972f813f66d69c`. Impact: this plan
  follows the model repositories rather than the skill's on-ramp page (D9).
- Observation: the host Python is 3.12 and `tests/tooling/` is deliberately
  standard-library only. Evidence: `python3 --version`;
  `docs/developers-guide.md`, "Repository check boundaries". Impact: the
  capture tool cannot use Cyclopts or the 3.14 `compression.zstd` module (D7).

## Decision log

- D1. Decision: evidence is classified by a closed set of six classes:
  `observed`, `inspected-artefact`, `inspected-source`, `documented`, `assumed`
  and `unknown`. Rationale: the roadmap requires that the matrix "distinguishes
  observed support from undocumented assumptions". Two classes would hide the
  difference between reading the deployed tag's source and guessing. The
  rejected alternative, a free-text evidence note, cannot be checked.
  Date/Author: 2026-12-17, planning agent.
- D2. Decision: the gate's decision rules live in a dependency-free library
  module, `youxia::compat_evidence`; parsing, hashing and file access live in
  the integration test target. Rationale: Kani must drive shipped code, and a
  pure kernel keeps the production dependency graph empty. Rejected: a
  test-only helper (unprovable by Kani without mirroring) and a separate
  workspace crate (task 1.2.1 owns workspace creation). Date/Author:
  2026-12-17, planning agent.
- D3. Decision: the machine-readable matrix
  `tests/fixtures/compat/profile.toml` is the source of truth; the table in
  `docs/compatibility-profile.md` is checked against it by parsed cell tuples.
  Rationale: one source prevents drift; tuple comparison survives `mdtablefix`.
  Date/Author: 2026-12-17, planning agent.
- D4. Decision: binary fixtures come only from a disposable workspace with
  synthetic content, and are committed only with a clean scan and recorded
  owner sign-off; otherwise the manifest carries a descriptor with
  `committed = false`. Rationale: Conflict-free Replicated Data Type (CRDT)
  snapshots cannot be redacted without a codec that task 1.1.2 has not yet
  qualified. Date/Author: 2026-12-17, planning agent; owner to confirm.
- D5. Decision: no TLS interception in this task. Rationale: it requires a
  second client process with a private certificate authority against the live
  account, which breaches the read-only and single-owner constraints.
  Wire-level rows stay `inspected-source` or `assumed`. Date/Author:
  2026-12-17, planning agent; owner may overrule.
- D6. Decision: sanitization scanning has one implementation, in the Python
  capture tool, run at capture time and again in `make test-tooling`. The Rust
  gate checks structure, provenance and digests only. Rationale: two scanners
  would diverge; the Rust side would need a zstd decoder and a regular
  expression crate for no added assurance. Date/Author: 2026-12-17, planning
  agent.
- D7. Decision: `scripts/compat_fixtures.py` uses only the Python standard
  library, `argparse`, and the `zstd` executable; its tests are `unittest`
  cases under `tests/tooling/`. Rationale: `docs/developers-guide.md` records
  that the tooling harness "takes no third-party dependency" and gates
  Hypothesis on owner approval (issue #8). `docs/scripting-standards.md`
  prefers Cyclopts, cuprum and pytest; the repository-specific rule wins, and
  the deviation is recorded in the developers' guide. Date/Author: 2026-12-17,
  planning agent; owner may overrule.
- D8. Decision: Kani and Verus are both used, on the evidence kernel only.
  Kani checks the shipped functions exhaustively within three rows; Verus
  proves the gate model for matrices of any length. Parsing, digest checking,
  rendering, sanitization and capture orchestration get conventional tests.
  Rationale: see `Formal verification decision`. Date/Author: 2026-12-17,
  planning agent, following the owner's instruction to use
  `leynos/rust-prover-tools` modelled on netsuke and chutoro.
- D9. Decision: prover wiring copies the model repositories: a
  `PROVER_TOOLS_SOURCE` commit pin in the Makefile, `tools/kani/VERSION`,
  `tools/verus/VERSION`, `tools/verus/SHA256SUMS`, proofs under
  `verus/<kernel>/main.rs` (netsuke), and a verification ledger with evidence
  classes (chutoro). Rationale: the owner named both repositories as the model;
  neither uses a REF file. Date/Author: 2026-12-17, planning agent.
- D10. Decision: `tests/stub.rs` is deleted in `EP-M1`. Rationale: the file's
  own documentation says to delete it once real tests exist. Date/Author:
  2026-12-17, planning agent.
- D11. Decision: `Cargo.lock` is committed when the first dependencies land.
  Rationale: RFC 0001 §2.5 requires the tested graph pinned in a lockfile, and
  this is an application crate. Date/Author: 2026-12-17, planning agent.
- D12. Review revision: the design review moved sealing out of the agent's
  hands (the owner seals; the agent only stages), added the quarantine
  directory outside the worktree, added the `committed = false` descriptor
  path, split prover tooling from the Verus proof into separate milestones, and
  replaced a byte comparison of the documentation table with tuple comparison.
  Date/Author: 2026-12-17, review panel and planning agent.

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
`docs/polonius.md`. The new code is not borrow-sensitive: it holds no
get-or-insert accessors and no long-lived references.

Lint policy is strict and applies to tests. `Cargo.toml` denies `unwrap_used`,
`expect_used` (tests are exempt through `clippy.toml`), `indexing_slicing`,
`string_slice`, `missing_assert_message`, `shadow_*`, `print_stdout`,
`missing_docs` and `unsafe_code`. `clippy.toml` caps cognitive complexity at 9,
arguments at 4, and function length at 70 lines.

Python tooling tests live in `tests/tooling/` and use only the standard
library's `unittest`. `make test-tooling` runs
`python3 -m unittest discover -s tests/tooling -v`. Every definition under
`scripts` and `tests` needs a docstring; `make interrogate` enforces 100%.

The gate commands, verified in the Makefile at the base revision, are:

- `make check-fmt`: `cargo fmt --all -- --check` and `mdtablefix --check`.
- `make lint`: `interrogate`, build-tool checks, YAML, Actions and shell
  lints, `cargo doc`, `cargo clippy` and `whitaker`.
- `make typecheck`: `cargo check --all-targets --all-features`.
- `make test`: `cargo nextest run` (or `cargo test`) then workspace doctests.
- `make test-ui`: compile-time contract targets; none exist, so it reports
  nothing to run.
- `make test-tooling`: the Python `unittest` suite.
- `make test-workflow-contracts`: the pinned `cv005-contracts` check.
- `make markdownlint`: `markdownlint-cli2` then `make spelling`.
- `make nixie`: Mermaid diagram validation.
- `make fmt`: applies `cargo fmt` and `mdtablefix`.

There is no `kani`, `verus`, `install-kani` or `install-verus` target today. CI
(`.github/workflows/ci.yml`, job `build-test`) runs on pull requests.

### The design documents

RFC 0001 (`docs/rfcs/rfc-0001-native-rust-cli-and-daemon.md`) states that its
findings "do not establish the currently deployed CLI/server profile" and that
"Implementation must requalify that profile". Its §2.2 lists the independent
protocols; §2.3 makes native Flock a blocking gate; §2.4 sets the first
supported profile as "an authorized, unencrypted workspace with Loro history"
and requires inspecting "its protection and backend distribution" first; §5
defines Streams cursor and durability obligations; §8.1 describes
authentication at the inspected revision; §10.1 calls for "licensed, minimized
fixtures"; §12.2 lists the "Actual deployed profile" gate, whose evidence is
"CLI version, supported cloud endpoints, workspace protection/backend mix".

`docs/youxia-design.md` §1.2 defines a compatibility profile as "Selected
client/service versions, data formats, capabilities, and workflows that
qualification covers". Its §2.1 says "source-level client expectations need
live qualification". Its Table 2 lists compatibility obligations and owners. No
document fixes a location or format for the profile, matrix or fixtures.

Ownership boundaries that this plan must respect: `arun` owns agent pipes and
transport continuity and does not interpret the Agent Client Protocol (ACP);
Magitek supplies bounded ACP inside `youxiad`; murder owns the Flock-compatible
metadata model and codecs; Ishiban is a read-only consumer of resumable
observations. This task records evidence about the upstream service. It
qualifies none of those components, hosts no agent, and gives no evidence about
turn restoration after a daemon is replaced.

### What reconnaissance already established

These facts were gathered on 2026-12-17 with read-only commands. They are
planning evidence, not committed fixtures.

```plaintext
$ lody --version
0.122.0
$ gh api repos/LodyAI/Lody/commits/lody-cli-v0.122.0 --jq .sha
17b1ca1703011460d5b1571dfe3c0bd1b9ff0ec4
$ gh api repos/LodyAI/Lody --jq .license.spdx_id
Apache-2.0
```

The installed `lody` is a shim that sets `LODY_DATA_DIR` and executes
`~/.lody/daemon-managed/service`. The data directory holds a `loro-repo/` cache
with one subdirectory per workspace, compressed daily logs, and credential
files that this plan never reads. `lody session observe` is documented as
observing "without executing or marking messages read".
`lody doctor --sync-log` analyses `sync_trace_v1` logs. `lody sync` writes the
shared local cache and is therefore excluded from capture.

The host has `zstd` and `sqlite3`. It has neither `gitleaks` nor `mitmproxy`.

### Prover tooling in the model repositories

`leynos/rust-prover-tools` provides a `prover-tools` CLI. `kani install` reads
`tools/kani/VERSION`; `kani check-version` compares the running verifier with
that pin; `verus install` reads `tools/verus/VERSION` and
`tools/verus/SHA256SUMS` and unpacks to `.verus/<version>/verus/`; `verus run`
takes repeatable `--proof-file` and `--extra-arg` flags and returns the
verifier's own exit status.

netsuke (inspected at `c238994f`) pins Kani `0.67.0` and Verus
`0.2026.10.04.426d8b0`, with the checksum line
`624018662868563a7bec0dd07be5e4dd0c3d61124b4b55105765884bf2d4d1a0 verus-0.2026.10.04.426d8b0-x86-linux.zip`.
Its Makefile defines
`PROVER_TOOLS_SOURCE ?= git+https://github.com/leynos/rust-prover-tools@b7e3c3e1b42f74b0b4742367f2972f813f66d69c`
and runs
`uv tool run --python 3.14 --from "$(PROVER_TOOLS_SOURCE)" prover-tools`.
Harnesses sit beside the code in a `verification.rs` module gated by
`#[cfg(kani)]`. Proofs live at `verus/<kernel>/main.rs`. A Rust test asserts
that every proof root is named in the proofs workflow. CI installs the tools
with the shared action
`leynos/shared-actions/.github/actions/install-prover-tools`.

chutoro (inspected at `9591451b`) uses the same pin and delegated targets
(`install-kani`, `kani-check`, `kani`, `kani-full`, `install-verus`, `verus`).
A Python contract test replaces `PROVER_TOOLS` with a recording script and
asserts the exact delegated subcommand and that a failing tool fails the
target. Its `docs/formal-verification-ledger.md` records, for each proof, the
production symbol, the model symbol, the representation relation and an
evidence class. Its Verus proofs verify an independent model and say so.

### Signposts

Read these before implementing: `docs/rust-testing-with-rstest-fixtures.md`,
`docs/rstest-bdd-users-guide.md`, `docs/rust-doctest-dry-guide.md`,
`docs/reliable-testing-in-rust-via-dependency-injection.md`,
`docs/lessons-on-daemon-design-and-hot-path-preservation.md`,
`docs/polonius.md`, `docs/scripting-standards.md` and
`docs/documentation-style-guide.md`. Load these skills as the work reaches them:
`rust-router`, `rust-unit-testing`, `rust-types-and-apis`, `rust-errors`,
`proptest`, `kani`, `verus`, `rust-verification`, `arch-decision-records`,
`en-gb-oxendict`, `commit-message` and `pr-creation`. Use `codegraph-mcp` for
structural code questions.

## Conformance basis

Upstream artefacts, all inspected at base revision `30ab7c3`:

- `docs/roadmap.md`, task 1.1.1 and its dependants 1.1.2, 1.1.3, 1.1.4, 1.2.1
  and 1.3.4.
- `docs/rfcs/rfc-0001-native-rust-cli-and-daemon.md`, status Proposed,
  §§2, 5, 8.1, 10.1, 12.2 and 14.
- `docs/youxia-design.md`, §§1.1, 1.2, 2.1, 2.2, 8.2, 10.2 and 12.
- `docs/adrs/adr-0001-linux-supervision-and-agent-transport.md`, status
  Proposed; constrains ownership only.
- `AGENTS.md` and `docs/documentation-style-guide.md` as governing standards.

There is no Terms of Reference document. Requirements derived for this plan:

- `REQ-DIMENSIONS`: the profile records client version, server version,
  content mode, history backend, Flock format, Streams capabilities, token
  endpoints and presence protocol (roadmap 1.1.1).
- `REQ-PROVENANCE`: every fixture carries source and version provenance
  (roadmap 1.1.1 success criterion).
- `REQ-SANITIZED`: committed fixtures are sanitized (roadmap 1.1.1;
  `docs/youxia-design.md` §10.2).
- `REQ-DISTINGUISH`: the matrix distinguishes observed support from
  undocumented assumptions (roadmap 1.1.1 success criterion).
- `REQ-READONLY`: gathering evidence mutates nothing upstream (RFC 0001 §1.1).
- `REQ-NO-HEAD-ASSUMPTION`: source at a revision is not treated as deployment
  (RFC 0001 §12.2, "do not assume source HEAD equals deployment").
- `REQ-PROTECTION-MIX`: workspace protection and backend distribution are
  inspected before the profile is applied (RFC 0001 §2.4).
- `REQ-OFFLINE`: fixtures support offline compilation and contract checks
  (roadmap 1.2.1; RFC 0001 §10.3).

Observed gaps:

- `GAP-NO-PROFILE`: no profile document, matrix or fixture exists.
- `GAP-NO-GATE`: nothing mechanically prevents an unsupported "observed"
  claim.
- `GAP-DRIFT`: the deployed client is 18 minor versions past the baseline.
- `GAP-NO-PROVERS`: no Kani or Verus tooling exists in this repository.

Trace links:

```plaintext
REQ-DIMENSIONS   -> INV-COVERAGE   -> EP-M1 -> compat_profile::gate::every_dimension_is_recorded
REQ-PROVENANCE   -> INV-PROVENANCE -> EP-M1 -> compat_profile::manifest::*
REQ-PROVENANCE   -> INV-DIGEST     -> EP-M1, EP-M5 -> compat_profile::manifest::digests_match
REQ-DISTINGUISH  -> INV-GROUNDED   -> EP-M1 -> tests/features/compat_profile.feature
REQ-DISTINGUISH  -> L-GATE-SOUND   -> EP-M3 -> make verus
REQ-DISTINGUISH  -> INV-ROW-RULE   -> EP-M2 -> make kani
REQ-SANITIZED    -> INV-CLEAN      -> EP-M4, EP-M5 -> tests/tooling/test_compat_fixtures*.py
REQ-READONLY     -> INV-ALLOWLIST  -> EP-M4 -> test_compat_fixtures_capture.py
REQ-NO-HEAD-ASSUMPTION -> D1       -> EP-M1 -> profile.toml evidence classes
REQ-PROTECTION-MIX -> EP-M0        -> Artefacts and notes, then EP-M5 rows
REQ-OFFLINE      -> EP-M5          -> make test with no network
GAP-NO-PROVERS   -> EP-M2          -> make kani-check, contract tests
GAP-DRIFT        -> EP-M6          -> docs/compatibility-profile.md drift table
```

## Verification plan

### Abstract model

The model is independent of file formats and of Rust.

Let
`Class = {observed, inspected-artefact, inspected-source, documented,
assumed, unknown}`.
Let `Verdict = {supported, partial, unsupported, undetermined}`. Let
`Dimension` be the eight required dimensions. A manifest `M` is a finite set of
fixture identifiers, each with a provenance record. A row is a tuple
`(dimension, class, verdict, cites, rationale, resolver)` where `cites` is a
finite list of fixture identifiers, and `rationale` and `resolver` say whether
a justification and a resolving roadmap task are present. A matrix is a finite
sequence of rows of any length.

For a row `r` and manifest `M`, write `resolved(r)` for the number of citations
in `M` and `dangling(r)` for the number not in `M`. The row rule `ok(r)` holds
exactly when all of the following hold:

- `dangling(r) = 0`;
- if `class = observed` then `resolved(r) >= 1`;
- if `class = unknown` then `verdict = undetermined`;
- if `class` is `assumed` or `unknown` then `rationale` and `resolver` are
  both present.

A matrix `m` is accepted exactly when every row satisfies `ok` and every
dimension appears in at least one row. Malformed input never reaches the model:
the loader rejects it with a typed error before any row is assessed.

The kernel receives the two counts, not the identifiers. Resolving identifiers
against the manifest is input/output work done by the loader and tested
conventionally.

### Invariants and lemmas

- `INV-ROW-RULE`: `row_defect(r)` returns no defect exactly when `ok(r)`.
  Establishes `REQ-DISTINGUISH`.
- `INV-GROUNDED`: in an accepted matrix, every row presented as observed cites
  at least one fixture that resolves, and no row cites a missing fixture.
- `INV-VISIBLE`: in an accepted matrix, every `assumed` or `unknown` row
  carries a rationale and a resolving task, and every `unknown` row has an
  undetermined verdict.
- `INV-COVERAGE`: an accepted matrix has at least one row for each of the
  eight dimensions. Establishes `REQ-DIMENSIONS`.
- `INV-PROVENANCE`: committed fixture files and manifest entries with
  `committed = true` are in one-to-one correspondence, and every entry has
  every required provenance field. Establishes `REQ-PROVENANCE`.
- `INV-DIGEST`: each committed file's SHA-256 digest and byte length equal its
  manifest entry.
- `INV-DOC-SYNC`: the matrix table in `docs/compatibility-profile.md` has the
  same rows, in the same order, as `profile.toml`.
- `INV-CLEAN`: no committed fixture, raw or decompressed, matches a generic
  secret rule; at capture time, none contains an owner-supplied private term.
- `INV-SUBSTITUTE`: text substitution leaves no private term in its output,
  is idempotent, and changes nothing outside matched terms.
- `INV-ALLOWLIST`: the capture tool executes only argument vectors on its
  closed read-only allowlist.

Lemmas proposed for the Verus milestone. They are hypotheses about the proof
structure and may be refined, merged or split when the proof is written.

- `L-GATE-SOUND`: for every matrix `m` of any length, if `accepts(m)` then
  every row satisfies `ok` and every dimension is covered.
- `L-GATE-COMPLETE`: the converse of `L-GATE-SOUND`.
- `L-DEFECTS-EXACT`: the reported defect list contains index `i` exactly when
  row `i` violates `ok`, once each, in ascending order.
- `L-DEFECT-LOCAL`: appending rows to a matrix never removes or changes an
  existing defect, and never uncovers a covered dimension. A reviewer may
  therefore trust a defect report on a prefix.
- `L-GROUNDED`: a corollary of `L-GATE-SOUND` restating `INV-GROUNDED`.
- `L-WITNESS`: an explicit eight-row matrix is accepted, and explicit
  single-fault variants of it are rejected for the intended rule. This shows
  the antecedents are inhabited.

### Axioms (trusted, not verified here)

- `AXIOM-SHA256`: the `sha2` crate and Python's `hashlib` compute SHA-256.
  Boundary: digest checks in the loader and the sealing step.
- `AXIOM-TOML`: the `toml` crate and Python's `tomllib` parse TOML faithfully.
  Boundary: loader and tool; exercised by round-trip cases on real files.
- `AXIOM-ZSTD`: the `zstd` executable decompresses frames faithfully.
  Boundary: the scanner; exercised by scanning a compressed planted term.
- `AXIOM-LODY-READONLY`: the allowlisted Lody commands do not mutate upstream
  state, as their help text states for `session observe`. Boundary: capture.
  This cannot be verified from outside; the owner accepts it in `EP-M0`.
- `AXIOM-TAG`: the tag `lody-cli-v0.122.0` identifies the source of the
  installed 0.122.0 client. Boundary: every `inspected-source` row. The matrix
  states this assumption explicitly; it is why those rows are not `observed`.
- `AXIOM-PROVERS`: Kani, the C Bounded Model Checker (CBMC), Verus and Z3 are
  sound for the features used. Boundary: `EP-M2` and `EP-M3`.

### Methods per obligation

- Obligation: `INV-ROW-RULE`.
  Method: exhaustive `rstest` table, then Kani. Rationale: the input space is
  finite once counts are bounded, and Kani removes the bound on the counts.
  Domain: all 8 x 6 x 4 enum combinations, both booleans, and counts in
  `{0, 1, 2}` for the table; all `u16` counts for Kani. Artefact:
  `tests/compat_profile/row_rule.rs`; `src/compat_evidence/verification.rs`,
  harness `row_defect_is_none_exactly_for_admissible_rows`. Evidence: the table
  fails to compile before `row_defect` exists, then passes; `make kani` reports
  the harness successful with every cover satisfied. Non-vacuity:
  `kani::cover!` for an admitted row of each class and for each defect variant.
  Negative control: change `resolved >= 1` to `resolved >= 0` in a scratch
  edit; the table case `observed, resolved = 0` and the harness must both fail;
  revert the edit.
- Obligation: `INV-GROUNDED`, `INV-VISIBLE`, `INV-COVERAGE` for bounded
  matrices. Method: Kani on `assess` with three symbolic rows; `proptest` on
  longer matrices. Rationale: Kani drives the shipped loop exhaustively within
  the bound; `proptest` samples realistic lengths. Domain: Kani, exactly 0 to 3
  rows, `#[kani::unwind(5)]`, to be confirmed by unwinding assertions;
  `proptest`, 0 to 64 rows. Artefact: `src/compat_evidence/verification.rs`,
  harnesses `assess_reports_exactly_the_defective_rows_3_rows` and
  `assess_accepts_only_full_coverage_3_rows`;
  `tests/compat_profile/gate_properties.rs`. Evidence: `make kani` and
  `make test`. Non-vacuity: covers for "accepted" and "rejected for a missing
  dimension". The `proptest` oracle is independent: the generator builds an
  accepted matrix by construction, applies one named corruption, and the test
  requires exactly that defect at exactly that index. Record generated-class
  counts with `prop_assert!` on a classifier so that every corruption kind
  occurs. Three rows cannot cover eight dimensions, so the bounded acceptance
  harness uses a kernel function generic over the dimension list and is
  instantiated at two dimensions; the eight-dimension claim rests on Verus and
  the tests.
- Obligation: `L-GATE-SOUND`, `L-GATE-COMPLETE`, `L-DEFECTS-EXACT`,
  `L-DEFECT-LOCAL`, `L-GROUNDED`, `L-WITNESS`. Method: Verus proof over a `Seq`
  model with verified executable loops. Rationale: the claims quantify over
  matrices of any length, which bounded checking cannot establish. Domain: all
  finite sequences of rows. Artefact: `verus/compat_evidence/main.rs` and
  sibling modules. Evidence: `make verus` prints a result line with zero
  errors; record the verified count. Non-vacuity: `L-WITNESS`; a scratch edit
  that weakens `ok` in the model must make `L-GATE-SOUND` fail, then be
  reverted. Search the proof tree for `assume`, `admit`, `external_body` and
  `#[verifier` and require no match. Residual gap: the proof is about a model.
  Correspondence with the Rust kernel is tested (table, Kani, `proptest`), not
  proved.
- Obligation: `INV-PROVENANCE`, `INV-DIGEST`.
  Method: `rstest` cases over small fixture trees built in temporary
  directories, plus one test on the real tree. Rationale: finite,
  input/output-bound contracts. Artefact: `tests/compat_profile/manifest.rs`.
  Evidence: `make test`. Non-vacuity: cases for an orphan file, a dangling
  entry, a missing field, a flipped byte and a wrong length, each rejected with
  its own violation.
- Obligation: `INV-DOC-SYNC`.
  Method: one test comparing parsed tuples with `pretty_assertions`. Artefact:
  `tests/compat_profile/doc_sync.rs`. Non-vacuity: a unit case with a
  deliberately altered cell must differ.
- Obligation: `INV-CLEAN`, `INV-SUBSTITUTE`, `INV-ALLOWLIST`.
  Method: `unittest` cases plus seeded generated cases in the style of
  `tests/tooling/test_properties.py`. Rationale: host tooling outside the Rust
  build; Hypothesis is gated by issue #8. Artefact:
  `tests/tooling/test_compat_fixtures_sanitize.py`,
  `test_compat_fixtures_capture.py` and `test_compat_fixtures_seal.py`.
  Evidence: `make test-tooling`. Non-vacuity: planted terms in plain text, in a
  binary, and inside a zstd frame are each detected; a mutating argument vector
  such as `["lody", "session", "archive", "x"]` is refused before any process
  starts; the generator reports how many cases contained overlapping terms.

### Formal verification decision

Verus is warranted for the gate's acceptance and defect-reporting rules. The
gate is the contract that this task delivers: a false acceptance silently turns
an assumption into an observation, and every later compatibility claim is read
through it. The property ranges over matrices of unbounded length, and the
kernel is small, pure and stable. Kani is warranted as the bounded bridge to
shipped code, because the Verus proof concerns a model.

Neither tool is warranted elsewhere. TOML parsing, digest comparison, file
enumeration and Markdown rendering are integration plumbing over trusted
libraries. Sanitization and capture run in Python against host state.
Diagnostics are covered by snapshots. Proving those would add artificial
obligations and would still leave the trusted libraries unverified.

What remains unverified: the model-to-code relation is tested, not proved; the
claims in the matrix are only as true as the evidence gathered; and `AXIOM-TAG`
and `AXIOM-LODY-READONLY` rest on the owner's judgement.

### Suggested BDD features

Behaviour-driven development (BDD) scenarios run under `rstest-bdd`. The
feature file is `tests/features/compat_profile.feature`, bound from
`tests/compat_profile/behaviour.rs`, and runs under `make test`.

```gherkin
Feature: Compatibility evidence gate
  The matrix may claim an observation only when a fixture backs it.

  Scenario: A matrix whose observed claims cite fixtures is accepted
    Given a profile with one row for every required dimension
    And every observed row cites a fixture present in the manifest
    When the evidence gate assesses the profile
    Then the profile is accepted

  Scenario: An observed claim without a fixture is rejected
    Given an accepted profile
    And the row "streams.live-long-poll" is observed and cites no fixture
    When the evidence gate assesses the profile
    Then the gate reports "observed-without-fixture" for "streams.live-long-poll"

  Scenario: A citation of a missing fixture is rejected
    Given an accepted profile
    And the row "client.cli-version" cites the fixture "no-such-fixture"
    When the evidence gate assesses the profile
    Then the gate reports "dangling-citation" for "client.cli-version"

  Scenario: An assumption must name the task that will resolve it
    Given an accepted profile
    And the row "presence.transport" is assumed with no resolving task
    When the evidence gate assesses the profile
    Then the gate reports "missing-resolving-task" for "presence.transport"

  Scenario: Every required dimension must be recorded
    Given an accepted profile
    And every row for the dimension "token-endpoints" is removed
    When the evidence gate assesses the profile
    Then the gate reports the missing dimension "token-endpoints"

  Scenario: A fixture whose bytes changed is rejected
    Given an accepted profile with a committed fixture "cli-version"
    And one byte of that fixture file is altered
    When the evidence gate assesses the profile
    Then the gate reports "digest-mismatch" for "cli-version"

  Scenario: An uncommitted fixture descriptor still grounds an observation
    Given an accepted profile
    And the fixture "flock-meta-snapshot" is recorded with committed false
    When the evidence gate assesses the profile
    Then the profile is accepted
    And the rendered row shows the evidence as observed with a private fixture
```

Scenarios 1 to 5 trace to `REQ-DISTINGUISH` and `REQ-DIMENSIONS` at `EP-M1`;
scenario 6 to `REQ-PROVENANCE`; scenario 7 to D4.

## Plan of work

### `EP-M0` read-only deployment probe (prototype, owner-run)

Question: what can the deployed client show without mutation, and does the
target workspace fit the first supported profile?

The owner runs the commands in `Concrete steps` and pastes back only counts and
field names. The agent records, in `Artefacts and notes`: which list and show
commands accept `--json`; the kinds of file under one workspace's `loro-repo/`
directory (names and extensions only); the top-level keys of
`lody doctor --sync-log --json`; the count of workspaces by protection
(encrypted or not) and of sessions by history backend; and whether any command
reveals a server version.

Go or no-go: if the workspace Ishiban needs is encrypted or needs Roost, stop
under the profile tolerance. If no disposable workspace can be provisioned,
continue with descriptor-only binary fixtures (D4). Nothing is committed from
this milestone except updates to this plan. The probe is not promoted to code.

### `EP-M1` evidence kernel, loader, gate and initial honest matrix

Requirements: `REQ-DIMENSIONS`, `REQ-PROVENANCE`, `REQ-DISTINGUISH`,
`REQ-NO-HEAD-ASSUMPTION`. Decisions: D1, D2, D3, D10, D11.

Red first. Add the development dependencies. Write
`tests/features/compat_profile.feature` and the `rstest` table in
`tests/compat_profile/row_rule.rs` against the kernel API in
`Interfaces and dependencies`. Run the focused command and record the failure:
unresolved import `youxia::compat_evidence`.

Green. Create `src/compat_evidence/mod.rs`, `row.rs` and `gate.rs`, and declare
`pub mod compat_evidence;` in `src/lib.rs`. Every public item has Rustdoc with
an example. Then build the test-side adapters in `tests/compat_profile/`:
`model.rs` (serde types for `profile.toml` and `manifest.toml`), `load.rs`
(capability-based loading and typed load errors), `manifest.rs` (file and entry
correspondence, digests), `facts.rs` (turns a loaded row and manifest into
`RowFacts`), `render.rs` (row tuples and diagnostics), and `doc_sync.rs`.
`tests/compat_profile.rs` is the single integration-test root that declares
these modules.

Add insta snapshots for the rendered diagnostics of a multi-defect profile and
for the rendered row tuples of the accepted example. Pair each snapshot with a
semantic assertion on the defect kinds. Add the `proptest` module.

Create the real tree: `tests/fixtures/compat/profile.toml` with a row for every
dimension, classed honestly from reconnaissance. At this milestone no row is
`observed`, because no fixture exists yet. Library versions at the deployed tag
are `inspected-source` with permalinks to commit `17b1ca17…`. Create
`tests/fixtures/compat/lody-cli-0.122.0/manifest.toml` with an empty fixture
list. Create `docs/compatibility-profile.md` with the table between the markers
`<!-- compat-matrix:start -->` and `<!-- compat-matrix:end -->`.

Delete `tests/stub.rs`. Commit `Cargo.lock`.

Refactor: keep every function under the clippy thresholds, extract predicate
helpers, and rerun the gates.

### `EP-M2` prover tooling on-ramp and Kani harnesses

Requirements: `GAP-NO-PROVERS`, `INV-ROW-RULE`, bounded `INV-GROUNDED`.
Decisions: D8, D9.

Begin with a smoke probe: one trivial harness on `row_defect`, run through
`make kani`, to learn whether Kani accepts this crate's toolchain file and
Cargo configuration. Record the result. If it fails, apply the netsuke
`KANI_RUSTFLAGS` pattern; after three failed attempts, escalate.

Add `tools/kani/VERSION` (`0.67.0`), `tools/verus/VERSION`
(`0.2026.10.04.426d8b0`) and `tools/verus/SHA256SUMS` (the line quoted in
`Context and orientation`; re-verify it against the upstream release before
committing). Add to the Makefile, after the existing tool variables:
`PROVER_TOOLS_SOURCE` pinned to a 40-character commit of
`leynos/rust-prover-tools` (start from `b7e3c3e1…`, the commit both model
repositories use, unless a newer commit is required), `PROVER_TOOLS`, and the
targets `install-kani`, `kani-check`, `kani`, `kani-full`, `install-verus` and
`verus`. `kani` names its harnesses explicitly; `kani-check` is a prerequisite
of both Kani targets. Until `EP-M3` lands, `verus` prints
`FORMAL-SKIP: verus proof set not yet implemented` and exits zero unless
`FORMAL_STRICT=1`.

Add `unexpected_cfgs = { level = "warn", check-cfg = ["cfg(kani)"] }` to
`[lints.rust]`. Add `.verus/` to `.gitignore`.

Add `src/compat_evidence/verification.rs` behind
`#[cfg(kani)] mod verification;` with the three harnesses named in
`Verification plan`. Derive `kani::Arbitrary` on the kernel types with
`#[cfg_attr(kani, derive(...))]`.

Add contract tests in `tests/tooling/test_prover_targets.py`, following
chutoro: a recording fake `prover-tools` script, one assertion per target for
the exact delegated subcommand, a failing-tool case that must fail the target,
a check that the pin is a 40-character commit, a check that no recipe contains
a forbidden installer string, and a check that no prover script exists under
`scripts/`.

Add CI jobs modelled on chutoro: `kani` on pull requests (30-minute timeout,
`install-prover-tools` with `tools: kani` and the same pin, then `make kani`)
and a scheduled `kani-full`. Pin every action by commit as `ci.yml` already
does, and run `make test-workflow-contracts`. Add the `cfg(kani)` module to the
mutation-testing exclusions in `.github/workflows/mutation-testing.yml`.

Document the harness inventory and the commands in `docs/developers-guide.md`,
and create `docs/formal-verification-ledger.md`.

Run the one-off mutation for each harness and record the transcripts.

### `EP-M3` Verus proof of the gate model

Requirements: `REQ-DISTINGUISH` for matrices of any length. Lemmas: all six.

Create `verus/compat_evidence/main.rs` as the proof root, with sibling modules
for the row rule and the gate. Define the model types and `spec fn ok` exactly
as in `Abstract model`. Write verified executable functions over `Vec` whose
`ensures` clauses tie them to the specification, then the lemmas. Each file
begins with a `//!` comment; each `pub(super) proof fn` has a doc comment
stating its property in words.

Replace the `FORMAL-SKIP` stub:
`VERUS_FLAGS ?= --proof-file verus/compat_evidence/main.rs` and
`$(PROVER_TOOLS) verus run $(VERUS_FLAGS)`. Add the netsuke-style contract
test: every `verus/*/main.rs` is named in the proofs workflow, and every named
file exists. Add `.github/workflows/proofs.yml` with a `verus` job filtered on
`verus/**`, `tools/verus/**`, `Makefile` and the workflow itself, plus a weekly
schedule.

Use `--no-cheating` if the pinned Verus accepts it; check `verus --help` on the
pinned binary rather than assuming. Update the ledger with the Verus entry, its
relation to `youxia::compat_evidence`, and its evidence class.

If a lemma proves unnecessary or needs decomposition, update
`Verification plan` first, then the proof.

### `EP-M4` capture, sanitization and sealing tool

Requirements: `REQ-SANITIZED`, `REQ-READONLY`. Decisions: D4, D6, D7.

Red first: write the `unittest` modules named in `Verification plan` against
the interface below; they fail on import. Then create
`scripts/compat_fixtures.py` with five subcommands.

- `capture`: runs only allowlisted read-only argument vectors, with an
  injected environment and a deadline per command, and writes raw output to a
  quarantine directory outside the worktree (default
  `$XDG_STATE_HOME/youxia-compat-capture/<UTC timestamp>/`, mode 0700).
- `sanitize`: applies literal substitution of private terms to text files,
  longest term first, and writes a substitution count per file. It refuses
  binary files.
- `scan`: searches raw bytes, and decompressed bytes for zstd frames, for
  private terms and for the generic rules (bearer and JSON Web Token shapes,
  e-mail addresses, private-key headers, common key prefixes, and home
  directory paths). It exits non-zero on any hit and prints the rule and byte
  offset, never the matched text.
- `seal`: computes SHA-256 and length, and prints a manifest stanza. It
  refuses to seal a file with a scan hit.
- `verify`: reruns the generic-rule scan over `tests/fixtures/compat/`. A
  `unittest` case invokes it so that `make test-tooling` enforces `INV-CLEAN`.

The private term list is a file the owner keeps outside the repository. The
tool reads its path from an argument and never echoes its contents.

### `EP-M5` owner-run capture and committed fixtures

Requirements: `REQ-PROVENANCE`, `REQ-SANITIZED`, `REQ-PROTECTION-MIX`,
`REQ-OFFLINE`.

The owner provisions a disposable, unencrypted, Loro-history workspace with one
synthetic session, runs `capture`, reviews the quarantine, and runs `sanitize`,
`scan` and `seal`. The agent then stages only sealed files into
`tests/fixtures/compat/lody-cli-0.122.0/`, adds their stanzas to the manifest,
upgrades the corresponding matrix rows to `observed`, and updates the
documentation table. Rows that capture could not ground stay as they are.

The minimum fixture set is: the client version output; one workspace listing
and one session listing in JSON; one `session observe` output; the Flock
metadata snapshot for the disposable workspace; one Loro session history
snapshot; and one sync-log excerpt showing stream identifiers and operations.
Each has a row that cites it. A binary that fails the scan or lacks sign-off is
recorded with `committed = false`.

Verify offline: run `make test` with the network disabled for the child (for
example `unshare -rn make test`, if the host permits user namespaces).

### `EP-M6` documentation, ADR and roadmap closure

Write
`docs/adrs/adr-0002-compatibility-evidence-classes-and-fixture-provenance.md`
(status Proposed until the owner accepts) recording D1 to D6 and the proof
decisions that shaped the kernel API. Reference it from `docs/youxia-design.md`
§2.1 and add the pointer to the profile document there. Add one sentence to RFC
0001's preamble area pointing at the profile, without altering baseline
citations.

Complete `docs/compatibility-profile.md`: profile identity, the three revisions
and the drift table, evidence-class definitions, the matrix, the open
assumptions with their resolving tasks, and the recapture procedure.

Update `docs/developers-guide.md` (fixture conventions, the capture tool and
its standard-library deviation, the reuse policy for `compat_evidence`, proof
inventory and commands), `docs/repository-layout.md` (`tests/fixtures/`,
`tests/features/`, `tests/snapshots/`, `verus/`, `tools/kani/`,
`tools/verus/`), and `docs/contents.md`. `docs/users-guide.md` documents the
generated template's Makefile targets; add the new targets to its target list
and state that application behaviour is unchanged.

Tick roadmap item 1.1.1 and its three sub-items only now. Run every gate,
reconcile discoveries with the conformance basis, and set Status to COMPLETE.

## Milestones and plateaus

Each milestone is a coherent state. Compatibility decision for all of them:
none. Every interface is new, pre-1.0 and unreleased; no shim is prescribed.

- `EP-M0`. Outcome: recorded probe facts; no tracked change but this plan.
  Evidence: the transcript in `Artefacts and notes`. Conformance: read-only
  constraint held; profile tolerance evaluated. Recovery: rerun; the probe is
  idempotent. Remaining: everything else.
- `EP-M1`. Outcome: a gate that fails `make test` on an ungrounded claim, and
  an honest matrix with no observed rows. Evidence: the seven scenarios pass;
  the red transcript is recorded. Conformance: `REQ-DISTINGUISH` and
  `REQ-DIMENSIONS` satisfied; no normal dependency added; public surface
  limited to `compat_evidence`. Recovery: revert the milestone commits.
  Remaining: proofs, capture, fixtures.
- `EP-M2`. Outcome: pinned prover tooling and Kani evidence on the shipped
  kernel. Evidence: `make kani-check` and `make kani` pass with all covers
  satisfied; contract tests pass. Conformance: no recipe installs tools
  directly; formal targets absent from `all`, `test` and `lint`. Recovery:
  revert; the kernel and gate are unaffected. Remaining: unbounded proof.
- `EP-M3`. Outcome: the gate model proved for any length. Evidence:
  `make verus` with zero errors and no trusted bodies. Conformance: ledger
  states tested correspondence. Recovery: revert to the `FORMAL-SKIP` stub.
- `EP-M4`. Outcome: a tested capture tool; no fixture yet. Evidence:
  `make test-tooling` passes, including the refusal cases. Conformance:
  allowlist closed; standard library only. Recovery: revert.
- `EP-M5`. Outcome: sanitized fixtures with provenance; observed rows
  grounded. Evidence: `make test` and `make test-tooling` pass offline; owner
  sign-off recorded in the manifest. Conformance: byte limits held; no scan
  hit. Recovery: `git rm` the profile directory's fixture and revert the matrix
  rows; if a leak reached the remote, stop and tell the owner, because removing
  it needs a history rewrite that only the owner may authorize.
- `EP-M6`. Outcome: documentation and roadmap agree with the tree. Evidence:
  all gates pass; the roadmap item is ticked. Recovery: revert.

## Concrete steps

All commands run from the repository root. Gates run one at a time, in this
order, each through `tee` with `pipefail` so that a failure is not hidden:

```bash
set -o pipefail
B=$(git branch --show-current)
make check-fmt 2>&1 | tee "/tmp/check-fmt-youxia-$B.out"
make lint 2>&1 | tee "/tmp/lint-youxia-$B.out"
make typecheck 2>&1 | tee "/tmp/typecheck-youxia-$B.out"
make test 2>&1 | tee "/tmp/test-youxia-$B.out"
make test-ui 2>&1 | tee "/tmp/test-ui-youxia-$B.out"
make test-tooling 2>&1 | tee "/tmp/test-tooling-youxia-$B.out"
make test-workflow-contracts 2>&1 | tee "/tmp/contracts-youxia-$B.out"
make markdownlint 2>&1 | tee "/tmp/markdownlint-youxia-$B.out"
make nixie 2>&1 | tee "/tmp/nixie-youxia-$B.out"
```

Rust builds queue for a shared compile slot on this host. A line such as
`[build-limits] CRATE: waiting for a compile slot` means the build is queued,
not hung. Do not kill, retry or duplicate it.

Proof gates are separate from the ordinary gates and run only where the
milestone names them:

```bash
set -o pipefail
make install-kani 2>&1 | tee "/tmp/install-kani-youxia-$B.out"
make kani-check 2>&1 | tee "/tmp/kani-check-youxia-$B.out"
make kani 2>&1 | tee "/tmp/kani-youxia-$B.out"
make install-verus 2>&1 | tee "/tmp/install-verus-youxia-$B.out"
make verus 2>&1 | tee "/tmp/verus-youxia-$B.out"
```

`EP-M0`, owner-run. Expected: each prints help or a listing and changes nothing.

```bash
lody --version
lody workspace list --help
lody session list --help
lody session observe --help
lody machine list --help
lody doctor --sync-log --json | head -c 2000
```

`EP-M1` focused commands:

```plaintext
Red:      cargo nextest run --test compat_profile
          -> error[E0432]: unresolved import `youxia::compat_evidence`
Green:    cargo nextest run --test compat_profile
          -> all tests pass, including 7 scenarios
Refactor: the nine ordinary gates above -> all exit 0
```

`EP-M2` focused commands:

```plaintext
Red:      python3 -m unittest tests.tooling.test_prover_targets -v
          -> fails: make: *** No rule to make target 'kani-check'
Green:    the same command -> OK
Proof:    make kani-check && make kani
          -> each named harness: VERIFICATION:- SUCCESSFUL; covers SATISFIED
```

`EP-M3` focused commands:

```plaintext
Before:   make verus -> FORMAL-SKIP: verus proof set not yet implemented
After:    make verus -> verification results:: N verified, 0 errors
Audit:    grep -rnE 'assume|admit|external_body|#\[verifier' verus/
          -> no output, exit 1
```

`EP-M4` focused commands:

```plaintext
Red:      python3 -m unittest discover -s tests/tooling -p 'test_compat*' -v
          -> ModuleNotFoundError or missing script
Green:    the same command -> OK
```

`EP-M5`, owner-run, then agent-run:

```bash
Q="$XDG_STATE_HOME/youxia-compat-capture/$(date -u +%Y%m%dT%H%M%SZ)"
scripts/compat_fixtures.py capture --workspace <disposable> --out "$Q"
scripts/compat_fixtures.py sanitize --terms <private-terms-file> "$Q"
scripts/compat_fixtures.py scan --terms <private-terms-file> "$Q"
scripts/compat_fixtures.py seal --profile lody-cli-0.122.0 "$Q"
```

Expected: `scan` exits 0 and prints `0 findings`; `seal` prints one manifest
stanza per file. The agent then runs the ordinary gates.

Commit after each coherent change. Push after each commit over SSH. End each
checkpoint commit message body with the line `[skip ci]`; omit it from the
commit that completes a milestone, after the full local gates pass.

## Validation and acceptance

The work is accepted when all of the following are observable.

- `make test` fails when a row in `tests/fixtures/compat/profile.toml` is
  edited to claim `observed` with an empty `fixtures` list, and passes when the
  edit is reverted. The diagnostic names the row and the rule.
- `make test` fails when one byte of a committed fixture is changed.
- `docs/compatibility-profile.md` shows a row for each of the eight
  dimensions, each with an evidence class, and its table matches `profile.toml`.
- Every `assumed` or `unknown` row names a roadmap task.
- Every committed fixture has a manifest entry with source, client version,
  source commit, capture time, capture command, sanitization record, digest,
  length, licence and sign-off.
- `make test-tooling` passes, including the generic-rule scan of the committed
  fixtures and the refusal of mutating commands.
- `make kani` reports every named harness successful with required covers
  satisfied, and `make verus` reports zero errors with no trusted bodies.
- The nine ordinary gates exit 0.

Quality criteria:

- Tests: `rstest` unit tables, `rstest-bdd` scenarios, `insta` snapshots,
  `proptest` properties, and Python `unittest` cases, all passing.
- Verification: `INV-ROW-RULE` and bounded gate invariants by Kani; the six
  lemmas by Verus; the rest by tests as assigned above.
- Lint and typecheck: `make lint` and `make typecheck` exit 0 with no new
  lint expectation.
- Performance: no threshold. The gate reads a few small files.
- Security: no scan finding; owner sign-off on every committed binary.

Human-only and host-only checks, kept apart from repository gates: the `EP-M0`
probe; provisioning the disposable workspace; the capture and sealing run;
review of the quarantine; and acceptance of the ADR.

## Owner decisions and actions

Only the owner can decide or run the following. Each gives the action and the
expected result.

1. Approve this plan, including the development dependencies and the new
   public module. Expected: a written approval; the agent starts `EP-M0`.
2. Run the `EP-M0` probe and report counts and field names only. Expected:
   the facts listed under `EP-M0`.
3. Decide whether to provision a disposable, unencrypted, Loro-history
   workspace with one synthetic session. Expected: a workspace selector, or a
   refusal, in which case binary fixtures are descriptor-only.
4. Decide whether opaque identifiers from that disposable workspace may be
   published, and supply the private term list outside the repository.
5. Choose the licence statement for committed fixture data. Recommendation:
   the repository's ISC licence, with the note that the encodings are produced
   by Apache-2.0 upstream software.
6. Run capture, review the quarantine, and seal. Expected: `0 findings`.
7. Confirm or overrule D5 (no TLS interception) and D7 (standard-library
   capture tool).
8. Decide whether `EP-M2` and `EP-M3` land in this pull request or as stacked
   pull requests.
9. Accept or amend ADR 0002.

## Out of scope

- Qualifying murder against the Flock format (1.1.2) or reading the catalogue
  natively (1.1.3).
- The Loro and protocol differential corpus, including upstream-oracle
  generated fixtures (1.1.4).
- Creating the Cargo workspace or pinning the production dependency graph
  (1.2.1).
- Choosing the supported profile or migration authority (1.3.4).
- Any authentication, Streams, presence or Convex adapter (phase 2), and the
  captured bootstrap, live, retry and producer tests of RFC 0001 §12.2.
- TLS interception, a second live client process, and any upstream mutation.
- Agent hosting, `arun`, Magitek, fleet rollout, and any claim about turn
  restoration.
- Encrypted workspaces and Roost history beyond recording their presence.
- Automatic detection of future Lody upgrades.
- Reconciling `docs/contracts/storage.sql` with the session schema.
- Hypothesis for the tooling tests (issue #8).

## Idempotence and recovery

Every gate and focused command can be rerun. `capture` writes to a fresh
timestamped quarantine directory and never overwrites. `seal` is a pure
function of file bytes. Installing provers is idempotent and confined to
`.verus/`, the Cargo home and the uv cache.

To abandon the work, close the pull request and delete the branch; nothing
outside the repository depends on it except the quarantine directory, which the
owner deletes. To back out one milestone, revert its commits; later milestones
depend on earlier ones only as listed. Do not rewrite shared history. If
sensitive data is ever pushed, stop and tell the owner at once.

## Artefacts and notes

Reconnaissance, 2026-12-17, base `30ab7c3`:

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
`cap-std` 4.0.3.

`EP-M0` transcript, red and green evidence, Kani and Verus result lines, and
negative-control transcripts are added here as each milestone completes.

## Interfaces and dependencies

### The evidence kernel

`src/compat_evidence/` is owned by the `youxia` library crate and has no
dependencies. Its reuse policy: it is the only place that decides whether a
compatibility claim is admissible. Callers supply facts and read a report.
Tests, later fixture consumers (1.1.2 to 1.1.4) and any future capability
advertisement must call it rather than re-deriving the rules. It performs no
input or output and knows nothing about TOML, paths or digests.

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

/// What the evidence indicates about the deployed profile.
pub enum Verdict { Supported, Partial, Unsupported, Undetermined }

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

/// How many of a row's fixture citations resolve in the manifest.
pub struct Citations { pub resolved: u16, pub dangling: u16 }

/// The facts about one matrix row that the row rule needs.
pub struct RowFacts {
    pub dimension: Dimension,
    pub class: EvidenceClass,
    pub verdict: Verdict,
    pub citations: Citations,
    pub has_rationale: bool,
    pub has_resolving_task: bool,
}

/// Why a row is inadmissible. Checked in this fixed order.
pub enum RowDefect {
    DanglingCitation,
    ObservedWithoutFixture,
    UnknownWithVerdict,
    MissingRationale,
    MissingResolvingTask,
}

/// Returns the first defect of a row, or `None` when the row is admissible.
pub const fn row_defect(facts: &RowFacts) -> Option<RowDefect>;

/// The outcome of assessing a whole matrix.
pub struct GateReport { /* defects by row index; missing dimensions */ }

impl GateReport {
    pub fn is_accepted(&self) -> bool;
    pub fn defects(&self) -> &[(usize, RowDefect)];
    pub fn missing_dimensions(&self) -> &[Dimension];
}

/// Assesses every row and the coverage of `required`.
pub fn assess_against(rows: &[RowFacts], required: &[Dimension]) -> GateReport;

/// Assesses a matrix against all eight required dimensions.
pub fn assess(rows: &[RowFacts]) -> GateReport;
```

All types derive `Clone`, `Copy` where possible, `Debug`, `PartialEq` and `Eq`.
Fallibility is explicit in the report; the kernel never panics.

### Test-side adapters

`tests/compat_profile/load.rs` exposes
`fn load_profile(root: &cap_std::fs_utf8::Dir) -> Result<LoadedProfile,
LoadError>`.
`LoadError` is a `thiserror` enum that preserves parse and input/output errors
with the offending path. `Violation` unifies kernel defects with manifest
findings (`OrphanFile`, `DanglingEntry`, `MissingProvenanceField`,
`DigestMismatch`, `LengthMismatch`) for rendering. These helpers are private to
the integration test target.

### File formats

`tests/fixtures/compat/profile.toml` holds `schema = 1`, a `[profile]` table
(identifier, client version, source tag and commit, capture date), and
`[[row]]` tables with `id`, `dimension`, `claim`, `evidence`, `verdict`,
`fixtures`, `sources`, `rationale`, `resolves_by` and `drift`.

`tests/fixtures/compat/<profile-id>/manifest.toml` holds `schema = 1` and
`[[fixture]]` tables with `id`, `path`, `committed`, `sha256`, `bytes`,
`format`, `vantage` (`client-output`, `client-cache` or `client-log`),
`captured_at`, `capture_command`, `client_version`, `source_commit`,
`workspace_class`, a `[fixture.sanitization]` table (`method`, `substitutions`,
`scan_rules_version`, `private_terms_checked`, `decompressed`), `licence` and
`sign_off`.

### The capture tool

`scripts/compat_fixtures.py` exposes pure functions that the tests import:
`substitute(text, terms) -> tuple[str, int]`,
`scan_bytes(data, terms, rules) -> list[Finding]`, `is_allowed(argv) -> bool`,
and `manifest_stanza(path, profile) -> str`. Process execution goes through one
function that takes the argument vector, an explicit environment mapping and a
deadline.

### Dependencies

Development dependencies only, with caret requirements at the versions current
when added: `rstest`, `rstest-bdd`, `rstest-bdd-macros`, `googletest`,
`pretty_assertions`, `insta`, `proptest`, `serde` (with `derive`), `toml`,
`sha2`, `camino`, `cap-std` and `thiserror`. The owner's request authorizes
`rstest`, `rstest-bdd`, `googletest`, `pretty_assertions`, `insta` and
`proptest`; approving this plan authorizes the remaining seven. No normal
dependency is added.

External tools: `prover-tools` from `leynos/rust-prover-tools` at a pinned
commit, run through `uv tool run`; Kani 0.67.0; Verus `0.2026.10.04.426d8b0`;
the host `zstd` executable.

## Revision note

- 2026-12-17: initial draft. Reconciled the task against the tree at
  `30ab7c3`: task 1.1.1 is unchecked and has no prior work; its dependants
  1.1.2, 1.1.3, 1.1.4 and 1.2.1 remain blocked on it. Incorporated the owner's
  instruction to use `leynos/rust-prover-tools`, modelled on netsuke and
  chutoro, which added `EP-M2` and `EP-M3` and moved the gate rules into a
  library kernel. Applied the design review recorded in D12. All work remains.
