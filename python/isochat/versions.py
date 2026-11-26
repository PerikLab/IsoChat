"""Differences between released IsoChat versions (Supplement): class transitions per transcript record and per gene.

Releases live in IsoChat/releases/<version>/<species>/m4_classes.tsv.gz (archived when a version is frozen)."""
from __future__ import annotations

from pathlib import Path
from typing import Union

TOOL_DIR = Path(__file__).resolve().parents[1]
RELEASES = TOOL_DIR / "releases"


def load_m4(version_or_path: Union[str, Path], species: str) -> "pd.DataFrame":
    """M4 of a released version ('v1.0') or of a folder / file path."""
    import pandas as pd

    p = Path(version_or_path)
    if not p.exists():
        p = RELEASES / str(version_or_path)
    if p.is_dir():
        p = p / species / "m4_classes.tsv.gz" if (p / species).exists() else p / "m4_classes.tsv.gz"
    return pd.read_csv(p, sep="\t", dtype=str, keep_default_na=False)


def class_transitions(old: "pd.DataFrame", new: "pd.DataFrame", key=("tx_id", "releases")) -> dict:
    """Compare two M4 tables on the same transcript records: {'matrix': old class x new class counts,
    'changed': the changed records (gene, transcript, old / new class and reason), 'by_gene': changed records per gene,
    'only_old' / 'only_new': record counts present in one version only}."""
    import pandas as pd

    k = list(key)
    a = old[k + ["gene_name", "tx_name", "class", "reason"]].drop_duplicates(k)
    b = new[k + ["class", "reason"]].drop_duplicates(k)
    m = a.merge(b, on=k, how="outer", suffixes=("_old", "_new"), indicator=True)
    both = m[m["_merge"] == "both"]
    matrix = pd.crosstab(both["class_old"], both["class_new"])
    changed = both[both["class_old"] != both["class_new"]][["gene_name", "tx_name", *k, "class_old", "class_new",
                                                            "reason_old", "reason_new"]]
    by_gene = changed.groupby("gene_name").size().sort_values(ascending=False)
    return {"matrix": matrix, "changed": changed.reset_index(drop=True), "by_gene": by_gene,
            "only_old": int((m["_merge"] == "left_only").sum()), "only_new": int((m["_merge"] == "right_only").sum())}
