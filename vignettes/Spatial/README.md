# Spatial vignette: human tonsil, Visium HD 3′ + PacBio Kinnex, at cell level

| Notebook | Kernel | What it does |
|---|---|---|
| `1. Prepare data.ipynb` | Python | Downloads the public data and sums the PacBio isoform UMIs over the 2 µm squares of every segmented cell. Writes `tonsil_cells/`: isoforms × cells as 10x HDF5, isoform annotation, cell positions (µm), the 10x short-read matrix of the same cells, and an overview image. Peak memory is about 6–8 GB |
| `2. IsoChat spatial.ipynb` | R | Loads all cells into BPCells (on disk) and annotates cell types (10x clusters + markers). Runs spatial CellChat and IsoChat sequentially (interaction range 100 µm). Then shows the pathways found, the isoform roles of a pathway in cells and in the tissue, CellChat's own plots on the IsoChat object, and what changes between the two runs |

| Data | Source | Licence |
|---|---|---|
| Isoform × 2 µm-square UMIs, pigeon isoform classification (GENCODE v39 = Ensembl 105) | PacBio, `downloads.pacbcloud.com/public/dataset/Kinnex-single-cell-RNA/DATA-RevioSPRQ-Kinnex-VisiumHD-humanTonsil` | PacBio public dataset |
| Cell segmentation (2 µm square → cell), short-read cell × gene matrix, graph-based clusters | 10x Genomics, Visium HD 3′ Human Tonsil (Fresh Frozen), Space Ranger 4.1.0 | CC BY 4.0 |

`downloads/` (~7 GB) can be deleted after notebook 1. `tonsil_cells/` is the folder deposited on Zenodo. With it, notebook 2 runs without notebook 1.

Notebook 1 checks that the PacBio reads come from the same section as the 10x segmentation: it computes the Spearman ρ of UMIs per cell between the two, and stops if ρ is low.
