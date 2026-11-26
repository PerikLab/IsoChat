"""
isochat.refs — pinned references for the IsoChat matrix generator.

* download_reference()  Ensembl / GENCODE files of a configured reference (resume, source checksums,
                         sha256 manifest)
* prepare_reference()   primary-assembly transcriptome (cDNA + ncRNA), identity transcript map,
                         transcript table (biotype, tags, TSL, protein MD5), unique protein FASTA
* detect_release()      which annotation release a deposited isoform matrix was built on
* fetch()               generic resumable download (also used by the data notebooks)
* reference_config()    any Ensembl release by name ("Human_GRCh38_e113", "Mouse_GRCm38_e101") besides the
                         pinned ones in config.yaml (release catalog for the IsoChat DBs); GENCODE aliases

Config: IsoChat/config.yaml. Outputs: IsoChat/resources/ (or project.resources_dir).
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence

from .io import (fasta_id, iter_fasta, log, md5sum, pep_transcript_of, read_gtf_transcripts, rel,
                 read_gtf_tx_versions, sha256sum, strip_version)

TOOL_DIR = Path(__file__).resolve().parents[1]          # .../IsoChat (tool folder)
UA = {"User-Agent": "IsoChat/0.1 (reference downloader)"}


# --------------------------------------------------------------------------- config
def load_config(path: Optional[str | os.PathLike] = None) -> dict:
    import yaml
    with open(Path(path) if path else TOOL_DIR / "config.yaml") as fh:
        return yaml.safe_load(fh)


def resources_dir(cfg: dict) -> Path:
    p = Path(cfg["project"].get("resources_dir", "resources"))
    return p if p.is_absolute() else TOOL_DIR / p


def prep_dir(cfg: dict, ref: str) -> Path:
    return resources_dir(cfg) / "refprep" / ref


# --------------------------------------------------------------------------- release catalog
# GENCODE and Ensembl releases share transcript IDs and versions: GENCODE human vN = Ensembl N+66
# (v44 = e110, v50 = e116); mouse GRCm39 MN = Ensembl N+77 (M26 = e103, M39 = e116); mouse GRCm38:
# M23 = e98, M24 = e99, M25 = e100, and e101/e102 re-use the frozen M25 genebuild ("genebuild-last-updated
# 2020-02"). Checked on transcript counts (GENCODE chr-only + 95 scaffold models = Ensembl) and on SiT
# (GENCODE M24): 100% of its versioned IDs are in e99.
GENCODE_OFFSET = {"homo_sapiens": 66, "mus_musculus": 77}
_SPECIES = {"Human": "homo_sapiens", "Mouse": "mus_musculus"}
_REF_RE = re.compile(r"^(Human|Mouse)_(GRCh38|GRCm38|GRCm39)_e(\d+)$")


def ensembl_assembly(species: str, release: int) -> str:
    if species == "homo_sapiens":
        return "GRCh38"
    return "GRCm39" if int(release) >= 103 else "GRCm38"


def catalog_name(species: str, release: int) -> str:
    return f"{'Human' if species == 'homo_sapiens' else 'Mouse'}_{ensembl_assembly(species, release)}_e{int(release)}"


def gencode_alias(species: str, release: int) -> str:
    release = int(release)
    if species == "mus_musculus" and release <= 102:
        # GRCm38: GENCODE M23 = e98, M24 = e99, M25 = e100; e101/e102 re-use the frozen M25 genebuild
        n = min(release - 75, 25)
    else:
        n = release - GENCODE_OFFSET[species]
    return f"GENCODE {'' if species == 'homo_sapiens' else 'M'}{n}" if n > 0 else ""


def catalog_entry(species: str, release: int) -> dict:
    """config.references-style entry for any Ensembl release (GTF + FASTA on the Ensembl FTP)."""
    asm = ensembl_assembly(species, release)
    prefix = f"{species.capitalize()}.{asm}"
    return {"role": "catalog", "species": species, "assembly": asm, "source": "ensembl", "release": int(release),
            "base_url": f"https://ftp.ensembl.org/pub/release-{int(release)}", "prefix": prefix,
            "gtf": f"gtf/{species}/{prefix}.{int(release)}.gtf.gz", "gencode": gencode_alias(species, release)}


def reference_config(cfg: dict, name: str) -> dict:
    """Pinned reference from config.yaml, or a catalog reference named <Human|Mouse>_<assembly>_e<release>."""
    if name in cfg["references"]:
        entry = dict(cfg["references"][name])
        if entry.get("source") == "ensembl":
            entry.setdefault("gencode", gencode_alias(entry["species"], entry["release"]))
        else:
            entry.setdefault("gencode", f"GENCODE {'' if entry['species'] == 'homo_sapiens' else 'M'}{entry['release']}")
        return entry
    m = _REF_RE.match(name)
    if not m:
        raise KeyError(f"unknown reference {name!r} (not in config.yaml and not <Human|Mouse>_<assembly>_e<release>)")
    species, release = _SPECIES[m.group(1)], int(m.group(3))
    entry = catalog_entry(species, release)
    if entry["assembly"] != m.group(2):
        raise KeyError(f"{name}: Ensembl {release} {species} is on {entry['assembly']}, not {m.group(2)}")
    return entry


def catalog(cfg: dict, species: str) -> List[str]:
    """Reference names of the DB release catalog for a species (config db_catalog), oldest first."""
    lo, hi = cfg.get("db_catalog", {}).get(species, [116, 116])
    return [catalog_name(species, r) for r in range(int(lo), int(hi) + 1)]


# --------------------------------------------------------------------------- downloads
def _remote_size(url: str) -> Optional[int]:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers=UA), timeout=60) as r:
            n = r.headers.get("Content-Length")
            return int(n) if n else None
    except Exception:
        return None


def fetch(url: str, dest: str | os.PathLike, retries: int = 5) -> Path:
    """Resumable HTTP(S) download; skipped when the local file already has the remote size."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    size = _remote_size(url)
    if dest.exists() and size is not None and dest.stat().st_size == size:
        log(f"skip (complete) {dest.name}")
        return dest
    part = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(1, retries + 1):
        have = part.stat().st_size if part.exists() else 0
        headers = dict(UA, **({"Range": f"bytes={have}-"} if have else {}))
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
                if have and r.status != 206:
                    have = 0
                    part.unlink(missing_ok=True)
                done, last = have, time.time()
                with open(part, "ab" if have else "wb") as fh:
                    while True:
                        block = r.read(1 << 20)
                        if not block:
                            break
                        fh.write(block)
                        done += len(block)
                        if time.time() - last > 10:
                            log(f"   {dest.name}: " + (f"{100 * done / size:5.1f}%" if size else f"{done / 1e6:.0f} MB"))
                            last = time.time()
            if size is None or part.stat().st_size == size:
                part.replace(dest)
                log(f"done {dest.name} ({dest.stat().st_size / 1e6:.1f} MB)")
                return dest
            log(f"   size mismatch ({part.stat().st_size} vs {size}), retrying")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            log(f"   attempt {attempt}/{retries} failed: {e}")
            time.sleep(min(60, 5 * attempt))
    raise RuntimeError(f"could not download {url}")


