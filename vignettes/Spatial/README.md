# Spatial vignette: mouse brain, SiT (Visium + Nanopore), in-silico cells

| Notebook | Kernel | What it does |
|---|---|---|
| `1. Prepare SiT data.ipynb` | Python | Reads the GENCODE M24 annotation (the release of the deposited IDs, as in the paper). Converts section CBS1 to Space Ranger layout with isoform features (`Mouse Brain/`), and gives the H&E a white background. About 40 s and 2.5 GB RAM |
| `2. Deconvolve spots into cells.ipynb` | Python | codeconv: splits every 55 µm Visium spot into in-silico cells with isoform counts and positions (`slice_Mouse Brain/`, about 7,300 cells) |
| `3. IsoChat spatial.ipynb` | R | Clusters and annotates the cells, then runs spatial CellChat and IsoChat on the same cells (interaction range 100 µm). Then shows: the pathways found; which isoforms carry a pathway (TrkB.T1 in astrocytes for NT signalling); CellChat's own plots on the IsoChat object; and what changes between the two runs |

| Data | Source |
|---|---|
| SiT isoform × spot matrix and gene matrix, section CBS1 (`CBS1_isomatrix.txt`, `CBS1_genematrix.txt`) | GEO GSE153859, GSM4656183 (Lebrigand et al.) |
| Space Ranger `spatial/` folder of the Illumina Visium library of the same section | GEO GSE153859, GSM4656180 |
| GENCODE mouse M24 GTF (transcript names, biotypes, incomplete-model flags) | EBI FTP, downloaded by notebook 1 |

Notebook 1 downloads the supplementary files of the two samples from GEO (about 0.5 GB) and keeps the six files that are needed; `LOCAL_RAW` can point to a `GSE153859_RAW/` folder you already have instead. Notebooks 2 and 3 read the outputs of the notebook before them, so run them in order.

Requirements:

- **Python ≥ 3.10:** numpy, pandas, scipy, h5py and Pillow; `pip install codeconv` for notebook 2.
- **R ≥ 4.3:** Seurat 5, BPCells, CellChat 2, IsoChat, png, jsonlite and patchwork.

**Why not Visium HD.** The public Visium HD 3′ long-read datasets (PacBio tonsil and mouse brain, ONT mouse brain) were released without the high-resolution H&E image that cell segmentation needs. 10x's segmented tonsil and mouse brain are different sections from those long reads. Segmentation from the long-read transcript density alone does not separate cells from noise at this depth (about 7 UMIs per 2 µm square). With a Visium HD library of your own and its H&E image, see section 12 of notebook 3.
