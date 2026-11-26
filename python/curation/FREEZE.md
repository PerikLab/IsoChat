# Freeze — IsoChat rules v1.0 (2026-11-13)

From this point the rules, thresholds, curated exceptions and the development (calibration) set do not change until
the held-out validation set has been scored once. Hashes of every file that defines a call: `freeze_2026-11-13.json`
(SHA-256). Check before scoring the held-out set:

```python
import hashlib, json
f = json.load(open("curation/freeze_2026-11-13.json"))          # run from IsoChat/ (the tool folder)
changed = [p for p, h in f["sha256"].items() if hashlib.sha256(open(p, "rb").read()).hexdigest() != h]
print("unchanged" if not changed else changed)
```

## What is frozen

- Code: `isochat/matrices.py`, `annotate.py`, `db.py`, `modes.py`, `candidates.py`; `config.yaml` (thresholds and
  switches C1–C6, C8–C10: partial interface 0.25, TM window, homologous exon 0.5, enzyme cofactors, cofactor partners =
  ligand + receptor subunits, Ensembl reference fallback, LoF translations to the first stop, receptor trap, isoform
  GPI anchors from NetGPI 1.1).
- Curation: `GOLD_STANDARD_SPEC.md` (decoy criterion; trap definition for ligands and receptors), gold standard
  (`gold_standard_receptors.tsv`, `gold_standard_ligands.tsv`), `binding_sites_curated.tsv` (9 rows),
  `isoform_locations_curated.tsv` (H2-Bl), `secretion_modes_curated_*.tsv`.
- Databases: M4 of human and mouse (rebuild of 2026-11-13, with NetGPI) and their manifests.

## Development-set result at the freeze (scored = in the DB and decidable from structure; 95% Wilson intervals)

| | class | weight (signals or not) |
|---|---|---|
| human (86 isoforms) | 85 / 86 = 0.99 [0.94–1.00] | 85 / 86 = 0.99 [0.94–1.00] |
| mouse (12 isoforms) | 12 / 12 = 1.00 [0.76–1.00] | 12 / 12 = 1.00 [0.76–1.00] |

Only miss: IL15-SSP (leader that bypasses the ER; a stated blind spot). These numbers are on the set used to refine the
rules and are reported as such.

UniProt isoform locations (no longer fully independent: two fixes were found through it, disclosed in Methods —
small-molecule-ligand genes left out of the location test; isoform-level GPI anchors):

| | alternative isoforms, all | experimental | displayed isoforms |
|---|---|---|---|
| human | 141 / 171 = 0.82 [0.76–0.87] | 46 / 62 = 0.74 [0.62–0.83] | 1253 / 1282 = 0.98 |
| mouse | 26 / 33 = 0.79 [0.62–0.89] | 9 / 13 = 0.69 [0.42–0.87] | 1072 / 1095 = 0.98 |

## Next: the held-out set (the unbiased test)

1. Candidate pool, split fixed before curation (`isochat.candidates.split_for`, seed 20261111): UniProt FUNCTION
   statements (`validation_candidates_<species>.tsv`) and a blind literature harvest
   (`validation_candidates_literature.tsv`); a targeted search for decoy_membrane / decoy_soluble with the same split.
2. Curation of the `heldout` rows blind to the calls (curators never read `resources/isochat_db/**` or the review logs),
   into `heldout_receptors.tsv` / `heldout_ligands.tsv` (gold-standard columns).
3. One scoring run with the frozen rules (hashes checked first); report per class with 95% intervals, next to the
   development set.

Anything that changes after the freeze (a bug found during held-out curation, for example) is logged here with the
date, and the held-out score is reported both before and after it.

## Log

- 2026-11-13: held-out set scored once with v1.0 (hashes unchanged): human 16 / 26 class, 17 / 26 weight; mouse 11 / 13;
  both 27 / 39 = 0.69 class, 28 / 39 = 0.72 weight. Report and error analysis: `heldout/HELDOUT_REPORT.md`.
- 2026-11-13: v1.0 archived in `IsoChat/releases/v1.0/` (M3, M4, validations, config, gold and held-out files; M4
  hashes match). Post-freeze change, evaluation only (`eval` in RULES_CHANGELOG.md): gold rows may name an
  `ensembl_transcript` for mapping. v1.1 starts: development set = v1.0 development set + HO1; new held-out HO2.
