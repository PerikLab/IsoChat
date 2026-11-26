# IsoChat database builder (Python)

This folder builds the IsoChat database: the signalling-competence class of every transcript of every CellChatDB gene, for human and mouse, across Ensembl releases 98–116. The R package reads the result from `inst/extdata/isochat_db/`; users of the package do not need this folder.

| Item | Contents |
|---|---|
| `isochat/` | Python package. It handles pinned references (downloads with checksums, the primary-assembly transcriptome, the transcript table with protein MD5), release detection, the protein evidence (InterPro Matches API / InterProScan, UniProt, PDBe-KB) and the classification rules (M0–M4) |
| `config.yaml` | reference pins, rule switches, thresholds, competence classes |
| `curation/` | literature curation: the gold standard (development and held-out sets), secretion modes, binding sites, rule changelog, known isoform programs |
| `tests/` | `pytest` tests of the rules and readers |
| `notebooks/` | the build, in order: `0.` validation candidates, `1.` references, `2.` CellChatDB export (R), `3.` database, `4.` evidence matrices and classes (M1–M4) with validation, `5.` database figures |

```bash
cd python
pip install -e .            # numpy, scipy, pandas, h5py, pyyaml
python -m pytest -q tests   # 22 tests
```

Downloads and caches go to `python/resources/` (several GB; not tracked by git). After a rebuild, run `python3 tools/build_r_package.py` from the repository root to copy the run-time tables into the R package.
