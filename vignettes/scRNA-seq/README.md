# scRNA-seq vignette: scFAST-seq PBMC, from FASTQ to IsoChat

The data are sample 1 of SeekGene's public scFAST-seq PBMC demo (https://www.seekgene.com/datasetsdetail/scFAST-seq-Human-PBMC-Demo-Dataset-1.html). The donor is not healthy: about 46% of the cells are MEP-like progenitors. The sample only demonstrates the tool, and nothing in it is a biological finding.

| Notebook | Kernel | What it does |
|---|---|---|
| `1. Iso-Caller fo scFAST-seq.ipynb` | Python | Quantifies isoforms from the FASTQ files with IsoCaller-fry (salmon + alevin-fry) for the cells of the regular SeekSoul run. Writes `PBMC_1/filtered_isoform_matrix/` and `isoform_annotation.tsv.gz` |
| `2. Scrubblet.ipynb` | Python | Removes doublets (Scrublet). Writes `PBMC_1/singlets_isoform_matrix/` |
| `3. IsoChat.ipynb` | R | QC, clustering and annotation; classic CellChat and IsoChat on the same cells; the pathways found; isoform roles of a pathway; CellChat's own plots on the IsoChat object; what changes between the two runs |

Put the FASTQ files in `PBMC_1/FASTQ/` and the SeekSoul output in `PBMC_1/` before running notebook 1.