def fetch_text(url: str) -> Optional[str]:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
            return r.read().decode()
    except Exception:
        return None


def bsd_sum(path: Path) -> Optional[int]:
    """BSD 16-bit checksum used in Ensembl CHECKSUMS (GNU `sum -r`, macOS `cksum -o 1`)."""
    for cmd in (["sum", "-r", str(path)], ["cksum", "-o", "1", str(path)], ["sum", str(path)]):
        if shutil.which(cmd[0]):
            try:
                return int(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.split()[0])
            except Exception:
                continue
    return None


def verify(dest: Path, checksum_text: Optional[str], kind: str) -> str:
    """kind = 'ensembl' (BSD sum in CHECKSUMS) or 'md5' (GENCODE MD5SUMS)."""
    if not checksum_text:
        return "no-checksum-file"
    for line in checksum_text.splitlines():
        parts = line.split()
        if not parts or parts[-1].lstrip("*./") != dest.name:
            continue
        if kind == "ensembl":
            got = bsd_sum(dest)
            if got is None:
                return "unverified(sum missing)"
            return "ok" if got == int(parts[0]) else f"MISMATCH(sum {got} != {parts[0]})"
        got = md5sum(dest)
        return "ok" if got == parts[0] else f"MISMATCH(md5 {got} != {parts[0]})"
    return "not-listed"


def record(manifest: Path, url: str, dest: Path, status: str) -> None:
    manifest.parent.mkdir(parents=True, exist_ok=True)
    new = not manifest.exists()
    with open(manifest, "a") as fh:
        if new:
            fh.write("date\turl\tpath\tbytes\tsha256\tchecksum\n")
        fh.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}\t{url}\t{dest}\t{dest.stat().st_size}\t"
                 f"{sha256sum(dest)}\t{status}\n")


