# IsoChat gold standard — literature-curated isoforms (validation set, Fig. 2)

Purpose: an independent set of splice isoforms of CellChatDB genes whose signalling behaviour was tested
experimentally. IsoChat's deterministic rules (A: per-family domain presence + HMM model coverage;
B: functional-residue completeness) are scored against it (sensitivity / specificity per class).
The set is curated **without looking at IsoChat's calls**, so it must be built from the literature only.

## Scope

- Genes: CellChatDB v2 (CellChat 2.2.0) ligands, receptors, co-receptors, agonists/antagonists.
  Human list: `resources/annotation/homo_sapiens/cellchat_roles.tsv` (column `gene`, `roles`).
  Mouse isoforms are welcome when the experiment was done in mouse (use the mouse symbol, species `mus_musculus`).
- One row = one specific isoform of one gene, tested in at least one primary experimental paper.
- Include **positive controls** (non-canonical isoforms that DO signal, e.g. alternative ligand isoforms with
  intact receptor binding, receptor isoforms with altered ligand specificity) as well as negatives.
  Without positives the specificity of the rules cannot be measured.

## Classes (`class` column; use exactly these labels)

| class | meaning | example |
|---|---|---|
| `competent` | alternative isoform that signals classically (may differ in affinity/specificity/matrix binding) | VEGFA-121, FGFR2-IIIb |
| `decoy_soluble` | secreted receptor (or binding-protein) isoform that binds ligand and blocks signalling | sFLT1, soluble IL4R |
| `soluble_agonist` | secreted receptor isoform that enables/does trans-signalling | soluble IL6R (alt. spliced form) |
| `decoy_membrane` | membrane isoform that binds ligand but does not signal / acts dominant-negative | TrkB-T1 (NTRK2), MPL-K |
| `ligand_antagonist` | ligand isoform that binds the receptor and antagonises | VEGFA-165b, IL4δ2 |
| `trap_intracellular` | ligand/receptor isoform retained intracellularly (no SP / ER-retained / nuclear) that does not reach the cell surface or medium; binding intact or untested, retention topogenic (see the trap criterion below) | IL15 short-signal-peptide isoform (if supported), icIL-1Ra (IL1RN) |
| `membrane_only` | ligand normally shed/secreted whose isoform stays membrane-bound but still signals by contact | KITLG KL-2 (lacks cleavage site) |
| `secreted_only` | ligand normally membrane-anchored whose isoform is secreted and active | CSF1 secreted isoform |
| `loss_of_function` | isoform that cannot bind partner / no activity, not shown to act as a decoy | — |

**Decoy criterion (agreed 2026-11-11, applies to every row, development and held-out).** `decoy_soluble` and
`decoy_membrane` require that the isoform **binds the ligand**: binding shown, or untested with the ligand-binding
module intact. An isoform that inhibits signalling without binding the ligand (for example by associating with the
full-length receptor, or retained in the ER) is `loss_of_function`, whatever its dominant-negative effect
(review: `gold_standard_misses_review.md`, rounds 4a / 4b).

**Trap criterion (agreed 2026-11-12, applies to every row, development and held-out).** `trap_intracellular` means an
isoform that is **intact (or untested with its binding / core module intact)** and is kept inside the cell for a
**topogenic** reason: signal peptide or signal anchor lost or replaced, an ER-retention signal, or nuclear routing. An
isoform that is retained because it is **misfolded**, or that **cannot bind its partner**, is `loss_of_function`, with
the retention recorded in `notes`. The criterion applies to **ligands and receptors** alike: a receptor isoform that is
intact except for the lost signal peptide / signal anchor (so it cannot reach the surface) is `trap_intracellular` by
design; a receptor isoform that has also lost ligand binding or its signalling module is `loss_of_function`. (The
alternative, every intracellular receptor isoform = `loss_of_function`, was rejected by the authors on 2026-11-12;
review: `gold_standard_misses_review.md`, rounds 3 / 4b.)

## Identifiers (most important for mapping)

Mapping to Ensembl transcripts is done later **by protein sequence**, so give, in order of preference:

1. `uniprot_isoform` — UniProtKB isoform accession (`P17948-2`). Check the entry's "Sequence & Isoforms"
   section (e.g. `https://rest.uniprot.org/uniprotkb/P17948.txt`, block `CC   -!- ALTERNATIVE PRODUCTS`) and
   match the paper's isoform name / exon structure / length to the UniProt isoform.
2. `refseq` — RefSeq mRNA/protein accession used in the paper (NM_/NP_/XM_), if stated.
3. `exon_structure` — always fill: what differs from canonical (e.g. "exon 6 skipped (TM exon)",
   "intron 13 retention -> stop before TM", "alt. last exon, 31 aa unique C-term").
4. `aa_length` — length of the isoform protein if known.

## Columns (`gold_standard_<part>.tsv`, tab-separated, UTF-8, header row)

```
species  gene  isoform_name  uniprot_isoform  refseq  exon_structure  aa_length  class  mechanism  evidence_type  pmids  confidence  notes
```

- `mechanism`: one short line in your own words (no quotes from papers).
- `evidence_type`: `binding` / `signalling_assay` / `in_vivo` / `structural` / `expression_only` (comma-separated).
  `expression_only` rows (isoform detected but not tested) are NOT gold standard — leave them out.
- `pmids`: semicolon-separated PubMed IDs of the PRIMARY papers that tested the isoform (reviews may be used to
  find them, but cite the primary paper). Every PMID must be verified (title/abstract fetched, the isoform and the
  claim are in it). Never write a PMID from memory without checking it.
- `confidence`: `high` = the isoform itself was expressed and tested functionally; `medium` = indirect
  (e.g. endogenous isoform knockdown, binding only); drop anything weaker. Exception (authors, 2026-11-12): `low` is
  kept for RANK-c, whose class is assigned by elimination and stated as such in its `notes`.

## Search strategy (record what you actually did in `gold_standard_<part>_methods.md`)

PubMed queries per gene family, e.g. `("soluble" OR "splice variant" OR "alternative splicing" OR "isoform")
AND (<gene> OR <aliases>) AND (decoy OR antagonist OR "dominant negative" OR secreted OR truncated)`,
plus UniProt isoform comments (they often cite the primary paper). Record queries, dates, numbers screened/kept.
