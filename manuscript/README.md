# Manuscript notebooks

These notebooks reproduce the figures and numbers of the IsoChat paper. There is one folder per dataset: `pbmc/`, `placenta/` and `brain/`.

Data are not stored in the repository. Each notebook has a **Data** cell near the top that downloads the inputs it needs from Zenodo into the relative paths the notebook reads. Files that are already present are skipped. Open and run each notebook from its own folder, which is the Jupyter default.

> **Zenodo record pending.** Every Data cell contains `ZENODO_RECORD = "TODO"`. Set it to the record number once the record is published. A Data cell stops with a message only if one of its files is missing.

## Requirements

- **R ≥ 4.3** with IRkernel and the IsoChat package: `remotes::install_github("PerikLab/IsoChat")`, which also installs CellChat.
  - Also needed: Seurat 5, BPCells, harmony, ComplexHeatmap, hdf5r, viridis, reshape2 and png.
  - The paper used R 4.5.2, Seurat 5.4.0 and CellChat 2.2.0.
  - The IsoChat database is installed with the package, so the notebooks do not download it.
- **Python ≥ 3.10** with numpy, scipy, pandas, h5py, pyyaml and matplotlib, plus:
  - scanpy ≥ 1.10 and anndata for `Scrubblet.ipynb`;
  - [codeconv](https://pypi.org/project/codeconv/) for `CoexpressDeconvolve.ipynb` (`SiT_prepare.ipynb` also takes its housekeeping-gene list from codeconv);
  - Pillow for `SiT_prepare.ipynb`;
  - the IsoChat Python package in `python/` for the two `*_prepare.ipynb` notebooks. In a checkout of this repository it is found automatically.

## Notebooks, in run order

Each notebook can also be run on its own. Its Data cell downloads the outputs of the notebooks before it.

### `pbmc/`: human PBMC, ONT + PIPseq (Doyle et al., two donors)

1. **`Doyle_PBMC_prepare.ipynb`** (Python)
   - Converts the authors' Bambu quantification (Ensembl 113) into IsoCaller-style isoform matrices with the Ensembl 113 annotation, and detects the release.
   - Writes `ONT/Doyle_PBMC/IsoChat_input/PBMC{1,2}/`: `filtered_isoform_matrix/`, `isoform_annotation.tsv.gz`, `barcode_counts.tsv.gz` and `conversion_report.json`.
2. **`Scrubblet.ipynb`** (Python)
   - Scrublet doublet calls on gene-level counts.
   - Writes `singlets_isoform_matrix/` next to each `filtered_isoform_matrix/`, plus `Python_Scrublet_Results.csv` and `scrublet_plots/`.
   - The notebook also lists the scFAST-seq demo sample (`scFAST-seq/PBMCs_2`). That sample is not part of the paper and is skipped when absent.
3. **`PBMC_Seurat.ipynb`** (R)
   - Analysis steps:
     - isoform filter (≥ 30 cells), `RNA` = Σ isoforms (BPCells), QC, SCTransform + Harmony, clustering, markers and annotation;
     - classic CellChat vs IsoChat vs `AdjustSignalling()`, both donors pooled;
     - isoform-level pathway maps;
     - known isoform programs.
   - Writes:
     - `PBMC_clusters_raw.jpeg` and `PBMC_clusters.jpeg` (UMAP), `PBMC_DotPlot_Ladder.jpg` (marker dot plot), `PBMC_Markers_All.csv` and `PBMC_Markers_Top10.csv`;
     - `PBMC_global_classic_vs_isochat_{outgoing,incoming}.jpeg` (chemokine and cytokine pathways, IsoChat vs CellChat);
     - `PBMC_global_signalingRole_{outgoing,incoming}.png` (signalling roles, CellChat and IsoChat);
     - `PBMC_global_classic_vs_adjusted_{outgoing,incoming}.jpeg` (IsoChat after `AdjustSignalling()`);
     - `PBMC_IsoChat_maps/<pathway>_isoform_pairs.csv` and `_isoform_roles.pdf` for every pathway;
     - `PBMC_IsoChat_maps/known_isoforms/`: `isoform_shares.csv`, `cellchat_input.csv` and `Fig4_fgh_known_isoforms.pdf` (**Fig. 4f–h**);
     - caches: `BPCells/`, `PBMC_seurat_list.rds`, `PBMC_clusters.rds`, `PBMC_integrated.rds` and `PBMC_cellchat_global.rds`.

### `placenta/`: mouse placenta E12.5, scFAST-seq, syngeneic vs semi-allogeneic

1. **`Placenta_IsoChat.ipynb`** (R)
   - Analysis steps:
     - IsoCaller-fry isoform matrices (GRCm39, Ensembl 115) with the cell annotation of the published analysis;
     - overview plots;
     - classic CellChat vs IsoChat per condition, with at most 300 cells per cell type and condition;
     - isoform maps of the chemokine and cytokine pathways;
     - known isoform programs;
     - Semi-Allo vs Syn comparison.
   - Writes to `IsoChat_maps/`:
     - `placenta_umap_{cell_type,sample,origin}.jpeg`, `placenta_dotplot.jpeg`, `placenta_cell_type_composition.jpeg` and `placenta_cell_type_counts.csv`;
     - `cellchat_cells.csv` (the downsampled cells);
     - `<condition>/<pathway>_isoforms_dotplot.jpeg`, `_isoform_pairs.csv` and `_isoform_roles.pdf`;
     - `known_isoforms/`: `isoform_shares.csv`, `cellchat_input.csv` and `Fig6_ghi_known_isoforms.pdf` (**Fig. 6g–i**);
     - `comparison/`: `pathways_semiallo_vs_syn_{CellChat,IsoChat}.csv`, `diff_semiallo_vs_syn_{CellChat,IsoChat}.png` and `delta_{isochat,cellchat}_{outgoing,incoming}.jpeg`.
   - Caches, written next to the notebook: `Placenta_E12.5_isochat_input.rds` and `Placenta_E12.5_cellchat_classic_vs_isochat.rds`.

### `brain/`: mouse brain, SiT (Visium + Nanopore; Lebrigand et al., section CBS1)

1. **`SiT_prepare.ipynb`** (Python)
   - Detects the GENCODE release of the deposited SiT isoform matrix (M24).
   - Converts section CBS1 to Space Ranger layout with isoform features. Housekeeping genes are kept as gene-level rows, and the isoform annotation is stored inside the h5.
   - Gives the H&E images a white background.
   - Writes `Mouse Brain/`: `filtered_feature_bc_matrix.h5`, `spatial/` and `conversion_report.tsv`.
2. **`CoexpressDeconvolve.ipynb`** (Python)
   - Runs the default codeconv pipeline on the isoform features to turn spots into in-silico cells.
   - Writes `slice_Mouse Brain/` (`deconvolved/` and `run_summary.json`) and `figures/`.
3. **`Seurat Spatial.ipynb`** (R)
   - Analysis steps:
     - in-silico cells with `RNA` = Σ isoforms (BPCells);
     - clustering, markers and annotation;
     - co-localisation;
     - spatial classic CellChat vs IsoChat with the same spatial settings;
     - isoform-level pathway maps;
     - known isoform programs.
   - Writes:
     - `CoDeconvClusters.jpeg`, `CoDeconvSpatialClusters.jpeg`, `CoDeconvDotPlot.jpeg`, `spatial_colocalization_heatmap.png` and `all_cluster_markers.csv`;
     - `CellChat_vs_IsoChat_signalingRole_{outgoing,incoming}.png`;
     - `CellChat_vs_IsoChat_edges.csv` and `CellChat_vs_IsoChat_edges_heatmap.png`;
     - `CellChat_vs_IsoChat_pathways.csv` and `CellChat_vs_IsoChat_pathways_heatmap.png`;
     - `IsoChat_maps/<pathway>_isoform_pairs.csv` and `_isoform_roles.pdf`;
     - `IsoChat_maps/known_isoforms/`: `isoform_shares.csv`, `cellchat_input.csv` and `Fig8_ij_known_isoforms.pdf` (**Fig. 8i,j**);
     - caches: `codeconv_counts_bpcells/`, `codeconv_rna_bpcells/`, `seurat_codeconv.rds`, `cellchat_codeconv.rds` and `isochat_codeconv.rds`.

Figure panels are given as they are labelled in the notebooks.

## Input files (Zenodo record)

The table lists every file in the record and where its Data cell puts it, relative to the dataset folder.

- Sizes are in MB (10⁶ bytes) as uploaded.
- Each `.tar.gz` holds the content of its destination folder at the top level (`tar -czf <file> -C <folder> .`). An archive with a single top-level folder also works.
- Total: about 800 MB.

| File | Size (MB) | Destination | Read by | Content |
|---|---:|---|---|---|
| `pbmc_Doyle_PBMC1_filtered_isoform_matrix.tar.gz` | 109.3 | `pbmc/ONT/Doyle_PBMC/IsoChat_input/PBMC1/filtered_isoform_matrix/` | `Scrubblet` | isoform × barcode matrix (10x MEX), output of `Doyle_PBMC_prepare` |
| `pbmc_Doyle_PBMC2_filtered_isoform_matrix.tar.gz` | 115.0 | `pbmc/ONT/Doyle_PBMC/IsoChat_input/PBMC2/filtered_isoform_matrix/` | `Scrubblet` | as above |
| `pbmc_Doyle_PBMC1_singlets_isoform_matrix.tar.gz` | 88.5 | `pbmc/ONT/Doyle_PBMC/IsoChat_input/PBMC1/singlets_isoform_matrix/` | `PBMC_Seurat` | singlet barcodes only, output of `Scrubblet` |
| `pbmc_Doyle_PBMC2_singlets_isoform_matrix.tar.gz` | 85.4 | `pbmc/ONT/Doyle_PBMC/IsoChat_input/PBMC2/singlets_isoform_matrix/` | `PBMC_Seurat` | as above |
| `pbmc_Doyle_PBMC1_isoform_annotation.tsv.gz` | 3.7 | `pbmc/ONT/Doyle_PBMC/IsoChat_input/PBMC1/isoform_annotation.tsv.gz` | `Scrubblet`, `PBMC_Seurat` | Ensembl 113 annotation of the features |
| `pbmc_Doyle_PBMC2_isoform_annotation.tsv.gz` | 3.5 | `pbmc/ONT/Doyle_PBMC/IsoChat_input/PBMC2/isoform_annotation.tsv.gz` | `Scrubblet`, `PBMC_Seurat` | as above |
| `CellChatDB.human.rds` | 2.1 | `pbmc/cellchatdb/CellChatDB.human.rds` | `PBMC_Seurat` | CellChatDB, exported unchanged from CellChat 2.2.0 (commit 623f48f) |
| `placenta_E12.5_Syn_filtered_isoform_matrix.tar.gz` | 251.4 | `placenta/E12.5 Syn/filtered_isoform_matrix/` | `Placenta_IsoChat` | IsoCaller-fry isoform matrix (10x MEX, GRCm39 / Ensembl 115) |
| `placenta_E12.5_Syn_isoform_annotation.tsv.gz` | 5.0 | `placenta/E12.5 Syn/isoform_annotation.tsv.gz` | `Placenta_IsoChat` | isoform annotation |
| `placenta_E12.5_Syn_metadata.csv` | 3.3 | `placenta/E12.5 Syn/metadata.csv` | `Placenta_IsoChat` | cell annotation of the published analysis (singlets, QC, `CellType`, `CellTypeDeep`) |
| `placenta_E12.5_Syn_origin.csv` | 0.8 | `placenta/E12.5 Syn/origin.csv` | `Placenta_IsoChat` | maternal or fetal origin per cell |
| `placenta_E12.5_Syn_umap.csv` | 0.9 | `placenta/E12.5 Syn/umap.csv` | `Placenta_IsoChat` | UMAP coordinates of the published analysis |
| `placenta_E12.5_Semi-Allo_filtered_isoform_matrix.tar.gz` | 56.9 | `placenta/E12.5 Semi-Allo/filtered_isoform_matrix/` | `Placenta_IsoChat` | as for Syn |
| `placenta_E12.5_Semi-Allo_isoform_annotation.tsv.gz` | 5.0 | `placenta/E12.5 Semi-Allo/isoform_annotation.tsv.gz` | `Placenta_IsoChat` | as for Syn |
| `placenta_E12.5_Semi-Allo_metadata.csv` | 1.9 | `placenta/E12.5 Semi-Allo/metadata.csv` | `Placenta_IsoChat` | as for Syn |
| `placenta_E12.5_Semi-Allo_origin.csv` | 0.4 | `placenta/E12.5 Semi-Allo/origin.csv` | `Placenta_IsoChat` | as for Syn |
| `placenta_E12.5_Semi-Allo_umap.csv` | 0.5 | `placenta/E12.5 Semi-Allo/umap.csv` | `Placenta_IsoChat` | as for Syn |
| `CellChatDB.mouse.rds` | 1.8 | `placenta/cellchatdb/CellChatDB.mouse.rds` | `Placenta_IsoChat` | CellChatDB, exported unchanged from CellChat 2.2.0 (commit 623f48f) |
| `brain_GSM4656183_CBS1-SiT.tar.gz` | 18.9 (370.8 unpacked) | `brain/GSE153859_RAW/GSM4656183_CBS1-SiT/` | `SiT_prepare` | `CBS1_isomatrix.txt` and `CBS1_genematrix.txt` from GEO GSE153859 (GSM4656183) |
| `brain_GSM4656180_CBS1-illumina_spatial.tar.gz` | 5.6 | `brain/GSE153859_RAW/GSM4656180_CBS1-illumina/spatial/` | `SiT_prepare` | Space Ranger `spatial/` of the Illumina Visium library (GSM4656180) |
| `brain_Mouse_Brain.tar.gz` | 22.3 | `brain/Mouse Brain/` | `CoexpressDeconvolve`, `Seurat Spatial` | output of `SiT_prepare` |
| `brain_slice_Mouse_Brain.tar.gz` | 18.4 | `brain/slice_Mouse Brain/` | `Seurat Spatial` | codeconv export of the paper, output of `CoexpressDeconvolve` |

Not in the record; downloaded from their original sources by the notebooks:

- `PBMC_bambu_quant_files.tar.gz`: 1,142.7 MB, md5 `489d10851457a0d0305ba76bc08c0620`, from Zenodo [10.5281/zenodo.17372869](https://doi.org/10.5281/zenodo.17372869) (Doyle et al.). Read by `Doyle_PBMC_prepare`.
- Ensembl 113 human GTF and protein FASTA (`Doyle_PBMC_prepare`, through the IsoChat Python package).
- GENCODE mouse M18–M25 GTFs, from the EBI FTP (`SiT_prepare`).

## Original data

| Dataset | Source |
|---|---|
| PBMC | Doyle et al., Front. Genet. 2026, [10.3389/fgene.2026.1782221](https://doi.org/10.3389/fgene.2026.1782221). Bambu quantification: Zenodo [10.5281/zenodo.17372869](https://doi.org/10.5281/zenodo.17372869). Reads: SRA SRR37807425 (PRJNA1432415). |
| Placenta | scFAST-seq reads and SeekSoul output: GEO [GSE326887](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE326887). |
| Brain | SiT, Lebrigand et al.: GEO [GSE153859](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE153859). Section CBS1: GSM4656183 (SiT), GSM4656180 (Illumina Visium). |

## Notes

- **Hard-coded cluster labels.** The labels in `PBMC_Seurat.ipynb` (`annot`) and `Seurat Spatial.ipynb` (`new_cluster_ids`) belong to the clusterings of the paper. Those clusterings were made from the singlet matrices and the codeconv export in the record.
  - Re-running Scrublet or codeconv, for example with other package versions, can change the cells or the cluster numbers.
  - To reproduce the paper, run these two notebooks on the files from the record. Otherwise, check the labels against the marker tables first.
- **Nothing from the notebooks goes into git.** Downloaded and generated files stay in the dataset folders and are ignored by git (`manuscript/.gitignore`).
