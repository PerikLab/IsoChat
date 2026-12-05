# IsoChat database: all matrices

The complete IsoChat databases of the paper (human Ensembl/GENCODE 98-116, mouse 98-116), as built by the Python
package in `python/`. The R package ships only the tables it reads at run time (`inst/extdata/isochat_db/`:
`manifest.json`, `transcripts.tsv.gz` = M0, `m4_classes.tsv.gz` = M4, `genes.tsv.gz`); this folder holds every table:

| File | Content |
|---|---|
| `transcripts.tsv.gz` | M0: release catalogue, every transcript record of all genes over all releases |
| `isoforms.tsv.gz` | transcripts of CellChatDB genes: biotype, tags, protein MD5, releases |
| `proteins.tsv.gz`, `sequences.fa.gz` | unique protein sequences of CellChatDB genes (keyed by MD5) |
| `m1_matches.tsv.gz` | M1: raw evidence per protein (InterPro, Phobius, SignalP 6, TMbed, UniProt features) |
| `m2_elements.tsv.gz` | M2: elements of the reference protein that each isoform keeps |
| `m3_binary.tsv.gz` | M3: pass / fail of the elements each gene's role requires, binding basis |
| `m4_classes.tsv.gz` | M4: class per transcript with reason codes, rule class and UniProt evidence |
| `genes.tsv.gz` | CellChatDB genes: roles, reference protein, secretion mode, curation |
| `validation_gold_standard.tsv` | calibration set scored against the rules |
| `validation_uniprot.tsv` | UniProt isoform-level locations against the rule classes |
| `catalog_stats_*.json` | release-catalogue statistics |

The held-out test set and its scoring are in `python/curation/` (`heldout_*.tsv`, `heldout_scoring_2026-11-14.tsv`).
