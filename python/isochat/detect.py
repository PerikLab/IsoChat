"""
isochat.detect — which annotation release a dataset was quantified on, so the matching IsoChat DB is used.

detect_reference()  share of a dataset's feature keys (versioned transcript IDs / IDs / names like IL6R-201)
                    found in each release of the species DB; best first. Versioned IDs pin the exact release;
                    unversioned IDs and names narrow it down (ties broken by Jaccard, i.e. how well the
                    release's transcript set fits, then by the newest release).
Membership comes from the DB itself (resources/isochat_db/<species>/transcripts.tsv.gz, `releases` bits;
isochat.db.build_db), so there is no separate index. The R side (isochat_detect_reference) reads the same table.
GENCODE inputs are recognised as their Ensembl release (identical IDs and versions; GENCODE alias reported).
"""
from __future__ import annotations

import re
from typing import Iterable, Optional

from .io import log, rel
from .refs import load_config, reference_config

ID_RE = re.compile(r"^(ENS[A-Z]*T\d{11})(\.\d+)?(_PAR_Y)?$")
NAME_RE = re.compile(r"^.+-\d{3}$")
SPECIES_OF_PREFIX = {"ENST": "homo_sapiens", "ENSMUST": "mus_musculus"}


def classify_key(k: str):
    """-> (kind, key, species or None): 'id_version' / 'id' / 'name' / None (undef, novel, genes ...)."""
    k = str(k).strip()
    m = ID_RE.match(k)
    if m:
        sp = SPECIES_OF_PREFIX.get(re.match(r"^(ENS[A-Z]*T)", m.group(1)).group(1))
        return ("id_version", m.group(1) + m.group(2), sp) if m.group(2) else ("id", m.group(1), sp)
    if NAME_RE.match(k):
        return "name", k, None
    return None, k, None


_KEY_COL = {"id_version": "tx_id", "id": "tx_id_base", "name": "tx_name"}
_LOADED: dict = {}


def _load_membership(species: str, cfg: dict):
    """(keys per kind -> factor codes, release bit matrix, manifest) of a species DB; cached per file version."""
    import numpy as np
    import pandas as pd
    from .db import db_manifest, species_dir

    f = species_dir(cfg, species) / "transcripts.tsv.gz"
    if not f.exists():
        raise FileNotFoundError(f"{rel(f)} (3. Build_IsoChat_DB.ipynb: isochat.build_db)")
    tag = (str(f), f.stat().st_mtime)
    if tag not in _LOADED:
        t = pd.read_csv(f, sep="\t", dtype=str, keep_default_na=False, usecols=list(_KEY_COL.values()) + ["releases"])
        man = db_manifest(species, cfg)
        bits = np.frombuffer("".join(t["releases"]).encode(), dtype=np.uint8).reshape(len(t), -1) == ord("1")
        keys = {kind: t[col].str.replace("_PAR_Y", "", regex=False) for kind, col in _KEY_COL.items()}
        _LOADED.clear()
        _LOADED[tag] = (keys, bits, man)
    return _LOADED[tag]


def detect_reference(features: Iterable[str], cfg: Optional[dict] = None, species: Optional[str] = None,
                     verbose: bool = True):
    """Feature keys (transcript IDs with/without version, or names like 'IL6R-201') -> ranking of releases.

    Columns: ref, gencode, kind, n_keys, hits, recall (hits / keys), jaccard (hits / union with the release).
    The first row is the release to use; a manual override is always possible downstream."""
    import numpy as np
    import pandas as pd

    cfg = cfg or load_config()
    keys = {}
    sp_votes = {}
    for x in features:
        kind, k, sp = classify_key(x)
        if kind:
            keys.setdefault(kind, set()).add(k)
            if sp:
                sp_votes[sp] = sp_votes.get(sp, 0) + 1
    if not keys:
        raise ValueError("no transcript IDs or names (Gene-201) among the features")
    kind = next(k for k in ("id_version", "id", "name") if k in keys)
    cand = [species] if species else ([max(sp_votes, key=sp_votes.get)] if sp_votes else ["homo_sapiens", "mus_musculus"])
    rows = []
    for sp in cand:
        try:
            tab_keys, bits, meta = _load_membership(sp, cfg)
        except FileNotFoundError as e:
            log(f"   {e}")
            continue
        col = tab_keys[kind]
        valid = (col != "").values
        codes, uniq = pd.factorize(col)
        hit_code = np.zeros(len(uniq), dtype=bool)
        hit_code[pd.Index(uniq).isin(keys[kind])] = True
        for i, r in enumerate(meta["releases"]):
            present = np.unique(codes[bits[:, i] & valid])
            h, n_rel = int(hit_code[present].sum()), len(present)
            rows.append({"ref": r, "species": sp, "gencode": meta["gencode"][i], "kind": kind,
                         "n_keys": len(keys[kind]), "hits": h, "recall": h / len(keys[kind]),
                         "jaccard": h / max(1, len(keys[kind]) + n_rel - h)})
    if not rows:
        raise FileNotFoundError("no IsoChat DB; run 3. Build_IsoChat_DB.ipynb (isochat.build_db) first")
    res = pd.DataFrame(rows)
    res["release"] = [int(reference_config(cfg, r).get("release", 0)) for r in res["ref"]]
    # releases with identical scores are identical for these features (e.g. Ensembl mouse e100-e102): newest first
    res = res.sort_values(["recall", "jaccard", "release"], ascending=False).reset_index(drop=True)
    tie = (res["recall"] == res["recall"].iloc[0]) & (res["jaccard"] == res["jaccard"].iloc[0])
    res["equivalent"] = tie
    if verbose:
        b = res.iloc[0]
        eq = list(res.loc[tie, "ref"])
        nxt = res[~tie]
        log(f"reference: {b.ref} ({b.gencode}) by {b.kind}: recall {b.recall:.4f}, jaccard {b.jaccard:.4f}"
            + (f"; identical: {', '.join(eq[1:])}" if len(eq) > 1 else "")
            + (f"; next {nxt.iloc[0].ref} {nxt.iloc[0].recall:.4f}" if len(nxt) else ""))
        if b.recall < 0.9:
            log("   WARNING: < 90% of the features are in the best release; check the annotation of the input")
    return res
