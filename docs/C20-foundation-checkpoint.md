# C20 foundation checkpoint

Tested revision 972c57d6dcd2a1485752bb2b3114fee71a798d0b. All four GitHub Actions workflows completed successfully: integrity 52003126889; warehouse 52003126906; provider probe 52003126997; historical point research 52003126983. See STATE.json for recorded metrics and unresolved requirements.

- Warehouse verifies historical and recent projections and 302 pinned NBA score games (280 HT), 2172 team-period and 9402 player-period rows. Player IDs are absent in the original extracts. Three-season backfill is separately reproducible via pinned source manifest; not included in the 302-game warehouse table.
- The actual provider probe reconciled one fixture each in NBA, NBL, KBL. CBA remains SOURCE_FAILED (AssetFetchError), no HT fabricated. This is a small contract probe, not full operational validation. Scheduled collector remains to be checked after deployment.
- Backfill reconstructed 1230 games each in 2022–23, 2023–24, 2024–25. Matching expected counts is not independent calendar certification or proof of historical as-of availability. No archived same-time market quotes.
- Fixed temporal NBA FT points experiment: 765 held-out-season rolling test games, A1 MAE 14.4315, opponent-adjusted 14.2196, ridge 14.2088. Paired ridge-minus-A1 MAE -0.2227 points, day-cluster bootstrap interval [-0.4484,-0.0048]; exploratory and dependent on protocol/data, not a proof of general superiority. 80/90% score interval observed coverage 82.09/90.85%, mean width 47.74/59.93 points. No calibrated market probability, market-baseline claim, betting performance claim, official C1 increment or promotion.

No frozen predictions, Champion weights or F1.5 changes. Future changes must be evaluated against independently pinned chronological evidence; preserve previous predictions and revision boundaries. Foundation is improved, not fully complete.
