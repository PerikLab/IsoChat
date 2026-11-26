"""
IsoChat — isoform-aware CellChat: matrix / database generator (Python side).

    import isochat
    isochat.download_reference("Human_GRCh38_e113")
    isochat.prepare_reference("Human_GRCh38_e113")
    isochat.annotate_proteins("homo_sapiens")     # protein evidence via public APIs (resumable)
    isochat.build_db("homo_sapiens")              # resources/isochat_db/homo_sapiens/ (all releases, one table)
    isochat.detect_reference(feature_ids)         # which release a dataset was quantified on
    isochat.release_view("Human_GRCh38_e113")     # CellChatDB transcripts of one release, fully annotated

The R side (CellChat add-on, Seurat helpers, AdjustForTraps) lives in IsoChat/R/IsoChat_R.ipynb.
"""
__version__ = "0.1.0.dev0"

from .io import (collapse_rows, read_10x_h5, read_gtf_transcripts, read_gtf_tx_versions,  # noqa: F401
                 strip_version, write_10x_h5, write_10x_mtx)
from .refs import (TOOL_DIR, catalog, catalog_name, detect_release, download_reference, fetch,  # noqa: F401
                   gencode_alias, load_config, prep_dir, prepare_reference, reference_config, resources_dir)
from .annotate import annotate_proteins, cellchat_gene_roles, load_cellchatdb, prepared_refs  # noqa: F401
from .db import build_db, db_manifest, db_table, release_diff, release_view  # noqa: F401
from .detect import detect_reference  # noqa: F401
from .modes import secretion_modes  # noqa: F401
