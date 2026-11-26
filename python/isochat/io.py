"""
isochat.io — parsing and writing helpers shared by the IsoChat matrix generator.

GTF / FASTA parsing (Ensembl and GENCODE), CellRanger-v3 10x writers (matrix.mtx.gz folders and
HDF5), and the isoform -> gene collapse that defines the gene-level input of classic CellChat.
"""
from __future__ import annotations

import gzip
import hashlib
import io
import os
import re
import time
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Sequence, Tuple


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


REPO_ROOT = Path(__file__).resolve().parents[2]          # the folder that holds IsoChat/


def rel(path: str | os.PathLike) -> str:
    """Path for messages: relative to the repository root (no user-specific absolute paths in printed output)."""
    p = Path(path).resolve()
    try:
        return str(p.relative_to(REPO_ROOT))
    except ValueError:
        return p.name


# --------------------------------------------------------------------------- files
def open_text(path: str | os.PathLike, mode: str = "rt"):
    path = str(path)
    return gzip.open(path, mode) if path.endswith(".gz") else open(path, mode)


def sha256sum(path: str | os.PathLike, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def md5sum(path: str | os.PathLike, chunk: int = 1 << 20) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def strip_version(tx_id: str) -> str:
    """ENST00000381192.10_PAR_Y -> ENST00000381192_PAR_Y ; ENSMUST00000027339.13 -> ENSMUST00000027339."""
    m = re.match(r"^([A-Za-z0-9]+?)(?:\.\d+)?(_PAR_Y)?$", tx_id)
    return (m.group(1) + (m.group(2) or "")) if m else tx_id


# --------------------------------------------------------------------------- GTF
_ATTR_RE = re.compile(r'(\S+)\s+"([^"]*)"')


def parse_gtf_attrs(field: str) -> Tuple[Dict[str, str], List[str]]:
    attrs: Dict[str, str] = {}
    tags: List[str] = []
    for k, v in _ATTR_RE.findall(field):
        if k == "tag":
            tags.append(v)
        elif k not in attrs:
            attrs[k] = v
    return attrs, tags


def read_gtf_transcripts(gtf: str | os.PathLike):
    """One row per transcript (Ensembl or GENCODE GTF) -> pandas.DataFrame.

    Columns: tx_id (versioned), tx_id_base, tx_name, gene_id, gene_id_base, gene_name, gene_biotype,
    tx_biotype, chrom, start, end, strand, tags, tsl, cds_start_NF, cds_end_NF, mRNA_start_NF,
    mRNA_end_NF, basic, canonical, mane_select, protein_id, has_cds.
    """
    import pandas as pd

    rows: Dict[str, dict] = {}
    prot: Dict[str, str] = {}
    with open_text(gtf) as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 9 or parts[2] not in ("transcript", "CDS"):
                continue
            attrs, tags = parse_gtf_attrs(parts[8])
            tid = attrs.get("transcript_id")
            if not tid:
                continue
            if "transcript_version" in attrs and not re.search(r"\.\d+", tid):
                tid = f"{tid}.{attrs['transcript_version']}"
            if parts[2] == "CDS":
                pid = attrs.get("protein_id")
                if pid:
                    if "protein_version" in attrs and not re.search(r"\.\d+$", pid):
                        pid = f"{pid}.{attrs['protein_version']}"
                    prot.setdefault(tid, pid)
                continue
            gid = attrs.get("gene_id", "")
            if "gene_version" in attrs and not re.search(r"\.\d+", gid):
                gid = f"{gid}.{attrs['gene_version']}"
            tsl = attrs.get("transcript_support_level", "")
            rows[tid] = dict(
                tx_id=tid, tx_id_base=strip_version(tid), tx_name=attrs.get("transcript_name", tid),
                gene_id=gid, gene_id_base=strip_version(gid), gene_name=attrs.get("gene_name", gid),
                gene_biotype=attrs.get("gene_biotype", attrs.get("gene_type", "")),
                tx_biotype=attrs.get("transcript_biotype", attrs.get("transcript_type", "")),
                chrom=parts[0], start=int(parts[3]), end=int(parts[4]), strand=parts[6],
                tags=",".join(tags), tsl=tsl.split(" ")[0] if tsl else "",
                cds_start_NF="cds_start_NF" in tags, cds_end_NF="cds_end_NF" in tags,
                mRNA_start_NF="mRNA_start_NF" in tags, mRNA_end_NF="mRNA_end_NF" in tags,
                basic="basic" in tags or "gencode_basic" in tags,        # Ensembl >= 113: gencode_basic
                canonical="Ensembl_canonical" in tags,
                mane_select=any(t.startswith("MANE_Select") for t in tags),
            )
    df = pd.DataFrame.from_dict(rows, orient="index").reset_index(drop=True)
    df["protein_id"] = df["tx_id"].map(prot).fillna("")
    df["has_cds"] = df["protein_id"] != ""
    return df


def read_gtf_tx_versions(gtf: str | os.PathLike) -> Dict[str, str]:
    """{unversioned transcript id -> versioned id} (fast scan of 'transcript' lines)."""
    out: Dict[str, str] = {}
    tid_re = re.compile(r'transcript_id "([^"]+)"')
    ver_re = re.compile(r'transcript_version "([^"]+)"')
    with open_text(gtf) as fh:
        for line in fh:
            if "\ttranscript\t" not in line:
                continue
            m = tid_re.search(line)
            if not m:
                continue
            tid = m.group(1)
            if not re.search(r"\.\d+", tid):
                v = ver_re.search(line)
                if v:
                    tid = f"{tid}.{v.group(1)}"
            out[strip_version(tid)] = tid
    return out


# --------------------------------------------------------------------------- FASTA
def iter_fasta(path: str | os.PathLike) -> Iterator[Tuple[str, str]]:
    """Yield (header_without_>, sequence)."""
    header, seq = None, []
    with open_text(path) as fh:
        for line in fh:
            line = line.rstrip("\n\r")
            if not line:
                continue
            if line.startswith(">"):
                if header is not None:
                    yield header, "".join(seq)
                header, seq = line[1:], []
            else:
                seq.append(line.strip())
    if header is not None:
        yield header, "".join(seq)


def fasta_id(header: str) -> str:
    """First token; GENCODE '|'-separated headers -> first field."""
    return header.split()[0].split("|")[0]


def pep_transcript_of(header: str) -> Optional[str]:
    """Transcript id a protein FASTA record belongs to (Ensembl 'transcript:' or GENCODE field 2)."""
    m = re.search(r"transcript:(\S+)", header)
    if m:
        return m.group(1)
    f = header.split("|")
    return f[1] if len(f) > 1 and f[1].startswith("ENS") else None


# --------------------------------------------------------------------------- 10x
def write_10x_mtx(outdir, mat, feature_ids: Sequence[str], feature_names: Sequence[str],
                  barcodes: Sequence[str], feature_type: str = "Gene Expression") -> None:
    """mat: scipy sparse, features x barcodes (10x v3 orientation)."""
    import scipy.io
    import scipy.sparse as sp

    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    mat = sp.csc_matrix(mat)
    assert mat.shape == (len(feature_ids), len(barcodes)), (mat.shape, len(feature_ids), len(barcodes))
    with gzip.open(outdir / "features.tsv.gz", "wt") as fh:
        for i, n in zip(feature_ids, feature_names):
            fh.write(f"{i}\t{n}\t{feature_type}\n")
    with gzip.open(outdir / "barcodes.tsv.gz", "wt") as fh:
        for b in barcodes:
            fh.write(f"{b}\n")
    buf = io.BytesIO()
    scipy.io.mmwrite(buf, mat.astype("int64") if mat.dtype.kind in "iu" else mat)
    with gzip.open(outdir / "matrix.mtx.gz", "wb") as fh:
        fh.write(buf.getvalue())


def write_10x_h5(path, mat, feature_ids: Sequence[str], feature_names: Sequence[str], barcodes: Sequence[str],
                 feature_type: str = "Gene Expression", genome: str = "",
                 extra_features: Optional[Dict[str, Sequence[str]]] = None) -> None:
    """CellRanger-v3 style HDF5 (readable by Seurat::Read10X_h5 and codeconv). mat: features x barcodes."""
    import h5py
    import numpy as np
    import scipy.sparse as sp

    mat = sp.csc_matrix(mat)
    assert mat.shape == (len(feature_ids), len(barcodes)), (mat.shape, len(feature_ids), len(barcodes))
    extra_features = extra_features or {}
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with h5py.File(path, "w") as f:
        g = f.create_group("matrix")
        g.create_dataset("barcodes", data=np.array(list(barcodes), dtype="S"))
        g.create_dataset("data", data=mat.data.astype("int32") if mat.dtype.kind in "iu" else mat.data,
                         compression="gzip", compression_opts=4)
        g.create_dataset("indices", data=mat.indices.astype("int64"), compression="gzip", compression_opts=4)
        g.create_dataset("indptr", data=mat.indptr.astype("int64"))
        g.create_dataset("shape", data=np.array(mat.shape, dtype="int32"))
        fg = g.create_group("features")
        fg.create_dataset("id", data=np.array(list(feature_ids), dtype="S"))
        fg.create_dataset("name", data=np.array(list(feature_names), dtype="S"))
        fg.create_dataset("feature_type", data=np.array([feature_type] * len(feature_ids), dtype="S"))
        fg.create_dataset("genome", data=np.array([genome] * len(feature_ids), dtype="S"))
        for k, v in extra_features.items():
            fg.create_dataset(k, data=np.array(list(v), dtype="S"))
        fg.create_dataset("_all_tag_keys", data=np.array(["genome"] + list(extra_features), dtype="S"))


def read_10x_h5(path):
    """-> (features x barcodes csc, feature_ids, feature_names, barcodes, extra feature fields dict)."""
    import h5py
    import scipy.sparse as sp

    with h5py.File(path, "r") as f:
        g = f["matrix"]
        mat = sp.csc_matrix((g["data"][:], g["indices"][:], g["indptr"][:]), shape=tuple(g["shape"][:]))
        dec = lambda a: [x.decode() for x in a]
        fg = g["features"]
        extra = {k: dec(fg[k][:]) for k in fg.keys()
                 if k not in ("id", "name", "feature_type", "genome", "_all_tag_keys")}
        return mat, dec(fg["id"][:]), dec(fg["name"][:]), dec(g["barcodes"][:]), extra


def collapse_rows(mat, row_groups: Sequence[str]):
    """Sum rows of a (features x cells) sparse matrix by label -> (csr, sorted unique labels).

    isoform -> gene: this is the definition of the gene-level (classic CellChat) input.
    """
    import numpy as np
    import scipy.sparse as sp

    labels, inv = np.unique(np.asarray(row_groups, dtype=object).astype(str), return_inverse=True)
    agg = sp.csr_matrix((np.ones(len(inv)), (inv, np.arange(len(inv)))), shape=(len(labels), len(inv)))
    out = (agg @ sp.csr_matrix(mat)).tocsr()
    if np.issubdtype(np.asarray(mat.data).dtype, np.integer):
        out = out.astype(np.int64)
    return out, list(labels)
