# AI Revenue Recovery · maintainer handoff

Use this file to resume from any Codex account with access to the project. The repository is the shared project record. A fresh session can start with “Read AGENTS.md, PROJECT_HANDOFF.md and RECOVERY_PLAN.md. Verify the current branches and PRs, then resume the next unfinished milestone on a feature branch.”

## Where to resume

Repository: https://github.com/ankitks1209/ai-revenue-recovery

Checkpoint on 4 December 2026. Check current PR states before acting on this snapshot.

| Work | Verified checkpoint |
|---|---|
| Plan and Groq removal | PR #1 merged into main. Use the deterministic Python modular monolith, SQLite, simulated clock, seeded mock rail and Streamlit. |
| Observed-code eligibility | PR #2 merged into main at 3e8160d. Execution uses the observed gateway code. Synthetic labels are for evaluation. The prelabelled recoverable amount supplies the denominator. |
| Bounded replay | PR #3 merged into fix/phase-one-classifier-handoff after #2 merged. PR #4 promotes that branch at be18083 to main. It carries replay commit 0cd203a. |
| Demo isolation and CLI safety | Branch fix/demo-isolation-cli-safety targets main independently. Demo reads SQLite snapshots in read-only mode, derives its queue state from the batch and hides operator controls. CLI query errors exit before seeding. Ordinary initialization preserves other tables. |

On a different machine, sign in to GitHub with an identity that has the necessary repository permissions and clone the repository. On the same machine, open the existing project folder and inspect git status before switching branches. The original Mac checkout had uncommitted edits on an older main. A fresh clone in a separate folder is safe. Until the handoff branch merges, open this file on fix/demo-isolation-cli-safety. After both PRs merge, branch from refreshed main.

## Policy and evidence

The original payment failure uses zero recovery slots. An immediate transient recovery action uses one of three total attempts. Imported attempts use slots. Two confirmed failed attempts, a hard stop, or an amount of at least ₹10,000 trigger human review before dispatch. Waiting consumes zero slots. For a fresh transient failure the one-hour wait is reachable. The six-hour wait requires partial prior history with fewer than two confirmed failures. A 24-hour wait cannot lead to another automated attempt under this cap. Insufficient-funds scheduling is interval-based.

Recorded replay evidence at 0cd203a, seed 42 and 60 synthetic cases: ₹1,53,093.84 first pass, ₹1,88,910.14 final, ₹2,47,369.37 recoverable. Final outcomes were 36 recovered and 24 escalated with 84 audit events. These are simulated outcomes for that revision.

## Next milestone

1. After integrating the two PRs, address durable audit in the batch executor. Persist each completed attempt, its disposition and a masked audit record or pending delivery together. Give each event a stable ID. Inject an audit delivery failure, surface an incomplete run, reopen SQLite and repair without another rail call. Test a restart during backoff and verify a terminal case cannot dispatch again.
2. Reconcile dashboard first-pass and final totals from stored outcomes. Count each recovered transaction once and distinguish event counts from case counts. Trace a recovered transaction and a refused transaction through the event that explains each final disposition.
3. Repeat two clean 60-case runs, reconcile amounts and counts, render the populated demo and run the full suite. Keep the optional Razorpay Test Mode workflow in a separate PR and test gate. Its remaining checks include missing webhook secret, stalled EXECUTING reconciliation, timeout and duplicate terminal delivery.

## Verification

Use a disposable clone or working directory for testing. The suite expects the normal SQLite schema to exist. From a clean clone with dependencies installed, initialize empty tables and run:

```sh
python -c 'from src.database import Base, engine; Base.metadata.create_all(engine)'
python -m pytest -q
```

For the seeded dashboard, run the following in that disposable checkout. The first command rebuilds its demo snapshots.

```sh
python scripts/seed_demo.py --confirm --seed 42 --count 60
DEMO_MODE=1 streamlit run dashboard.py
```

The demo/CLI branch passed 427 tests. Its two new regression tests render a populated Streamlit queue while comparing SQLite files before and after, and run the CLI against a malformed payments table containing a sentinel row.
A temporary merge with the PR #4 tip also passed all 431 tests (288 warnings). The combined test run used the mock payment rail.
