# scRNA-seq vignette: scFAST-seq PBMC, from FASTQ to IsoChat

The data are sample 1 of SeekGene's public scFAST-seq PBMC demo (https://www.seekgene.com/datasetsdetail/scFAST-seq-Human-PBMC-Demo-Dataset-1.html). The donor is not healthy: about 45% of the cells are MEP-like progenitors and about 92% are progenitor-like. The sample only demonstrates the tool, and nothing in it is a biological finding.

| Notebook | Kernel | What it does |
|---|---|---|
| `0. Download data.ipynb` | Python | Downloads the demo from SeekGene's public storage into `PBMC_1/`: the FASTQ files (`PBMC.tar` → `PBMC_1/FASTQ/`), the regular SeekSoul cell × gene matrix (→ `PBMC_1/filtered_feature_bc_matrix/`) and the run report. Downloads resume; the FASTQ archive is large, so check the free disk space |
| `1. Iso-Caller fo scFAST-seq.ipynb` | Python | Quantifies isoforms from the FASTQ files with IsoCaller-fry (salmon + alevin-fry) for the cells of the regular SeekSoul run. Writes `PBMC_1/filtered_isoform_matrix/` and `isoform_annotation.tsv.gz` |
| `2. Scrubblet.ipynb` | Python | Removes doublets (Scrublet). Writes `PBMC_1/singlets_isoform_matrix/` |
| `3. IsoChat.ipynb` | R | QC, clustering and annotation; classic CellChat and IsoChat on the same cells; the pathways found; isoform roles of a pathway; CellChat's own plots on the IsoChat object; what changes between the two runs |

For your own scFAST-seq data, skip notebook 0. Put the FASTQ files in `<sample>/FASTQ/` and the SeekSoul output in `<sample>/`, then set `SAMPLES` in notebook 1.
