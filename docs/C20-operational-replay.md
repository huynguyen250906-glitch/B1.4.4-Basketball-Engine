# C20 operational replay: basketball only

This change is a read-only integrity and archival replay layer, not a fitted model, source collector rewrite, calibrated probability engine or live analysis runner. It does not alter strategy, weights, frozen predictions or F1.5.

## C20.1: registered manual archive

- node engine/audit-registered-runs.mjs verifies the frozen report and snapshot against their pinned Git blobs and the actual archived commit committer timestamp, checks archived provider event identity and scheduled pre-state, original quote arrays and selected prices, coverage, markers, group membership and arithmetic.
- The B016 adapter checks all 7 fixtures, 28 markets, 56 prices; it replays 224 score calculations from the exact history archive. This checks reproducibility, not truth of raw inputs or publication times. Archived schedule PRE and committer timestamp before scheduled start do not prove actual start or verified quote metadata.
- Register subsequent compatible batches in engine/registered-runs.json with immutable references. Other historical shapes need explicit adapters. An unregistered latest batch is reported, not silently claimed checked.

## C20.2: collector inventory

- node engine/collector-inventory.mjs replays the pinned Dec25-26 run; --latest audits the current provider manifest and payload hashes; --strict exits nonzero for unresolved records.
- Status, raw identity, provider time basis, duplicate IDs and final-score presence are separated from transport state. PRE zero scores are not results. HT stays null. The declared day matrix is not an independently verified complete league calendar.
- Current scheduled collection and source fetching are unchanged. Retry, independent expected schedule, per-row observed/available time, and HT/box adapters are next steps.

## C20.3: ledger

- node engine/export-ledger.mjs --summary shows a stratified replay of B013-B016. Without --summary it emits normalized JSON rows with source hashes and groups.
- Legacy market identities are joined to the pinned latest completed paper audits; outcomes are independently regraded under the recorded paper rules. P15 late marker and NBL quarantine remain distinct; B014 paired revisions remain separate. B016 is pending at the pinned snapshot, even if results later become available. Never overwrite a frozen input.
- This is not the full B001-B016 ledger or a DuckDB database. Expand via explicit historical adapters and append a new result manifest after verified postmortems. Do not pool win rates across strata.

CI executes the previous tests plus new replay and mutation tests on review branches and relevant main pushes. It uses no external odds API or secrets and does not change collector schedule. Full model integration, independent verification, training, calibration, performance comparisons and promotion remain pending. The foundation document's staging wording describes its original stage; the earlier foundation code is already on main.
