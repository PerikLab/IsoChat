# Secretion / membrane modes — literature curation (overrides for `isochat.modes`)

IsoChat derives each CellChatDB gene's mode automatically (UniProt subcellular location per molecule with
ECO codes, Signal / TM / GPI features, predicted topology of the reference protein, CellChatDB annotation).
Genes the rules cannot settle are listed in `secretion_candidates_human.tsv` (`literature_reason`). The curated
table overrides the automatic mode and is cited in the paper (Methods + Supplementary Table), so every row needs
verified primary references.

Why it matters: the mode decides which hallmark an isoform must keep to stay competent (secreted ligand ->
signal peptide; contact ligand / receptor -> membrane anchor) and whether a soluble form arising by **splicing**
(visible to isoform quantification, so IsoChat can model it) or only by **shedding / processing** (invisible at
the transcript level) exists.

## Output file `secretion_modes_curated_<part>.tsv` (tab-separated, header row)

```
gene  mouse_gene  side  mode  active_forms  soluble_origin  shedding_protease  splice_isoform  soluble_function  pmids  summary  confidence
```

| column | values |
|---|---|
| `gene` | human symbol as in the candidate list |
| `mouse_gene` | mouse symbol only if not the capitalised human one (e.g. `Kitl` for KITLG, `Fasl`); else empty |
| `side` | ligand / receptor / ligand+receptor (copy) |
| `mode` | `secreted` (classical, signal peptide), `secreted_unconventional` (leaderless: inflammasome / gasdermin pore, direct translocation, secretory autophagy, exosomes), `membrane` (acts only by contact), `membrane_and_soluble` (membrane form + an active soluble form), `membrane_gpi`, `ecm`, `intracellular` (does not act outside the cell), `small_molecule` |
| `active_forms` | `soluble` / `membrane` / `both` — which form(s) signal through the CellChatDB receptor |
| `soluble_origin` | `splicing` / `processing` (shedding, protease, GPI cleavage) / `both` / `none` |
| `shedding_protease` | e.g. ADAM17, ADAM10, MMP, plasmin, GPI-PLD; empty if none |
| `splice_isoform` | UniProt isoform accession(s) or exon description of the spliced soluble / membrane form (e.g. `P21583-2 (KL-2, lacks exon 6 cleavage site)`) |
| `soluble_function` | for receptors and receptor-like ligands: `decoy` (binds ligand, blocks), `agonist` (trans-signalling, e.g. sIL-6R + gp130), `both`, `unknown`; `na` for plain ligands |
| `pmids` | `;`-separated PubMed IDs of primary papers supporting mode / origin / function (each verified) |
| `summary` | one line in your own words |
| `confidence` | `high` (direct experimental evidence) / `medium` (indirect or conflicting; explain in summary) |

Rules: verify every PMID (fetch metadata/abstract; the claim must be there); prefer primary papers; reviews may
guide the search but are not cited alone. When the automatic mode is right, still add the row (with references)
— the paper reports agreement. When unsure, say so in `summary` and use `medium`.


## Isoform-level locations (`isoform_locations_curated.tsv`, decision D3, minimal; 2026-11-12)

Literature exceptions at the isoform level: an isoform whose location the rules cannot see (for example an
ER-retained form with an intact signal peptide). Columns: `species`, `gene`, `tx_id_base` (Ensembl stable IDs without
version, `;`-separated), `location`, `class` (an IsoChat class), `pmids`, `note`. They set the final `class` in M4
(`evidence = curated_literature`); `rule_class` and the validations are unchanged. One primary paper per row; rows
are checked by the authors (AI-assisted retrieval, disclosed in Methods).
