# IsoChat

**Isoform-resolved cell–cell communication: an add-on to [CellChat](https://github.com/jinworks/CellChat).**

Gene-level communication inference counts every transcript of a ligand or receptor gene as signal. A transcript that encodes a soluble decoy receptor, a receptor without its signalling module or a ligand that is never secreted counts the same as the transcript of the canonical protein. IsoChat assigns every transcript of a CellChatDB gene to a signalling-competence class and gives CellChat the class-weighted sum of a gene's isoforms instead of the plain sum. The classes come from protein domains, membrane topology, signal peptides and binding interfaces.

CellChatDB, CellChat's communication model and its permutation test stay unchanged. This means that:

- every CellChat function works on the result;
- single-cell and spatial CellChat are both supported;
- every change in an inferred interaction can be traced to the isoforms that carry it.

| Class | Meaning | Default weight |
|---|---|---|
| `competent` | keeps every element its gene's role needs | 1 |
| `no_signal` | binding interface, ligand core, required signal peptide or signalling module lost | 0 |
| `decoy_soluble` | receptor without its membrane anchor that still binds; curated secreted inactive ligands | 0 |
| `decoy_membrane` | membrane receptor that binds but lacks its signalling module | 0 |
| `trap_intracellular` | binds and signals but is not exported (signal peptide or signal anchor lost) | 0 |
| `non_coding` | no open reading frame, NMD target, retained intron | 0 |
| `unresolved` | incomplete coding model, no reference protein, or not assigned to one isoform | 1 |

The precomputed IsoChat database covers 1,440 human and 1,488 mouse CellChatDB genes across Ensembl releases 98–116 (GENCODE 32–50 and M21–M39). It is installed with the package, and the release of a dataset is detected from its transcript IDs.

## Installation

```r
install.packages("remotes")
remotes::install_github("PerikLab/IsoChat")
```

This installs CellChat from GitHub (`jinworks/CellChat`) and the Bioconductor dependencies if they are missing. Tested with R 4.5.2, Seurat 6.0.1 and CellChat 2.2.0.9001 (GitHub) on macOS (Apple silicon). No special hardware is needed; 16 GB RAM is enough for the tutorials. A typical installation, with CellChat already present, takes a few minutes.

## Quick start

```r
library(Seurat); library(CellChat); library(IsoChat)

# isoform x cell counts with Ensembl transcript IDs (e.g. IsoCaller-fry output, see the tutorials)
seu <- isochat_seurat_from_isocaller("path/to/sample", project = "sample")
# ... QC, clustering and annotation as usual -> seu$cell_type

run_cellchat <- function(cc) {
  cc <- subsetData(cc, features = isochat_signaling_features(cc))
  cc <- identifyOverExpressedGenes(cc)
  cc <- identifyOverExpressedInteractions(cc)
  cc <- computeCommunProb(cc, type = "truncatedMean", trim = 0.1)
  cc <- filterCommunication(cc, min.cells = 10)
  cc <- computeCommunProbPathway(cc)
  aggregateNet(cc)
}
classic <- run_cellchat(createCellChatClassic(seu, db = CellChatDB.human, group.by = "cell_type"))
iso     <- run_cellchat(createIsoChat(seu, db = CellChatDB.human, group.by = "cell_type"))   # release detected

cmp <- isochat_compare(classic, iso)       # every edge: probabilities, p-values, log2(IsoChat / CellChat)
```

- `createIsoChat(mode = "decoy")` adds decoy isoforms as CellChat antagonists and co-inhibitory receptors.
- `AdjustSignalling()` adds a tissue-wide soluble-decoy sink and intracellular traps.
- `isochat_isoform_pairs()` and `isochat_isoform_role_heatmap()` show which ligand and receptor isoforms carry each pathway.

## Tutorials (`vignettes/`)

- `vignettes/scRNA-seq/`: a full scFAST-seq PBMC run. It downloads the public demo, then goes from FASTQ (IsoCaller-fry) through doublet removal and clustering to IsoChat.
- `vignettes/Spatial/`: mouse brain, SiT (Visium + Nanopore). The spots are deconvolved into in-silico cells with codeconv, then spatial CellChat and IsoChat run on them (interaction range 100 µm).

## Repository

| Folder | Contents |
|---|---|
| `R/`, `NAMESPACE`, `DESCRIPTION` | the R package. `R/*.R` is generated from the development notebook by `tools/build_r_package.py` |
| `inst/extdata/isochat_db/` | the IsoChat database read at run time (classes, transcript catalogue, gene modes) |
| `python/` | the database builder: references, protein evidence, rules, validation |
| `vignettes/` | tutorials (Jupyter notebooks) |
| `manuscript/` | one notebook per dataset that reproduces every figure and number of the paper |

Data are not stored here. Each notebook downloads its input from GEO, SRA, Zenodo or the vendors' public datasets.

## Citation

Perik-Zavodskaia O., Perik-Zavodskii R., Alrhmoun S., Vasilev E., Sennikov S. IsoChat enables isoform-resolved analysis of cell–cell communication in single-cell and spatial transcriptomes (submitted).

## Licence

MIT (`LICENSE.md`).