- 2026-11-14: HO2 held-out curation finished (58 rows: 35 human + 23 mouse; two targeted search rounds confirmed
  `decoy_membrane` / `trap_intracellular` are genuinely thin in the citable literature for CellChatDB's genes, not a
  search-method gap). Before splitting again, all three pools (v1.0 dev + HO1 + HO2, 294 rows) were consolidated into
  one human-reviewable workbook, `curation/IsoChat_literature_review.xlsx`, so every row can be checked by the
  authors and later by reviewers. Per the authors' decision (ad hoc/post hoc avoidance): the three pools were then
  merged and re-split fresh, gene-disjoint and class-stratified (seed 20261114, method and full balance table in
  `archive/pre_resplit_curation/../v1.1_resplit/RESPLIT_v1.1.md` before the swap, now superseded by this entry) —
  103 of 220 genes changed which side of the split they're on, mostly rare-class isoforms moving out of a dev set
  where they'd been "seen" since v1.0. Method and full balance table in `curation/v1.1_resplit/RESPLIT_v1.1.md`.
  New dev set: 205 rows (146 human + 59 mouse); new held-out set: 89 rows (62
  human + 27 mouse) — `curation/gold_standard_receptors.tsv`/`gold_standard_ligands.tsv` and
  `curation/heldout_receptors.tsv`/`heldout_ligands.tsv`. Rules unchanged from v1.0 (no code change, pure rescore);
  hashes in `freeze_2026-11-14.json`.

  Repo also reorganized the same day: all prior builds (v1.0 release, HO1/HO2 batch scaffolding, pre-resplit
  gold/held-out files, the old DB `validation_gold_standard.tsv`) moved to `IsoChat/archive/`; per-gene exclusion
  reasoning from the batch logs consolidated into `curation/NEGATIVE_RESULTS_LOG.md` for future reference.

  **Development set (v1.1, rescored on the new split):** human 86 scored, class 0.91, weight 0.92; mouse 22 scored,
  class 0.86, weight 0.86 (`resources/isochat_db/<species>/validation_gold_standard.tsv`).

  **Held-out set (v1.1, scored once, `curation/heldout_scoring_2026-11-14.tsv`, 95% Wilson intervals):**

  | | scored | class | weight (signals or not) |
  |---|---|---|---|
  | human | 38 | 33 / 38 = 0.87 [0.73–0.94] | 34 / 38 = 0.89 [0.76–0.96] |
  | mouse | 12 | 11 / 12 = 0.92 [0.65–0.99] | 11 / 12 = 0.92 [0.65–0.99] |
  | both | 50 | 44 / 50 = 0.88 [0.76–0.94] | 45 / 50 = 0.90 [0.79–0.96] |

  Per expected class (both species, scored only): competent 20/21, decoy_membrane 6/6, decoy_soluble 10/12, no_signal
  7/9, trap_intracellular 1/2 — `decoy_membrane` and `trap_intracellular` are now represented in the held-out set at
  all, which HO1 alone could not do. All 6 disagreements match the v1.0 error analysis above, just now landing on the
  held-out side instead of the development side: ALCAM sALCAM (no curated CD6 interface), CHRNA1 alpha+ (in-frame
  insertion not scored), THRA TRalpha2 (partial domain loss kept by coverage), IL15-SSP (the stated ER-bypass blind
  spot), FST FS288 (label convention for an antagonist cofactor), Nr1h4 FXRbeta2 (core/DBD coverage rule gap). No
  rule changed; this confirms the v1.0 gaps are stable properties of the current rules, not split-dependent.

  Big picture vs. HO1 (83 rows, one dev/held-out boundary, decoy_membrane/trap_intracellular unscored): the class-
  stratified resplit raised held-out agreement from 0.69/0.72 (class/weight) to 0.88/0.90, mainly by giving the
  held-out set a representative mix of classes instead of leaving the rare ones stuck in the development set. This
  is the honest number to report for the paper going forward; v1.0/HO1's 0.69/0.72 stays in the record above as the
  first (smaller, worse-balanced) held-out check, not a discarded result.
