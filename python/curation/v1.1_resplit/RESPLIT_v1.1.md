# v1.1 resplit — one pool, fresh 70/30 (2026-11-14)

## Why

The v1.0 development set (153 rows) was built and refined first; the held-out sets were curated blind afterwards
(HO1, 83 rows, scored once 2026-11-13; HO2, 58 rows, just finished via systematic harvest + two targeted rounds).
`decoy_membrane` and `trap_intracellular` turned out thin or empty in both held-out sets even after three different
search strategies — not a search failure, just a real property of the citable literature for CellChatDB's genes.
Per the authors' decision: merge all three pools (dev + HO1 + HO2 = 294 rows) and cut one fresh, class-stratified
70/30 split, so every class lands in both the new dev and the new held-out set roughly in proportion to how common
it actually is — rather than leaving the rare classes stuck wherever they happened to be first curated.

## Method

1. All 294 curated rows (`gold_standard_receptors/ligands.tsv`, `heldout_receptors/ligands.tsv`,
   `heldout2_receptors/ligands.tsv`) pooled into one table — the same table reviewable in
   `curation/IsoChat_literature_review.xlsx`.
2. Grouped by (species, gene) — **every isoform of a gene stays on the same side of the split** (gene-disjoint,
   same principle used throughout this project for blind curation), so a rule can't see one isoform of a gene in
   training and be tested on a different isoform of that same gene.
3. Each gene group's "primary class" = the most common class among its own rows (ties broken alphabetically).
4. Processed one (species, primary class) stratum at a time, rarest class first (so rare classes get placed before
   the row budget skews), gene groups shuffled with a fixed seed (**20261114**) and assigned greedily to whichever
   side (dev/held-out) keeps that class's running dev-fraction closest to 70%.
5. Written out in the existing schema, split by role: `gold_standard_receptors.tsv` / `gold_standard_ligands.tsv`
   (new dev, 205 rows: 134 + 71) and `heldout3_receptors.tsv` / `heldout3_ligands.tsv` (new held-out, 89 rows: 59 +
   30) — named `heldout3` here to avoid colliding with the live `heldout_*`/`heldout2_*` files until this is
   confirmed and swapped in.

**This folder (`curation/v1.1_resplit/`) is a proposal, not yet live.** Swapping it in means overwriting the frozen,
hash-verified `gold_standard_*.tsv` and `heldout_*.tsv` that `freeze_2026-11-13.json` covers, and re-running
`validate_gold()` / a scoring pass against the new held-out set — worth a one-line go-ahead before doing that,
since it also means re-opening the freeze (a new `freeze_2026-11-14.json` and a `FREEZE.md` log entry would follow).

## Resulting class balance (rows, dev vs. held-out)

| class | human dev | human held | human dev% | mouse dev | mouse held | mouse dev% |
|---|---|---|---|---|---|---|
| competent | 52 | 22 | 70% | 21 | 10 | 68% |
| decoy_soluble | 30 | 12 | 71% | 13 | 6 | 68% |
| decoy_membrane | 9 | 5 | 64% | 5 | 3 | 62% |
| trap_intracellular | 6 | 3 | 67% | 7 | 3 | 70% |
| loss_of_function | 33 | 13 | 72% | 10 | 3 | 77% |
| ligand_antagonist | 8 | 3 | 73% | 1 | 1 | 50% |
| soluble_agonist | 1 | 1 | 50% | 1 | 0 | 100% |
| membrane_only | 2 | 1 | 67% | 1 | 1 | 50% |
| secreted_only | 4 | 1 | 80% | 0 | 0 | — |
| non_coding | 0 | 1 | 0% | 0 | 0 | — |
| unresolved | 1 | 0 | 100% | 0 | 0 | — |
| **species total** | **146** | **62** | **70%** | **59** | **27** | **69%** |

Overall: **205 dev / 89 held-out = 69.7% / 30.3%**, right on the 70/30 target. Every class with >=8 rows total lands
within 62-80% dev (i.e. within about +/-10 points of 70%) — as close to balanced as whole-gene allocation allows.
The singleton classes (non_coding n=1, unresolved n=1 human; soluble_agonist n=1-2) can't be meaningfully split and
just land wherever the seeded shuffle puts their one gene.

**103 genes (out of 220) changed which side of the split they're on** compared to the old dev/HO1/HO2 boundaries —
listed in `genes_changed_pool.tsv` (species, gene, old pool, new split) for the audit trail. Most of the movement is
exactly the intended effect: dev-set genes with rare classes (decoy_membrane, trap_intracellular, secreted_only,
membrane_only) that were previously 100% "seen" now have some of their isoforms moved into the new held-out set.

## Before applying

- Any reviewer correction made on `IsoChat_literature_review.xlsx` (class changes, exclusions) should be applied to
  the source `gold_standard_*`/`heldout_*`/`heldout2_*` files and this resplit re-run from a clean pool, rather than
  patched into `v1.1_resplit/` by hand — the split is a deterministic function of the pool, so re-running it is
  cheap and avoids the two drifting apart.
- Confirm before swapping in: this changes what "dev" and "held-out" mean for v1.1, invalidates v1.0's freeze
  (already archived in `releases/v1.0/`, unaffected), and queues a fresh scoring run (reported next to HO1's score
  in `HELDOUT_REPORT.md`, same as before).
