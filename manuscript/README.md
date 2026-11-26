# Manuscript notebooks

These notebooks reproduce the figures and numbers of the IsoChat paper. There is one folder per dataset: `pbmc/`, `placenta/` and `brain/`.

Data are not stored in the repository or in the IsoChat Zenodo record, which holds the code only. The first notebook of each dataset downloads the data from their original sources (GEO, ENA / SRA, the PBMC authors' Zenodo record); every later notebook reads the outputs of the one before it and stops with a message if they are missing. Files that are already present are never downloaded again. Open and run each notebook from its own folder, which is the Jupyter default.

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

Run the notebooks of a dataset in this order.

### `pbmc/`: human PBMC, ONT + PIPseq (Doyle et al., two donors)

1. **`Doyle_PBMC_prepare.ipynb`** (Python)
   - Downloads the authors' Bambu quantification from their Zenodo record (1.1 GB, md5 checked) and the Ensembl 113 annotation.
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

1. **`Placenta_download.ipynb`** (Python)
   - Downloads, for E12.5 Syn (GSM9642097 / SRR37910644) and E12.5 Semi-Allo (GSM9642096 / SRR37910645) of GEO GSE326887: the FASTQ files from ENA (md5 checked; about 95 and 60 GB) and the SeekSoul cell × gene matrix from GEO.
   - Puts the cell annotation of the published analysis next to them (`metadata.csv`, `origin.csv`, `umap.csv`, kept in `annotation/` of this folder).
   - Writes per condition: `FASTQ/`, `filtered_feature_bc_matrix/` and the three annotation files.
2. **`IsoCaller-fry.ipynb`** (Python)
   - Quantifies the isoforms of the SeekSoul cells with IsoCaller-fry (salmon + alevin-fry) against Mouse GRCm39, Ensembl 115, as in the paper. About 2 h per sample.
   - Writes per condition: `filtered_isoform_matrix/`, `isoform_annotation.tsv.gz`, `isocaller_qc/` and `isocaller_manifest.json`. The FASTQ files can be deleted afterwards.
3. **`Placenta_IsoChat.ipynb`** (R)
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
   - Downloads section CBS1 from GEO GSE153859: the SiT isoform and gene matrices (GSM4656183) and the Space Ranger `spatial/` folder of the Illumina library (GSM4656180); only these files are taken from the samples' supplementary folders.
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

## Downloads

| Notebook | What | From |
|---|---|---|
| `pbmc/Doyle_PBMC_prepare` | `PBMC_bambu_quant_files.tar.gz` (1.1 GB, md5 `489d10851457a0d0305ba76bc08c0620`) | Zenodo [10.5281/zenodo.17372869](https://doi.org/10.5281/zenodo.17372869) (Doyle et al.) |
| `pbmc/Doyle_PBMC_prepare` | Ensembl 113 human GTF and protein FASTA | Ensembl FTP (through the IsoChat Python package) |
| `pbmc/PBMC_Seurat` | `CellChatDB.human.rda` (CellChat 2.2.0) | GitHub, jinworks/CellChat at commit 623f48f |
| `placenta/Placenta_download` | FASTQ of SRR37910644 and SRR37910645 (about 155 GB) | ENA (mirror of SRA), GEO GSE326887 |
| `placenta/Placenta_download` | SeekSoul cell × gene matrices of GSM9642097 and GSM9642096 | GEO GSE326887 |
| `placenta/IsoCaller-fry` | Ensembl 115 mouse GTF, cDNA, ncRNA and protein FASTA | Ensembl FTP |
| `placenta/Placenta_IsoChat` | `CellChatDB.mouse.rda` (CellChat 2.2.0) | GitHub, jinworks/CellChat at commit 623f48f |
| `brain/SiT_prepare` | `CBS1_isomatrix.txt`, `CBS1_genematrix.txt`, Visium `spatial/` of CBS1 | GEO GSE153859 (GSM4656183, GSM4656180) |
| `brain/SiT_prepare` | GENCODE mouse M18–M25 GTFs (release detection) | EBI FTP |

The only data kept in this repository are the cell annotation of the published placenta analysis (`placenta/annotation/<condition>/{metadata,origin,umap}.csv.gz`, 2 MB).

## Original data

| Dataset | Source |
|---|---|
| PBMC | Doyle et al., Front. Genet. 2026, [10.3389/fgene.2026.1782221](https://doi.org/10.3389/fgene.2026.1782221). Bambu quantification: Zenodo [10.5281/zenodo.17372869](https://doi.org/10.5281/zenodo.17372869). Reads: SRA SRR37807425 (PRJNA1432415). |
| Placenta | scFAST-seq reads and SeekSoul output: GEO [GSE326887](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE326887); E12.5 Syn GSM9642097 (SRR37910644), E12.5 Semi-Allo GSM9642096 (SRR37910645). |
| Brain | SiT, Lebrigand et al.: GEO [GSE153859](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE153859). Section CBS1: GSM4656183 (SiT), GSM4656180 (Illumina Visium). |

## Notes

- **Hard-coded cluster labels.** The labels in `PBMC_Seurat.ipynb` (`annot`) and `Seurat Spatial.ipynb` (`new_cluster_ids`) belong to the clusterings of the paper.
  - Scrublet and codeconv run with fixed seeds, so the same package versions (the pinned environment of the Zenodo code record) give the same cells and clusters.
  - With other versions the cluster numbers can change: check the labels against the marker tables first. `Seurat Spatial.ipynb` stops by itself when its clusters no longer match its marker table.
- **Nothing from the notebooks goes into git.** Downloaded and generated files stay in the dataset folders and are ignored by git (`manuscript/.gitignore`).