def reference_files(cfg: dict, name: str, kinds: Sequence[str]):
    """Yield (kind, url, checksum_url, checksum_kind) for a configured or catalog reference."""
    ref = reference_config(cfg, name)
    if ref["source"] == "ensembl":
        for kind in kinds:
            if kind == "gtf":
                url = f"{ref['base_url']}/{ref['gtf']}"
            else:
                url = f"{ref['base_url']}/fasta/{ref['species']}/{kind}/{ref['prefix']}.{cfg['fasta_kinds'][kind]}.fa.gz"
            yield kind, url, url.rsplit("/", 1)[0] + "/CHECKSUMS", "ensembl"
    else:  # gencode
        names = {"gtf": ref.get("gtf"), "cdna": ref.get("transcripts"), "pep": ref.get("pep")}
        for kind in kinds:
            if kind != "ncrna" and names.get(kind):    # GENCODE transcripts.fa holds all biotypes
                yield kind, f"{ref['base_url']}/{names[kind]}", f"{ref['base_url']}/MD5SUMS", "md5"


def download_reference(name: str, kinds: Sequence[str] = ("cdna", "ncrna", "pep", "gtf"),
                       cfg: Optional[dict] = None, verify_checksums: bool = True) -> Dict[str, Path]:
    cfg = cfg or load_config()
    out = resources_dir(cfg) / "refs" / name
    manifest = resources_dir(cfg) / "downloads.tsv"
    ref = reference_config(cfg, name)
    log(f"== {name} ({ref['source']} {ref['release']})")
    got, cache = {}, {}
    for kind, url, ck_url, ck_kind in reference_files(cfg, name, kinds):
        dest = fetch(url, out / url.rsplit("/", 1)[1])
        status = "skipped"
        if verify_checksums:
            cache.setdefault(ck_url, fetch_text(ck_url))
            status = verify(dest, cache[ck_url], ck_kind)
            log(f"   checksum {dest.name}: {status}")
            if status.startswith("MISMATCH"):
                raise RuntimeError(f"checksum mismatch for {dest}; delete it and re-run")
        record(manifest, url, dest, status)
        got[kind] = dest
    return got


# --------------------------------------------------------------------------- reference prep
def _input_files(cfg: dict, name: str) -> Dict[str, Optional[Path]]:
    ref = reference_config(cfg, name)
    d = resources_dir(cfg) / "refs" / name
    if ref["source"] == "ensembl":
        p, k = ref["prefix"], cfg["fasta_kinds"]
        return {"gtf": d / Path(ref["gtf"]).name, "cdna": d / f"{p}.{k['cdna']}.fa.gz",
                "ncrna": d / f"{p}.{k['ncrna']}.fa.gz", "pep": d / f"{p}.{k['pep']}.fa.gz",
                "dna": d / f"{p}.{k['dna']}.fa.gz"}
    return {"gtf": d / ref["gtf"], "cdna": d / ref["transcripts"], "ncrna": None,
            "pep": d / ref["pep"], "dna": d / ref.get("dna", "genome.fa.gz")}


