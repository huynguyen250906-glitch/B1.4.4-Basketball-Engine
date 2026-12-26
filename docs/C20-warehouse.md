# C20.3 recent paper-ledger warehouse

The DuckDB is a deterministic, rebuildable query projection of the pinned B013-B016 ledger, not a new source of truth and not a primary training dataset. It retains diagnostic, authorized-exception, late-selection, quarantine and paired-revision distinctions. B016 remains pending in this pinned snapshot.

Install the pinned dependency and create a fresh database:

    python -m pip install -r engine/requirements-warehouse.txt
    python engine/materialize-research-db.py --output warehouse/c20-research.duckdb
    python engine/materialize-research-db.py --output warehouse/c20-research.duckdb --verify

The builder calls the verified JSON ledger replay, checks every projected market identity and stratum, checks group membership, and verifies the stored database again after reopening it read-only. It refuses to overwrite an existing database. Rebuild after a new versioned source manifest is added, using a new output path.

Query views:

    SELECT * FROM stratum_summary ORDER BY stratum;
    SELECT * FROM pending_records;
    SELECT * FROM historical_quarantine;
    SELECT * FROM original_selections;

Do not pool paired revisions or quarantined/exception records for a claim of validated forecasting performance. The warehouse preserves reference odds and paper outcomes but does not verify bookmaker financial settlement, event-time eligibility or calibrated probabilities.

The Actions workflow uploads the generated DB only on the private repository, with seven-day retention. This is not indefinite storage: the pinned sources and code are the permanent reproducible representation. No new paid source, collector schedule change, trained model or promotion. The older B001-B012 cohort and live updates remain pending.