def prepare_reference(name: str, cfg: Optional[dict] = None, decoys: bool = False,
                      keep_non_primary: bool = False, transcriptome: bool = True) -> Path:
    """Build resources/refprep/<name>/ :

    transcriptome.fa.gz  primary cDNA + ncRNA (versioned IDs, deduplicated)  -> Salmon index
    t2t.tsv              identity transcript map (isoform-level alevin-fry quantification)
    tx_table.tsv.gz      one row per GTF transcript (names, gene, biotypes, tags, TSL, protein MD5, in_index)
    tx2gene.tsv          tx_id, gene_id, gene_name, tx_name
    proteins.fa.gz       unique protein sequences, header = MD5 (InterPro lookup / scan input)
    gentrome.fa.gz + decoys.txt   with decoys=True (needs the DNA download)
    refprep_manifest.json

    Primary-assembly rule: a transcript enters the index only if it is annotated in the main GTF
    (cDNA FASTA also carries haplotype/patch copies, e.g. HLA on CHR_HSCHR6_*).

    transcriptome=False: annotation only (GTF + pep -> tx_table + proteins), enough for an IsoChat DB release.
    """
    cfg = cfg or load_config()
    files = _input_files(cfg, name)
    out = prep_dir(cfg, name)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    log(f"[{name}] parsing {files['gtf'].name}")
    tx = read_gtf_transcripts(files["gtf"])
    gtf_ids = set(tx["tx_id"])
    log(f"   {len(tx):,} transcripts, {tx['gene_id'].nunique():,} genes")

    seen, dropped = set(), Counter()
    fa_out = out / "transcriptome.fa.gz"
    with (gzip.open(fa_out, "wt", compresslevel=6) if transcriptome else open(os.devnull, "w")) as fo:
        for kind in (("cdna", "ncrna") if transcriptome else ()):
            src = files.get(kind)
            if src is None:
                continue
            if not src.exists():
                raise FileNotFoundError(f"{src} (run download_reference('{name}') first)")
            for header, seq in iter_fasta(src):
                tid = fasta_id(header)
                if tid in seen:
                    dropped["duplicate"] += 1
                    continue
                if not keep_non_primary and tid not in gtf_ids:
                    dropped["not_in_gtf(patch/haplotype)"] += 1
                    continue
                seen.add(tid)
                fo.write(f">{tid}\n" + "\n".join(seq[i:i + 80] for i in range(0, len(seq), 80)) + "\n")
    if transcriptome:
        log(f"   index transcripts: {len(seen):,}   dropped: {dict(dropped)}")
        with open(out / "t2t.tsv", "w") as fh:
            for tid in sorted(seen):
                fh.write(f"{tid}\t{tid}\n")
    tx["in_index"] = tx["tx_id"].isin(seen)

    md5_of, len_of, uniq = {}, {}, {}
    if files.get("pep") and files["pep"].exists():
        for header, seq in iter_fasta(files["pep"]):
            t = pep_transcript_of(header)
            if not t:
                continue
            s = seq.upper().rstrip("*")
            h = hashlib.md5(s.encode()).hexdigest()
            md5_of[t], len_of[t] = h, len(s)
            uniq.setdefault(h, s)
        with gzip.open(out / "proteins.fa.gz", "wt") as fo:
            for h, s in uniq.items():
                fo.write(f">{h}\n" + "\n".join(s[i:i + 80] for i in range(0, len(s), 80)) + "\n")
        log(f"   proteins: {len(md5_of):,} translations, {len(uniq):,} unique sequences")
    tx["protein_md5"] = tx["tx_id"].map(md5_of).fillna("")
    tx["aa_len"] = tx["tx_id"].map(len_of).fillna(0).astype(int)

    cols = ["tx_id", "tx_id_base", "tx_name", "gene_id", "gene_id_base", "gene_name", "gene_biotype",
            "tx_biotype", "chrom", "start", "end", "strand", "tsl", "basic", "canonical", "mane_select",
            "cds_start_NF", "cds_end_NF", "mRNA_start_NF", "mRNA_end_NF", "has_cds", "protein_id",
            "protein_md5", "aa_len", "in_index", "tags"]
    tx = tx[cols].sort_values(["gene_name", "tx_name"])
    tx.to_csv(out / "tx_table.tsv.gz", sep="\t", index=False, compression="gzip")
    if transcriptome:
        tx[tx["in_index"]][["tx_id", "gene_id", "gene_name", "tx_name"]].to_csv(out / "tx2gene.tsv", sep="\t", index=False)

    if decoys:
        dna = files.get("dna")
        if not dna or not dna.exists():
            raise FileNotFoundError("decoys=True needs the DNA primary assembly (download kind 'dna')")
        names = []
        with gzip.open(out / "gentrome.fa.gz", "wt", compresslevel=4) as fo:
            for header, seq in iter_fasta(fa_out):
                fo.write(f">{header}\n{seq}\n")
            for header, seq in iter_fasta(dna):
                names.append(header.split()[0])
                fo.write(f">{names[-1]}\n{seq}\n")
        (out / "decoys.txt").write_text("\n".join(names) + "\n")

    (out / "refprep_manifest.json").write_text(json.dumps({
        "ref": name, "reference": reference_config(cfg, name), "transcriptome": transcriptome,
        "inputs": {k: str(v) for k, v in files.items() if v},
        "n_gtf_transcripts": int(len(tx)), "n_index_transcripts": len(seen), "dropped": dict(dropped),
        "n_unique_proteins": len(uniq), "biotypes_in_index": tx[tx["in_index"]]["tx_biotype"].value_counts().to_dict(),
        "date": time.strftime("%Y-%m-%d %H:%M:%S"), "seconds": round(time.time() - t0, 1)}, indent=2))
    log(f"[{name}] done -> {rel(out)}")
    return out


# --------------------------------------------------------------------------- release detection
def detect_release(tx_ids: Iterable[str], gtfs: Sequence[str | os.PathLike]):
    """Share of versioned transcript IDs that match each candidate GTF exactly (ID + version) and by ID.

    Returns a DataFrame sorted best-first. The best exact match is the release to build the IsoChat DB
    for (no ID liftover).
    """
    import pandas as pd

    ids = {t for t in tx_ids if t and t != "undef"}
    base = {strip_version(t) for t in ids}
    rows = []
    for g in gtfs:
        ver = read_gtf_tx_versions(g)
        rows.append({"gtf": Path(g).name, "exact_version_match": len(ids & set(ver.values())) / max(1, len(ids)),
                     "id_match": len(base & set(ver.keys())) / max(1, len(base)), "n_gtf_transcripts": len(ver)})
        log(f"{Path(g).name:45s} exact={rows[-1]['exact_version_match']:.4f}  id-only={rows[-1]['id_match']:.4f}")
    return pd.DataFrame(rows).sort_values(["exact_version_match", "id_match"], ascending=False).reset_index(drop=True)
