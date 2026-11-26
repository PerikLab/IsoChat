"""
isochat.matrices — from protein evidence to isoform classes, one reviewable matrix per step.
All files in resources/isochat_db/<species>/ next to the DB tables (isochat.db):

sequences.fa.gz     protein sequences of the CellChatDB genes (header = MD5), from the releases' pep FASTAs
M1 m1_matches.tsv.gz    raw evidence, long: one row per (protein MD5, analysis, signature, location) with InterPro
                        entry and type, HMM model coordinates / bounds, envelope, functional sites, GO terms
M2 m2_elements.tsv.gz   per gene, the functional elements of its reference protein (signal peptide, TM helices, GPI
                        anchor, domains, UniProt motifs / binding and active sites, cytoplasmic tail) with side of the
                        membrane, functional category and GO-derived tags; and per protein of the gene how much of
                        each element it keeps: residues in sequence blocks shared with the reference, HMM model
                        coverage of the same signature, functional sites kept (same residue), predictor calls,
                        and the element's amino-acid sequence in the reference and in the isoform
M3 m3_binary.tsv.gz     per (gene, protein): one 0/1 column per functional category (signal peptide, membrane
                        anchor, binding module, signalling module, ligand core, catalytic core), from M2 + thresholds;
                        + the protein's own NetGPI 1.1 call (`netgpi*`, `own_gpi_anchor`: rule isoform_gpi)
M4 m4_classes.tsv.gz    per transcript record (release bits as in the DB): one-hot classes competent / no_signal /
                        decoy_soluble / decoy_membrane / trap_intracellular / non_coding / unresolved + reason

Domain grouping is database-driven: InterPro2GO + the GO DAG (both downloaded, versions recorded), topology from
UniProt topological domains when the reference is the UniProt canonical sequence, else Phobius / TMbed.
"""
from __future__ import annotations

import gzip
import re
import time
from difflib import SequenceMatcher
from pathlib import Path
from typing import TYPE_CHECKING, Dict, Iterable, List, Optional, Sequence, Tuple

from .annotate import CACHE, JsonlStore, annotation_dir, evidence, gene_entries, netgpi_calls, prepared_refs
from .db import db_manifest, db_table, species_dir
from .io import iter_fasta, log
from .refs import fetch, load_config, prep_dir, resources_dir

if TYPE_CHECKING:
    import pandas as pd

INTERPRO2GO = "https://ftp.ebi.ac.uk/pub/databases/interpro/current_release/interpro2go"
GO_OBO = "https://purl.obolibrary.org/obo/go/go-basic.obo"
# GO terms that tag an element's role (ancestors through is_a / part_of)
GO_TAGS = {
    "catalytic": "GO:0003824",            # catalytic activity
    "kinase": "GO:0016301",               # kinase activity
    "phosphatase": "GO:0016791",          # phosphatase activity
    "receptor": "GO:0038023",             # signaling receptor activity
    "ligand": "GO:0048018",               # receptor ligand activity
    "receptor_binding": "GO:0005102",     # signaling receptor binding
    "cytokine": "GO:0005125",             # cytokine activity
    "growth_factor": "GO:0008083",        # growth factor activity
    "signal_transduction": "GO:0007165",  # signal transduction (BP)
}
DOMAIN_LIBS = ("pfam", "smart", "cdd", "prosite profiles", "profile")   # domain-level member databases
MIN_BLOCK = 5                                                            # shortest exact block used for mapping


# =========================================================================== inputs
def protein_sequences(species: str, cfg: Optional[dict] = None, md5s: Optional[Iterable[str]] = None,
                      write: bool = True) -> Dict[str, str]:
    """{MD5: sequence} of the CellChatDB proteins from the prepared releases' proteins.fa.gz (written once to
    isochat_db/<species>/sequences.fa.gz, which is then read instead)."""
    cfg = cfg or load_config()
    out_f = species_dir(cfg, species) / "sequences.fa.gz"
    need = {m.upper() for m in (md5s if md5s is not None else
                                db_table(species, "proteins", cfg=cfg, usecols=["protein_md5"])["protein_md5"])}
    seqs: Dict[str, str] = {}
    prot_f = species_dir(cfg, species) / "proteins.tsv.gz"
    if out_f.exists():
        seqs = {h.upper(): s for h, s in iter_fasta(out_f)}
        if md5s is None and prot_f.exists() and out_f.stat().st_mtime >= prot_f.stat().st_mtime:
            return {m: seqs[m] for m in need if m in seqs}          # written for this DB build: no FASTA re-scan
    for ref in prepared_refs(cfg, species):
        if need <= set(seqs):
            break
        pf = prep_dir(cfg, ref) / "proteins.fa.gz"
        if pf.exists():
            for h, s in iter_fasta(pf):
                h = h.split()[0].upper()
                if h in need and h not in seqs:
                    seqs[h] = s.rstrip("*")
    missing = need - set(seqs)
    if missing:
        log(f"   {len(missing)} proteins without a sequence (re-run prepare_reference for their release)")
    if write and md5s is None:                                   # only the full set is cached (a subset never is)
        with gzip.open(out_f, "wt") as fh:
            for m in sorted(need & set(seqs)):
                fh.write(f">{m}\n{seqs[m]}\n")
    return {m: seqs[m] for m in need if m in seqs}


def go_tags(cfg: Optional[dict] = None, refresh: bool = False) -> Tuple[Dict[str, set], dict]:
    """{InterPro accession: role tags} from InterPro2GO + the GO DAG (downloaded once to resources/annotation/go/;
    refresh=True downloads the current versions again)."""
    cfg = cfg or load_config()
    d = resources_dir(cfg) / "annotation" / "go"
    i2g, obo = d / "interpro2go", d / "go-basic.obo"
    for url, f in ((INTERPRO2GO, i2g), (GO_OBO, obo)):
        if refresh or not f.exists():
            if f.exists():
                f.unlink()
            fetch(url, f)
    parents: Dict[str, set] = {}
    version, cur = "", None
    with open(obo) as fh:
        for line in fh:
            line = line.strip()
            if line.startswith("data-version:"):
                version = line.split(":", 1)[1].strip()
            elif line == "[Term]":
                cur = None
            elif line.startswith("id: GO:"):
                cur = line[4:]
                parents.setdefault(cur, set())
            elif cur and line.startswith("is_a: "):
                parents[cur].add(line[6:16])
            elif cur and line.startswith("relationship: part_of "):
                parents[cur].add(line[22:32])
    anc_cache: Dict[str, set] = {}

    def ancestors(t: str) -> set:
        if t not in anc_cache:
            seen, stack = set(), [t]
            while stack:
                x = stack.pop()
                for p in parents.get(x, ()):
                    if p not in seen:
                        seen.add(p)
                        stack.append(p)
            anc_cache[t] = seen | {t}
        return anc_cache[t]

    tag_of = {v: k for k, v in GO_TAGS.items()}
    tags: Dict[str, set] = {}
    i2g_version = ""
    with open(i2g) as fh:
        for line in fh:
            if line.startswith("!"):
                if "date" in line.lower() and not i2g_version:
                    i2g_version = line.strip("! \n")
                continue
            m = re.match(r"InterPro:(IPR\d+)\s.*;\s*(GO:\d{7})", line)
            if m:
                hit = {tag_of[a] for a in ancestors(m.group(2)) if a in tag_of}
                tags.setdefault(m.group(1), set()).update(hit)
    return tags, {"interpro2go": i2g_version, "go": version}


def uniprot_reference_features(species: str, cfg: dict) -> Dict[str, dict]:
    """CellChatDB symbol -> {md5 of the UniProt canonical sequence, features} (coordinates on that sequence)."""
    out = {}
    for r in JsonlStore(annotation_dir(cfg, species) / CACHE["uniprot"], "gene").records():
        if r.get("entries"):
            e = gene_entries(r)[0]
            out[r["gene"]] = {"md5": e.get("md5"), "features": e.get("features", []), "acc": e.get("acc")}
    return out


UNIPROT_CANONICAL_FA = "uniprot_canonical.fa.gz"


def uniprot_canonical_sequences(species: str, cfg: Optional[dict] = None, fetch: bool = True,
                                batch: int = 100) -> Dict[str, str]:
    """{MD5: sequence} of the UniProt canonical proteins of CellChatDB genes that have no identical Ensembl protein
    (human ~2-3%, mouse ~11%). Their UniProt features and PDB interfaces are numbered on these sequences, so M2 needs
    them to map features / interfaces onto the gene's reference protein. Fetched once from UniProt (accession query,
    MD5-checked) and cached in annotation/<species>/uniprot_canonical.fa.gz; `fetch=False` reads the cache only."""
    from .annotate import Stop, _uniprot_search, md5_of

    cfg = cfg or load_config()
    f = annotation_dir(cfg, species) / UNIPROT_CANONICAL_FA
    have = {h.split()[0].upper(): s for h, s in iter_fasta(f)} if f.exists() else {}
    db = protein_sequences(species, cfg, write=False)
    need = {v["md5"].upper(): v["acc"] for v in uniprot_reference_features(species, cfg).values()
            if v.get("md5") and v.get("acc") and v["md5"].upper() not in db}
    todo = sorted({acc for m, acc in need.items() if m not in have})
    if fetch and todo:
        base = (cfg.get("annotation") or {}).get("uniprot", "https://rest.uniprot.org/uniprotkb/search")
        got = 0
        try:
            for i in range(0, len(todo), batch):
                q = " OR ".join(f"accession:{a}" for a in todo[i:i + batch])
                for e in _uniprot_search(base, q, "accession,sequence"):
                    seq = (e.get("sequence") or {}).get("value", "")
                    m = md5_of(seq) if seq else ""
                    if m in need and m not in have:
                        have[m] = seq
                        got += 1
        except Stop as e:
            log(f"   UniProt canonical sequences: stopped ({e}); re-run to continue")
        if got:
            with gzip.open(f, "wt") as fh:
                for m in sorted(have):
                    fh.write(f">{m} {need.get(m, '')}\n{have[m]}\n")
        log(f"[{species}] UniProt canonical sequences without an identical Ensembl protein: {len(need)}; "
            f"fetched {got}, cached {len(set(have) & set(need))}")
    return {m: have[m] for m in need if m in have}


# =========================================================================== interfaces from PDB complexes
PDBE_INTERFACES = "https://www.ebi.ac.uk/pdbe/graph-api/uniprot/interface_residues/"


def parse_pdbe_interfaces(obj, acc: str) -> Dict[str, List[int]]:
    """PDBe-KB interface_residues answer -> {partner UniProt accession: sorted residue positions (UniProt numbering)}."""
    out: Dict[str, set] = {}
    data = obj.get(acc, obj) if isinstance(obj, dict) else {}
    for d in (data.get("data") if isinstance(data, dict) else None) or []:
        partner = d.get("accession") or d.get("name") or ""
        for r in d.get("residues") or []:
            a, b = r.get("startIndex"), r.get("endIndex")
            if partner and a is not None and b is not None:
                out.setdefault(partner, set()).update(range(int(a), int(b) + 1))
    return {k: sorted(v) for k, v in out.items()}


def fetch_interfaces(species: str, cfg: Optional[dict] = None, max_minutes: Optional[float] = None) -> dict:
    """Interface residues of every CellChatDB gene's UniProt entry with its partners, from PDBe-KB (structures in
    the PDB), cached per accession in resources/annotation/<species>/pdbe_interfaces.jsonl (resumable)."""
    from .annotate import Budget, Stop, http_json

    cfg = cfg or load_config()
    accs = sorted({v["acc"] for v in uniprot_reference_features(species, cfg).values() if v.get("acc")})
    store = JsonlStore(annotation_dir(cfg, species) / "pdbe_interfaces.jsonl", "acc")
    todo = [a for a in accs if a not in store]
    budget = Budget(max_minutes)
    log(f"PDBe-KB interfaces: {len(todo):,} of {len(accs):,} accessions to query")
    state = "complete"
    try:
        for i, a in enumerate(todo, 1):
            budget.check()
            status, res = http_json(PDBE_INTERFACES + a, budget=budget, timeout=120)
            parts = parse_pdbe_interfaces(res, a) if status == 200 and isinstance(res, dict) else {}
            store.put({"acc": a, "status": status, "partners": parts, "date": time.strftime("%Y-%m-%d")})
            if i % 100 == 0:
                log(f"   {i:,}/{len(todo):,}")
            time.sleep(0.1)
    except Stop as e:
        state = f"stopped: {e}"
        log(f"STOPPED ({e}); re-run to continue")
    n_with = sum(1 for r in store.records() if r.get("partners"))
    return {"state": state, "accessions": len(accs), "queried": len(store), "with_interfaces": n_with}


def cellchat_partners(species: str, cfg: dict) -> Dict[str, Dict[str, set]]:
    """CellChatDB symbol -> {'partner': symbols it binds across the interaction (ligand <-> receptor subunits and
    co-receptors), 'complex': subunits of its own side}.
    C5 (config `matrices: cofactor_partners`): genes that are only cofactors (agonist / antagonist / co-receptor of
    the cofactor table, never a ligand or receptor) take the ligand AND receptor subunits of their interactions as
    partners: CellChatDB does not say which side a cofactor binds, so the structures decide (LTBP1-TGFB1 on the ligand
    side; IL1RN-IL1R1, BMP3-ACVR2B on the receptor side); the interface is the union of the observed contacts."""
    from .annotate import load_cellchatdb

    db = load_cellchatdb(species, cfg)
    cx = db["complex"]
    cols = [c for c in cx.columns if c.startswith("subunit")]

    def members(name, table=cx, cols=cols):
        if not name:
            return []
        if name in table.index:
            v = table.loc[name, cols]
            v = [v] if isinstance(v, str) else list(v.values.ravel())
            return [x for x in v if x]
        return [name]

    out: Dict[str, Dict[str, set]] = {}
    for _, r in db["interaction"].iterrows():
        lig, rec = members(r.get("ligand", "")), members(r.get("receptor", ""))
        for g in lig:
            d = out.setdefault(g, {"partner": set(), "complex": set()})
            d["partner"].update(rec)
            d["complex"].update(x for x in lig if x != g)
        for g in rec:
            d = out.setdefault(g, {"partner": set(), "complex": set()})
            d["partner"].update(lig)
            d["complex"].update(x for x in rec if x != g)
    v = settings(cfg).get("cofactor_partners", True)
    roles = (tuple(r for r in v if r in COFACTOR_ROLES) if isinstance(v, (list, tuple)) else
             COFACTOR_ROLES if _on({"cofactor_partners": v}, "cofactor_partners") else ())
    if roles and "cofactor" in db:
        cf = db["cofactor"]
        cf_cols = [c for c in cf.columns if c.startswith("cofactor")]
        lr_genes = set(out)                                      # ligands / receptors keep their own partners only
        for _, r in db["interaction"].iterrows():
            both = members(r.get("ligand", "")) + members(r.get("receptor", ""))
            for role in roles:
                for grp in (x.strip() for x in str(r.get(role, "") or "").split(",") if x.strip()):
                    for g in members(grp, cf, cf_cols):
                        if g in lr_genes:
                            continue
                        d = out.setdefault(g, {"partner": set(), "complex": set()})
                        d["partner"].update(x for x in both if x != g)
    return out


def _acc_symbols(cfg: dict) -> Dict[str, str]:
    """UniProt accession -> upper-case gene symbol, from the UniProt caches of both species (a complex solved with
    the partner of another species still counts: human NRP1 with mouse SEMA3A)."""
    out = {}
    for sp in ("homo_sapiens", "mus_musculus"):
        for r in JsonlStore(annotation_dir(cfg, sp) / CACHE["uniprot"], "gene").records():
            for e in gene_entries(r):
                for name in [r["gene"], e.get("gene") or ""] + list(e.get("synonyms") or []):
                    if name and e.get("acc"):
                        out.setdefault(e["acc"], name.upper())
    return out


_BLOSUM62 = """
   A  R  N  D  C  Q  E  G  H  I  L  K  M  F  P  S  T  W  Y  V
A  4 -1 -2 -2  0 -1 -1  0 -2 -1 -1 -1 -1 -2 -1  1  0 -3 -2  0
R -1  5  0 -2 -3  1  0 -2  0 -3 -2  2 -1 -3 -2 -1 -1 -3 -2 -3
N -2  0  6  1 -3  0  0  0  1 -3 -3  0 -2 -3 -2  1  0 -4 -2 -3
D -2 -2  1  6 -3  0  2 -1 -1 -3 -4 -1 -3 -3 -1  0 -1 -4 -3 -3
C  0 -3 -3 -3  9 -3 -4 -3 -3 -1 -1 -3 -1 -2 -3 -1 -1 -2 -2 -1
Q -1  1  0  0 -3  5  2 -2  0 -3 -2  1  0 -3 -1  0 -1 -2 -1 -2
E -1  0  0  2 -4  2  5 -2  0 -3 -3  1 -2 -3 -1  0 -1 -3 -2 -2
G  0 -2  0 -1 -3 -2 -2  6 -2 -4 -4 -2 -3 -3 -2  0 -2 -2 -3 -3
H -2  0  1 -1 -3  0  0 -2  8 -3 -3 -1 -2 -1 -2 -1 -2 -2  2 -3
I -1 -3 -3 -3 -1 -3 -3 -4 -3  4  2 -3  1  0 -3 -2 -1 -3 -1  3
L -1 -2 -3 -4 -1 -2 -3 -4 -3  2  4 -2  2  0 -3 -2 -1 -2 -1  1
K -1  2  0 -1 -3  1  1 -2 -1 -3 -2  5 -1 -3 -1  0 -1 -3 -2 -2
M -1 -1 -2 -3 -1  0 -2 -3 -2  1  2 -1  5  0 -2 -1 -1 -1 -1  1
F -2 -3 -3 -3 -2 -3 -3 -3 -1  0  0 -3  0  6 -4 -2 -2  1  3 -1
P -1 -2 -2 -1 -3 -1 -1 -2 -2 -3 -3 -1 -2 -4  7 -1 -1 -4 -3 -2
S  1 -1  1  0 -1  0  0  0 -1 -2 -2  0 -1 -2 -1  4  1 -3 -2 -2
T  0 -1  0 -1 -1 -1 -1 -2 -2 -1 -1 -1 -1 -2 -1  1  5 -2 -2  0
W -3 -3 -4 -4 -2 -2 -3 -2 -2 -3 -2 -3 -1  1 -4 -3 -2 11  2 -3
Y -2 -2 -2 -3 -2 -1 -2 -3  2 -1 -1 -2 -1  3 -3 -2 -2  2  7 -1
V  0 -3 -3 -3 -1 -2 -2 -3 -3  3  1 -2  1 -1 -2 -2  0 -3 -1  4
"""
_B62 = None


def _blosum():
    import numpy as np
    global _B62
    if _B62 is None:
        rows = [l.split() for l in _BLOSUM62.strip().splitlines()]
        aa = rows[0]
        m = np.full((128, 128), -4, dtype=np.int16)                  # X, U, B, Z, * ...
        for r in rows[1:]:
            for j, v in enumerate(r[1:]):
                m[ord(r[0]), ord(aa[j])] = int(v)
        _B62 = m
    return _B62


def align_positions(a: str, b: str, gap: int = 6) -> Tuple[Dict[int, int], float]:
    """Semi-global protein alignment (BLOSUM62, linear gap, free end gaps) -> ({1-based position in a: position in
    b} for aligned residue pairs, identity over the aligned pairs). Row-vectorised Needleman-Wunsch (numpy)."""
    import numpy as np

    A = np.frombuffer(a.upper().encode(), dtype=np.uint8)
    B = np.frombuffer(b.upper().encode(), dtype=np.uint8)
    n, m = len(A), len(B)
    if not n or not m:
        return {}, 0.0
    S = _blosum()[A[:, None], B[None, :]].astype(np.float64)
    ptr = np.zeros((n + 1, m + 1), dtype=np.int8)               # 0 diagonal, 1 up, 2 left, 3 start
    ptr[0, :] = 3
    ptr[:, 0] = 3
    last_col = np.zeros(n + 1)
    prev = np.zeros(m + 1)
    idx = np.arange(m + 1) * gap
    for i in range(1, n + 1):
        diag = prev[:-1] + S[i - 1]
        up = prev[1:] - gap
        t = np.concatenate(([0.0], np.maximum(diag, up)))
        row = np.maximum.accumulate(t + idx) - idx               # left gaps: H[j] = max_k (t[k] - gap (j - k))
        p = np.where(row[1:] == diag, 0, np.where(row[1:] == up, 1, 2)).astype(np.int8)
        ptr[i, 1:] = p
        prev = row
        last_col[i] = row[m]
    i, j = (n, int(np.argmax(prev))) if prev.max() >= last_col.max() else (int(np.argmax(last_col)), m)
    pairs, same = {}, 0
    while i > 0 and j > 0 and ptr[i, j] != 3:
        d = ptr[i, j]
        if d == 0:
            pairs[i] = j
            same += A[i - 1] == B[j - 1]
            i, j = i - 1, j - 1
        elif d == 1:
            i -= 1
        else:
            j -= 1
    return pairs, (same / len(pairs) if pairs else 0.0)


def _own_interfaces(species: str, cfg: dict, sym_of: Dict[str, str]) -> Dict[str, Dict[str, set]]:
    """UniProt accession of a gene -> {partner symbol (upper case): interface positions} from its PDBe-KB answer."""
    out = {}
    for r in JsonlStore(annotation_dir(cfg, species) / "pdbe_interfaces.jsonl", "acc").records():
        by_sym: Dict[str, set] = {}
        for acc, pos in (r.get("partners") or {}).items():
            by_sym.setdefault(sym_of.get(acc, acc.upper()), set()).update(pos)
        if by_sym:
            out[r["acc"]] = by_sym
    return out


def parse_positions(spec: str) -> List[Tuple[int, str]]:
    """'P296,G297,P327' / '109-149' / mixed -> [(position, expected residue or '')]."""
    out = []
    for tok in re.split(r"[,;\s]+", spec.strip()):
        if not tok:
            continue
        m = re.fullmatch(r"(\d+)-(\d+)", tok)
        if m:
            out += [(p, "") for p in range(int(m.group(1)), int(m.group(2)) + 1)]
            continue
        m = re.fullmatch(r"([A-Z]?)(\d+)", tok)
        if not m:
            raise ValueError(f"bad position '{tok}' in '{spec}'")
        out.append((int(m.group(2)), m.group(1)))
    return out


def curated_binding_sites(species: str, cfg: dict, seqs: Optional[Dict[str, str]] = None) -> Dict[str, Dict[str, set]]:
    """curation/binding_sites_curated*.tsv (human genes) -> UniProt accession -> {partner (upper case): positions on
    the canonical sequence}. Residue letters given in `positions` are checked against the canonical sequence."""
    import pandas as pd
    from .modes import CURATION_DIR

    if species != "homo_sapiens":
        return {}
    folder = Path(cfg.get("curation_dir") or CURATION_DIR)
    uref = uniprot_reference_features(species, cfg)
    out: Dict[str, Dict[str, set]] = {}
    for f in sorted(folder.glob("binding_sites_curated*.tsv")):
        for r in pd.read_csv(f, sep="\t", dtype=str, keep_default_na=False).to_dict("records"):
            pos = parse_positions(r["positions"])
            u = uref.get(r["gene"]) or {}
            sq = (seqs or {}).get(u.get("md5") or "")
            if u.get("acc") and u["acc"] != r["uniprot"]:
                log(f"   curated binding sites: {r['gene']} canonical is {u['acc']}, not {r['uniprot']}: skipped")
                continue
            bad = [f"{a}{p}" for p, a in pos if a and sq and (p > len(sq) or sq[p - 1] != a)]
            if bad:
                log(f"   curated binding sites: {r['gene']} residues {','.join(bad)} not in {r['uniprot']}: skipped")
                continue
            for partner in filter(None, r["partners"].split(";")):
                out.setdefault(r["uniprot"], {}).setdefault(partner.strip().upper(), set()).update(p for p, _ in pos)
    return out


def _panther_families(species: str, cfg: dict) -> Dict[str, str]:
    """CellChatDB symbol -> PANTHER family of its reference protein (from M1)."""
    import pandas as pd

    f = species_dir(cfg, species) / "m1_matches.tsv.gz"
    if not f.exists():
        return {}
    m1 = pd.read_csv(f, sep="\t", dtype=str, keep_default_na=False, usecols=["protein_md5", "library", "signature"])
    fam = m1[m1["library"] == "PANTHER"].drop_duplicates("protein_md5").set_index("protein_md5")["signature"]
    genes = db_table(species, "genes", cfg=cfg, usecols=["cellchat_gene", "ref_md5"]).drop_duplicates("cellchat_gene")
    return {g: fam.get(m, "") for g, m in genes.itertuples(index=False) if fam.get(m, "")}


def gene_interfaces(species: str, cfg: dict, transfer: bool = True, min_identity: float = 0.3) -> Dict[str, dict]:
    """CellChatDB symbol -> {'partner': interface positions with its CellChatDB partners, 'complex': with its own
    complex subunits, 'source': where they come from} on the gene's UniProt canonical sequence. Partners are matched
    by gene symbol, whatever the species of the partner chain in the PDB entry. Without a structure of its own, a
    gene takes its curated binding residues (curation/binding_sites_curated.tsv), else the interfaces (PDB, else
    curated) of (1) its ortholog in the other species (same symbol) or (2) its closest paralog of
    the same PANTHER family solved with an equivalent partner (same symbol or same PANTHER family as one of the gene's
    partners), mapped through a BLOSUM62 alignment of the two UniProt canonical sequences (identity >= min_identity).
    C6 (config `matrices: reference_fallback`): a gene without a reviewed UniProt entry (H2-Bl, H2-T10) takes the
    transfers (1)-(2) on its Ensembl reference protein instead; such results carry 'numbering': 'reference'."""
    other = "mus_musculus" if species == "homo_sapiens" else "homo_sapiens"
    fallback = _on(settings(cfg), "reference_fallback")
    sym_of = _acc_symbols(cfg)
    partners = cellchat_partners(species, cfg)
    uref = {sp: uniprot_reference_features(sp, cfg) for sp in (species, other)}
    own = {sp: _own_interfaces(sp, cfg, sym_of) for sp in (species, other)}
    seqs = {sp: {**protein_sequences(sp, cfg, write=False), **uniprot_canonical_sequences(sp, cfg, fetch=False)}
            if (species_dir(cfg, sp) / "proteins.tsv.gz").exists() else {} for sp in (species, other)}
    fam = {sp: _panther_families(sp, cfg) for sp in (species, other)}
    cur = {sp: curated_binding_sites(sp, cfg, seqs[sp]) for sp in (species, other)}   # used where no PDB interface
    ref_md5 = {}
    if fallback and (species_dir(cfg, species) / "genes.tsv.gz").exists():
        gt = db_table(species, "genes", cfg=cfg, usecols=["cellchat_gene", "ref_md5"]).drop_duplicates("cellchat_gene")
        ref_md5 = dict(zip(gt["cellchat_gene"], gt["ref_md5"]))

    def seq_of(sp, g):
        u = uref[sp].get(g) or uref[sp].get(g.capitalize() if sp == "mus_musculus" else g.upper())
        return (u, seqs[sp].get((u or {}).get("md5") or "")) if u else (None, None)

    def collect(by_sym, p, partner_ok=lambda x: False):
        res = {}
        for kind in ("partner", "complex"):
            want = {x.upper() for x in p[kind]}
            pos = sorted({q for s, v in by_sym.items() if s in want or (kind == "partner" and partner_ok(s)) for q in v})
            if pos:
                res[kind] = pos
        return res

    out, n_src = {}, {"pdb": 0, "curated": 0, "ortholog": 0, "paralog": 0}
    for g, p in partners.items():
        u, sq = seq_of(species, g)
        res = collect(own[species].get((u or {}).get("acc", ""), {}), p) if u else {}
        if res:
            out[g] = {**res, "source": "PDB"}
            n_src["pdb"] += 1
            continue
        res = collect(cur[species].get((u or {}).get("acc", ""), {}), p) if u else {}
        if res:
            out[g] = {**res, "source": "curated binding residues"}
            n_src["curated"] += 1
            continue
        extra = {}
        if u is None and fallback:                       # C6: no reviewed UniProt entry -> Ensembl reference protein
            sq = seqs[species].get(ref_md5.get(g) or "")
            extra = {"numbering": "reference"}
        if not (transfer and sq and (u or extra)):
            continue
        # (1) ortholog in the other species, same symbol (its PDB interface, else its curated binding residues)
        ou, osq = seq_of(other, g)
        oname = "human" if other == "homo_sapiens" else "mouse"
        for src, label in ((own[other], "PDB"), (cur[other], "curated binding residues")):
            if not (ou and osq and ou.get("acc") in src):
                continue
            res = collect(src[ou["acc"]], p)
            if res:
                pos_map, ident = align_positions(osq, sq)
                mapped = {k: sorted({pos_map[q] for q in v if q in pos_map}) for k, v in res.items()}
                mapped = {k: v for k, v in mapped.items() if v}
                if mapped and ident >= min_identity:
                    out[g] = {**mapped, "source": f"{label} of the {oname} ortholog ({ident:.0%} identity)", **extra}
                    n_src["ortholog"] += 1
                    break
        if g in out:
            continue
        # (2) paralogs of the same PANTHER family, solved with an equivalent partner
        fg = fam[species].get(g)
        if not fg:
            continue
        partner_fams = {fam[sp].get(x) or fam[sp].get(x.capitalize()) or fam[sp].get(x.upper())
                        for x in p["partner"] for sp in (species, other)} - {None, ""}
        best = None
        for sp in (species, other):
            for h, fh in fam[sp].items():
                if fh != fg or h.upper() == g.upper():
                    continue
                hu, hsq = seq_of(sp, h)
                if not (hu and hsq and hu.get("acc") in own[sp]):
                    continue
                by_sym = own[sp][hu["acc"]]
                res = collect(by_sym, p, partner_ok=lambda s: (fam["homo_sapiens"].get(s) or fam["mus_musculus"].get(
                    s.capitalize()) or "") in partner_fams)
                if not res.get("partner"):
                    continue
                pos_map, ident = align_positions(hsq, sq)
                if ident >= min_identity and (best is None or ident > best[0]):
                    best = (ident, h, sp, {k: sorted({pos_map[q] for q in v if q in pos_map}) for k, v in res.items()})
        if best and best[3].get("partner"):
            out[g] = {**{k: v for k, v in best[3].items() if v},
                      "source": f"PDB of the paralog {best[1]} ({best[0]:.0%} identity)", **extra}
            n_src["paralog"] += 1
    log(f"[{species}] interfaces: {n_src['pdb']} genes with their own PDB complexes, {n_src['curated']} curated, "
        f"{n_src['ortholog']} from the ortholog, {n_src['paralog']} from a paralog")
    return out


# =========================================================================== M1 raw evidence
M1_COLS = ["protein_md5", "source", "library", "signature", "signature_name", "interpro", "interpro_type", "start",
           "end", "fragments", "hmm_start", "hmm_end", "hmm_length", "hmm_bounds", "env_start", "env_end", "score",
           "evalue", "sites", "go_tags"]


def build_m1(species: str, cfg: Optional[dict] = None, tags: Optional[Dict[str, set]] = None,
             ev: Optional[dict] = None) -> "pd.DataFrame":
    import pandas as pd

    cfg = cfg or load_config()
    ev = ev if ev is not None else evidence(species, cfg)
    tags = tags or {}
    rows = []
    for md5, e in ev.items():
        for m in e["matches"]:
            for loc in m.get("loc") or []:
                x = loc[3] if len(loc) > 3 and isinstance(loc[3], dict) else {}
                hmm = x.get("hmm") or [None] * 4
                env = x.get("env") or [None, None]
                sites = ";".join(f"{desc}:{n}:" + ",".join(f"{r}{s}" for s, _, r in res)
                                 for desc, n, res in x.get("sites", []))
                rows.append((md5, e["source"], m.get("src"), m.get("acc"), m.get("name"), m.get("ipr") or "",
                             m.get("ipr_type") or "", loc[0], loc[1],
                             ";".join(f"{a}-{b}" for a, b in x.get("frags", [])), *hmm, *env, loc[2],
                             m.get("evalue"), sites, ",".join(sorted(tags.get(m.get("ipr") or "", ())))))
    t = pd.DataFrame(rows, columns=M1_COLS)
    t.to_csv(species_dir(cfg, species) / "m1_matches.tsv.gz", sep="\t", index=False, compression="gzip")
    log(f"[{species}] M1: {len(t):,} match locations on {t['protein_md5'].nunique():,} proteins")
    return t


# =========================================================================== sequence mapping
def blocks(ref: str, iso: str) -> List[Tuple[int, int, int]]:
    """Exact blocks shared by two proteins (0-based ref start, iso start, length), at least MIN_BLOCK long and in
    order (splice isoforms share exon-encoded segments)."""
    if ref == iso:
        return [(0, 0, len(ref))]
    sm = SequenceMatcher(None, ref, iso, autojunk=False)
    return [(a, b, n) for a, b, n in sm.get_matching_blocks() if n >= MIN_BLOCK]


def map_positions(bl: List[Tuple[int, int, int]], start: int, end: int) -> List[Tuple[int, int]]:
    """1-based ref interval -> list of 1-based (ref position, iso position) pairs covered by blocks."""
    out = []
    for a, b, n in bl:
        lo, hi = max(start, a + 1), min(end, a + n)
        out.extend((p, p - a + b) for p in range(lo, hi + 1))
    return out


# =========================================================================== M2 reference elements
def site_checks(desc: str, start: int, end: int, residue: str) -> Tuple[Tuple[int, str], ...]:
    """One annotated site location -> the (position, residue) pairs it requires. Single residues as given;
    disulfides and gapped spans by their two end residues; ungapped spans residue by residue."""
    residue = residue or ""
    if start == end:
        return ((start, residue[:1]),)
    plain = residue.replace("-", "")
    if desc.upper().startswith("DISULFID") or len(plain) != end - start + 1:
        return ((start, plain[:1]), (end, plain[-1:]))
    return tuple((start + i, plain[i]) for i in range(len(plain)))


def _kept(checks, pos: Dict[int, int], iso_seq: str) -> bool:
    return all(p in pos and iso_seq[pos[p] - 1] == r for p, r in checks)



def _spans(m: dict) -> List[Tuple[int, int]]:
    return [(int(l[0]), int(l[1])) for l in m.get("loc") or [] if l and l[0] is not None]


def _lib(m: dict) -> str:
    return str(m.get("src") or m.get("lib") or "").lower()


def topology(matches: List[dict], uni_features: Optional[List[dict]], length: int,
             tmbed_ran: bool = False, signal_end: Optional[int] = None) -> Tuple[List[str], str]:
    """Side of every residue: 'out' (extracellular / lumenal), 'in' (cytoplasmic), 'tm', or '' (unknown).
    UniProt topological domains / transmembrane (reference = UniProt canonical), else TMbed's oriented helices
    (TMhelix_in-to-out / out-to-in), else Phobius regions. When TMbed ran and found no helix, Phobius is not used:
    it reads signal peptides as TM helices, which inverts the whole topology (e.g. FGFR2: Ig domains 'cytoplasmic').
    With TMbed, the sides alternate from the N-terminal side: extracellular after a signal peptide (`signal_end`),
    else the first helix's orientation (a helix on the signal peptide is dropped)."""
    side = [""] * (length + 1)
    src = ""
    if uni_features:
        for f in uni_features:
            if f["type"] in ("Topological domain", "Transmembrane", "Intramembrane") and f.get("start") and f.get("end"):
                d = str(f.get("desc", "")).lower()
                v = "tm" if f["type"] != "Topological domain" else ("in" if d.startswith("cytoplasmic") else "out")
                for p in range(int(f["start"]), min(int(f["end"]), length) + 1):
                    side[p] = v
                src = "uniprot"
    if not src:
        hel = sorted((a, b, str(m.get("acc"))) for m in matches if _lib(m) == "tmbed"
                     and str(m.get("acc", "")).startswith("TMhelix") for a, b in _spans(m))
        if signal_end:
            hel = [h for h in hel if h[0] > signal_end]
        if hel and (signal_end or ("in-to-out" in hel[0][2]) != ("out-to-in" in hel[0][2])):
            cur = "out" if signal_end else ("in" if "in-to-out" in hel[0][2] else "out")
            prev = 0
            for a, b, _ in hel:
                for p in range(prev + 1, min(a, length + 1)):
                    side[p] = cur
                for p in range(a, min(b, length) + 1):
                    side[p] = "tm"
                prev, cur = b, ("in" if cur == "out" else "out")
            for p in range(prev + 1, length + 1):
                side[p] = cur
            src = "tmbed"
        elif tmbed_ran and not hel:
            return side, ""
    if not src:
        for m in matches:
            if _lib(m) != "phobius":
                continue
            v = {"CYTOPLASMIC_DOMAIN": "in", "NON_CYTOPLASMIC_DOMAIN": "out", "TRANSMEMBRANE": "tm"}.get(m.get("acc"))
            for a, b in _spans(m) if v else ():
                for p in range(a, min(b, length) + 1):
                    side[p] = v
                src = "phobius"
    return side, src


def _side_of(side: List[str], a: int, b: int) -> str:
    vals = [side[p] for p in range(a, min(b, len(side) - 1) + 1) if side[p]]
    if not vals:
        return ""
    top = max(set(vals), key=vals.count)
    return top if vals.count(top) >= 0.6 * len(vals) else "mixed"


def reference_elements(gene: str, roles: str, mode: str, seq: str, matches: List[dict], summary: dict,
                       uni: Optional[dict], tags: Dict[str, set],
                       interfaces: Optional[Dict[str, List[int]]] = None, enzyme_cofactor: bool = False,
                       ecd_binding: bool = False) -> List[dict]:
    """Functional elements of a gene's reference protein (coordinates 1-based on `seq`).
    `enzyme_cofactor` (C4): an agonist / antagonist cofactor with a catalytic element (domain tagged catalytic activity,
    UniProt active site or PIRSR ACT_SITE) is categorised as the enzymes of small-molecule ligands, a domain carrying
    an active site is catalytic, and a partner interface is recorded but not used (category 'other').
    `ecd_binding` (C12): extracellular domains of multi-pass receptors are binding modules (so a partner interface,
    when known, decides binding), not part of the 7TM core; the GPS motif / GAIN domain stays core."""
    L = len(seq)
    uni_f = uni["features"] if uni else None
    tmbed_ran = summary.get("tm_tmbed") is not None
    # signal peptide: SignalP 6 (eukarya) > TMbed > Phobius > UniProt
    sp = None
    for lib, acc in (("signalp", "SignalP-Sec"), ("tmbed", "Signal_peptide"), ("phobius", "SIGNAL_PEPTIDE")):
        hit = [s for m in matches if _lib(m) == lib and str(m.get("acc", "")).startswith(acc) for s in _spans(m)]
        if hit:
            sp = hit[0]
            break
    if sp is None and uni_f:
        sp = next(((f["start"], f["end"]) for f in uni_f if f["type"] == "Signal" and f.get("end")), None)
    side, topo_src = topology(matches, uni_f, L, tmbed_ran, int(sp[1]) if sp else None)
    secreted_like = summary.get("sp") and not summary.get("n_tm")
    if not topo_src and secreted_like:
        side = ["out"] * (L + 1)
        topo_src = "signal peptide, no TM"
    role = set(filter(None, (roles or "").split(";")))
    receptor_like = bool(role & {"receptor", "co_A_receptor", "co_I_receptor"})
    multipass = (summary.get("n_tm") or 0) >= 2
    els: List[dict] = []
    # C4: active-site positions (UniProt, PIRSR) of an agonist / antagonist cofactor; it is an enzyme when it has one
    # or a domain tagged with a catalytic activity (decided below, once the domains are known)
    act: set = set()
    if enzyme_cofactor and role and role <= ENZYME_COFACTOR_ROLES and mode != "small_molecule":
        act = {p for f in uni_f or [] if f["type"] == "Active site" and f.get("start") and f.get("end")
               for p in range(int(f["start"]), int(f["end"]) + 1)}
        act |= {p for m in matches if _lib(m) == "pirsr" for loc in m.get("loc") or []
                if len(loc) > 3 and isinstance(loc[3], dict) for desc, n, res in loc[3].get("sites", [])
                if str(desc).upper().startswith("ACT_SITE") for st, en, r in res for p in range(int(st), int(en) + 1)}
        enzyme_cofactor = True
    else:
        enzyme_cofactor = False

    def add(etype, a, b, category, ident, extra=None):
        a, b = max(1, int(a)), min(L, int(b))
        if b < a:
            return
        els.append({"element": f"{etype}:{ident}", "element_type": etype, "category": category,
                    "side": _side_of(side, a, b) if etype not in ("signal_peptide", "transmembrane") else
                    ("signal" if etype == "signal_peptide" else "tm"),
                    "ref_start": a, "ref_end": b, "topology_source": topo_src, **(extra or {})})

    if sp:
        add("signal_peptide", sp[0], sp[1], "signal_peptide", "1")
    # TM helices: TMbed > Phobius > UniProt
    # (TMbed's verdict stands when it ran, also when it found no helix: Phobius reads signal peptides as TM helices)
    helices = sorted({s for m in matches if _lib(m) == "tmbed" and str(m.get("acc", "")).startswith("TMhelix") for s in _spans(m)})
    if not helices and not tmbed_ran:
        helices = sorted({s for m in matches if _lib(m) == "phobius" and m.get("acc") == "TRANSMEMBRANE" for s in _spans(m)})
        if sp:                                                   # a Phobius helix on the signal peptide is the SP
            helices = [h for h in helices if not (h[0] <= sp[1] and h[1] >= sp[0])]
    if not helices and uni_f:                                    # curated UniProt helices of the canonical
        helices = sorted((int(f["start"]), int(f["end"])) for f in uni_f if f["type"] == "Transmembrane" and f.get("end"))
    for i, (a, b) in enumerate(helices, 1):
        add("transmembrane", a, b, "core" if multipass else "membrane_anchor", str(i))
    # GPI anchor: UniProt lipidation site to the C-terminus (GPI signal)
    for f in uni_f or []:
        if f["type"] == "Lipidation" and "GPI" in str(f.get("desc", "")) and f.get("start"):
            add("gpi_anchor", int(f["start"]), L, "membrane_anchor", "1")
    # domains: domain-level member-DB models (Pfam, SMART, CDD, PROSITE profiles) clustered by location, so one
    # physical domain = one element whatever the number of signatures / InterPro entries describing it
    clusters: Dict[Tuple[str, int], dict] = {}
    for m in matches:
        lib = _lib(m)
        if not lib.startswith(DOMAIN_LIBS):
            continue
        for loc in m.get("loc") or []:
            a, b = int(loc[0]), int(loc[1])
            x = loc[3] if len(loc) > 3 and isinstance(loc[3], dict) else {}
            c = next((v for v in clusters.values()
                      if min(b, v["b"]) - max(a, v["a"]) + 1 >= 0.5 * min(b - a + 1, v["b"] - v["a"] + 1)), None)
            if c is None:
                c = clusters.setdefault(("", len(clusters)), {"a": a, "b": b, "members": []})
            c["a"], c["b"] = min(c["a"], a), max(c["b"], b)
            c["members"].append({"lib": lib, "acc": m.get("acc"), "a": a, "b": b, "hmm": x.get("hmm"),
                                 "sites": x.get("sites", []), "ipr": m.get("ipr") or "",
                                 "name": m.get("ipr_name") or m.get("name") or ""})
    for c in clusters.values():                                 # label: the Pfam member's entry, else the first one
        lead = min(c["members"], key=lambda mm: DOMAIN_LIBS.index(mm["lib"]) if mm["lib"] in DOMAIN_LIBS else 9)
        c["ipr"], c["name"] = lead["ipr"], lead["name"]
        c["key"] = lead["ipr"] or lead["acc"]
        c["iprs"] = {mm["ipr"] for mm in c["members"] if mm["ipr"]}
    enz_tags = {"catalytic", "kinase", "phosphatase"}
    if enzyme_cofactor:
        enzyme_cofactor = bool(act) or any(tags.get(i, set()) & enz_tags for c in clusters.values() for i in c["iprs"])
    emode = "small_molecule" if enzyme_cofactor else mode     # C4: categories of the enzymes of small molecules
    order = sorted(clusters.values(), key=lambda c: c["a"])
    seen_key: Dict[str, int] = {}
    for c in order:
        k = c["key"]
        seen_key[k] = seen_key.get(k, 0) + 1
        t = set().union(*(tags.get(i, set()) for i in c["iprs"])) if c["iprs"] else set()
        s = _side_of(side, c["a"], c["b"])
        if enzyme_cofactor and any(c["a"] <= p <= c["b"] for p in act):
            cat = "catalytic"                                   # the domain carrying the active site (MBOAT of PORCN)
        elif s == "tm":
            cat = "core" if multipass else "membrane_anchor"
        elif emode == "small_molecule":
            cat = "catalytic" if t & {"catalytic", "kinase", "phosphatase"} else "other"
        elif mode == "intracellular":
            cat = "core"
        elif receptor_like and not multipass:
            cat = "signalling" if s == "in" else "binding"
        elif multipass and ecd_binding and receptor_like and s == "out" and not (c["iprs"] & set(GAIN_GPS)):
            cat = "binding"                                     # C12: extracellular module of a multi-pass receptor
        elif multipass:
            cat = "signalling" if s == "in" else "core"
        else:                                                   # ligands, agonists, antagonists
            cat = "cytoplasmic_tail" if s == "in" else "ligand_core"
        cands = [mm for mm in c["members"] if mm["hmm"] and mm["hmm"][2]]
        hmm_best = min(cands, key=lambda mm: DOMAIN_LIBS.index(mm["lib"]) if mm["lib"] in DOMAIN_LIBS else 9) if cands else None
        sites = sorted({site_checks(desc, int(st), int(en), r) for mm in c["members"] for desc, n, res in mm["sites"]
                        for st, en, r in res})
        add("domain", c["a"], c["b"], cat, f"{k}#{seen_key[k]}",
            {"interpro": ",".join(sorted(c["iprs"])), "name": c["name"], "go_tags": ",".join(sorted(t)),
             "signatures": ",".join(sorted({mm["acc"] for mm in c["members"]})),
             "_hmm": hmm_best, "_sites": sites,
             "_members": [{"acc": mm["acc"], "cov": _hmm_cov(mm["hmm"]), "len": mm["b"] - mm["a"] + 1}
                          for mm in c["members"]]})
    # PIRSR functional residues (family-level rules with site annotation), one element per distinct residue set
    pirsr: Dict[tuple, dict] = {}
    for m in matches:
        if _lib(m) != "pirsr":
            continue
        for loc in m.get("loc") or []:
            x = loc[3] if len(loc) > 3 and isinstance(loc[3], dict) else {}
            for desc, n, res in x.get("sites", []):
                checks = tuple(sorted({c for st, en, r in res for c in site_checks(desc, int(st), int(en), r)}))
                if checks:
                    e = pirsr.setdefault(checks, {"desc": desc.split(":")[0], "rules": set()})
                    e["rules"].add(m.get("acc"))
    for checks, e in pirsr.items():
        a, b = checks[0][0], checks[-1][0]
        s = _side_of(side, a, b)
        cat = ("catalytic" if emode == "small_molecule" or e["desc"].upper().startswith("ACT_SITE") else
               "signalling" if s == "in" else "binding" if receptor_like else "ligand_core")
        add("pirsr_site", a, b, cat, f"{e['desc']}:{','.join(str(p) for p, _ in checks)}",
            {"name": e["desc"], "signatures": ",".join(sorted(e["rules"])), "_checks": checks})
    # UniProt motifs and binding / active sites (reference = UniProt canonical only)
    for f in uni_f or []:
        if f["type"] in ("Motif", "Binding site", "Active site") and f.get("start") and f.get("end"):
            a, b = int(f["start"]), int(f["end"])
            s = _side_of(side, a, b)
            if f["type"] == "Active site":
                cat = "catalytic"
            elif emode == "small_molecule":
                cat = "catalytic"
            elif s == "in":
                cat = "signalling"
            else:
                cat = "binding" if receptor_like else "ligand_core"
            add(f["type"].split()[0].lower(), a, b, cat, f"{a}-{b}",
                {"name": f.get("desc") or f.get("ligand", ""), "uniprot_evidence": ";".join(f.get("ev", []))})
    # interfaces with the CellChatDB partners / own complex from PDB structures (UniProt numbering = reference)
    src = (interfaces or {}).get("source", "PDB")
    for kind in ("partner", "complex"):
        pts = tuple((p, seq[p - 1]) for p in (interfaces or {}).get(kind, []) if 1 <= p <= L)
        if pts:
            cat = ("binding" if receptor_like else "ligand_core") if kind == "partner" else "complex_interface"
            if enzyme_cofactor and kind == "partner":
                cat = "other"                                   # C4 over C5: the catalytic core decides

            add("interface", pts[0][0], pts[-1][0], cat, kind, {"name": f"{len(pts)} residues; {src}", "_checks": pts})
    # cytoplasmic tail of single-pass receptors (signalling module when no domain / motif describes it)
    if receptor_like and not multipass and helices:
        a = helices[-1][1] + 1
        if a <= L and _side_of(side, a, L) == "in" and L - a + 1 >= 20:
            add("cytoplasmic_tail", a, L, "signalling", "1")
    return els


def remap_uniprot(u: dict, iface: Optional[Dict[str, List[int]]], canon: str, ref: str):
    """UniProt features / PDB interface positions (UniProt canonical numbering) -> positions on another reference
    protein of the gene, through exact shared blocks; features not fully inside the blocks are dropped."""
    pos = dict(map_positions(blocks(canon, ref), 1, len(canon)))
    feats = []
    for f in u.get("features", []):
        a, b = f.get("start"), f.get("end")
        if a and b and int(a) in pos and int(b) in pos:
            feats.append({**f, "start": pos[int(a)], "end": pos[int(b)]})
    new_iface = {k: ([pos[p] for p in v if p in pos] if k in ("partner", "complex") else v) for k, v in (iface or {}).items()}
    return {**u, "features": feats, "remapped": True}, {k: v for k, v in new_iface.items() if v}


# =========================================================================== M2 preservation per protein
def _hmm_cov(h) -> Optional[float]:
    if not h or not h[2]:
        return None
    return (int(h[1]) - int(h[0]) + 1) / int(h[2])


class PairMap:
    """Reference -> isoform position map of one protein pair (exact shared blocks) + the isoform's matches by
    signature, computed once and shared by all elements of the reference."""

    def __init__(self, ref_seq: str, iso_seq: str, iso_matches: List[dict]):
        import bisect
        self._bisect = bisect
        self.pos = dict(map_positions(blocks(ref_seq, iso_seq), 1, len(ref_seq)))
        self.keys = sorted(self.pos)
        self.iso_len = len(iso_seq)
        self.by_acc: Dict[str, List[list]] = {}
        for m in iso_matches:
            self.by_acc.setdefault(m.get("acc"), []).extend(m.get("loc") or [])

    def pairs(self, a: int, b: int) -> List[Tuple[int, int]]:
        i, j = self._bisect.bisect_left(self.keys, a), self._bisect.bisect_right(self.keys, b)
        return [(p, self.pos[p]) for p in self.keys[i:j]]

    def window(self, a: int, b: int) -> Tuple[int, int]:
        """Isoform positions between the shared residues that flank reference interval [a, b]."""
        i, j = self._bisect.bisect_left(self.keys, a), self._bisect.bisect_right(self.keys, b)
        lo = self.pos[self.keys[i - 1]] if i > 0 else 1
        hi = self.pos[self.keys[j]] if j < len(self.keys) else self.iso_len
        return lo, hi

    def span(self, a: int, b: int) -> int:
        """Number of isoform residues strictly between the shared residues that flank reference interval [a, b]
        (the protein's own end when no shared residue flanks it on that side)."""
        i, j = self._bisect.bisect_left(self.keys, a), self._bisect.bisect_right(self.keys, b)
        lo = self.pos[self.keys[i - 1]] if i > 0 else 0
        hi = self.pos[self.keys[j]] if j < len(self.keys) else self.iso_len + 1
        return max(0, hi - lo - 1)

    @property
    def shared(self) -> set:
        if not hasattr(self, "_shared"):
            self._shared = set(self.pos.values())
        return self._shared


def preserve(el: dict, ref_seq: str, iso_seq: str, pm: PairMap, iso_summary: dict, iso_matches: List[dict]) -> dict:
    """How much of one reference element a protein keeps."""
    a, b = el["ref_start"], el["ref_end"]
    pairs = pm.pairs(a, b)
    n = b - a + 1
    out = {"coverage": round(len(pairs) / n, 3), "ref_seq": ref_seq[a - 1:b],
           "iso_seq": "".join(iso_seq[q - 1] for _, q in pairs), "iso_start": pairs[0][1] if pairs else None,
           "iso_end": pairs[-1][1] if pairs else None}
    et = el["element_type"]
    if et == "signal_peptide":
        out["predicted"] = iso_summary.get("sp")
    elif et == "transmembrane":
        lo, hi = (out["iso_start"], out["iso_end"]) if pairs else (None, None)
        hel = [s for m in iso_matches if _lib(m) in ("tmbed", "phobius") and
               (str(m.get("acc", "")).startswith("TMhelix") or m.get("acc") == "TRANSMEMBRANE") for s in _spans(m)]
        out["predicted"] = bool(lo and any(min(hi, y) - max(lo, x) >= 0 for x, y in hel))
        out["iso_window"] = pm.span(a, b)          # C2: residues in the helix's place (kept + replacing)
    elif et == "domain":
        # the same domain model in the isoform, in the window between the shared residues that flank the reference
        # domain (an alternative exon can replace the domain's own residues): best ratio over the domain's signatures
        # (HMM model coverage where the model has one, else match length), relative to the reference
        h = el.get("_hmm")
        out["hmm_ref"] = round(_hmm_cov(h["hmm"]), 3) if h and _hmm_cov(h["hmm"]) else None
        lo, hi = pm.window(a, b)
        best_ratio, best_cov = 0.0, 0.0
        for mm in el.get("_members") or []:
            for loc in pm.by_acc.get(mm["acc"], ()):
                x0, x1 = int(loc[0]), int(loc[1])
                if min(hi, x1) - max(lo, x0) + 1 < 0.5 * (x1 - x0 + 1):
                    continue
                cov = _hmm_cov((loc[3] or {}).get("hmm")) if len(loc) > 3 and isinstance(loc[3], dict) else None
                r = (cov / mm["cov"]) if (cov is not None and mm["cov"]) else (x1 - x0 + 1) / mm["len"]
                if r > best_ratio:
                    best_ratio, best_cov = r, (cov if cov is not None else best_cov)
        out["hmm_iso"] = round(best_cov, 3)
        out["hmm_ratio"] = round(min(1.0, best_ratio), 3)
        # C3: is the segment that replaces the domain's lost reference residues homologous to them (an alternative
        # exon encoding the same domain) or unrelated (e.g. another reading frame)? None = pure deletion
        rs = "".join(ref_seq[p - 1] for p in range(a, b + 1) if p not in pm.pos)
        iseg = "".join(iso_seq[q - 1] for q in range(lo + 1, hi) if q not in pm.shared) if rs else ""
        if rs and iseg:
            pairs_h, _ = align_positions(rs, iseg)
            out["alt_homology"] = round(len(pairs_h) / min(len(rs), len(iseg)), 3)
        sites = el.get("_sites") or []
        if sites:
            out["sites_total"], out["sites_kept"] = len(sites), sum(_kept(c, pm.pos, iso_seq) for c in sites)
    elif et in ("interface", "pirsr_site"):
        out["sites_total"] = len(el["_checks"])
        out["sites_kept"] = sum(_kept([c], pm.pos, iso_seq) for c in el["_checks"])
    elif et in ("motif", "binding", "active"):
        out["sites_total"] = n
        out["sites_kept"] = sum(1 for p, q in pairs if iso_seq[q - 1] == ref_seq[p - 1])
    return out


def first_stop(seqs: Dict[str, str]) -> Dict[str, str]:
    """C8: translations with internal stops (Ensembl protein_coding_LoF, polymorphic pseudogenes: the reference strain
    carries a frameshift / nonsense allele) are read up to the first stop in every M2 check, as InterProScan already
    is (annotate.job_sequence); the MD5 keys stay those of the DB."""
    return {m: (s.split("*", 1)[0] if "*" in s.rstrip("*") else s) for m, s in seqs.items()}


M2_COLS = ["gene_id_base", "cellchat_gene", "mode", "protein_md5", "is_reference", "element", "element_type",
           "category", "side", "name", "interpro", "signatures", "go_tags", "ref_start", "ref_end", "iso_start",
           "iso_end", "coverage", "predicted", "hmm_ref", "hmm_iso", "hmm_ratio", "sites_total", "sites_kept",
           "topology_source", "uniprot_evidence", "ref_seq", "iso_seq",
           "iso_window",       # C2 (transmembrane): protein residues between the shared residues flanking the helix
           "alt_homology"]     # C3 (domain): aligned share of the segment replacing the domain's lost residues


def build_m2(species: str, cfg: Optional[dict] = None, tags: Optional[Dict[str, set]] = None,
             seqs: Optional[Dict[str, str]] = None, ev: Optional[dict] = None,
             genes_subset: Optional[Iterable[str]] = None,
             interfaces: Optional[Dict[str, Dict[str, List[int]]]] = None) -> "pd.DataFrame":
    import pandas as pd
    from .annotate import uniprot_by_md5
    from .db import summarize_protein

    cfg = cfg or load_config()
    rules = settings(cfg)
    ev = ev if ev is not None else evidence(species, cfg)
    genes = db_table(species, "genes", cfg=cfg)
    prots = db_table(species, "proteins", cfg=cfg)
    if genes_subset is not None:
        keep = set(genes_subset)
        genes, prots = genes[genes["cellchat_gene"].isin(keep)], prots[prots["cellchat_gene"].isin(keep)]
    seqs = seqs if seqs is not None else {**protein_sequences(species, cfg),
                                          **uniprot_canonical_sequences(species, cfg, fetch=False)}
    if _on(rules, "lof_first_stop"):
        seqs = first_stop(seqs)
    tags = tags if tags is not None else go_tags(cfg)[0]
    uni_ref = uniprot_reference_features(species, cfg)
    uni = uniprot_by_md5(species, cfg)
    interfaces = interfaces if interfaces is not None else gene_interfaces(species, cfg)
    summ: Dict[str, dict] = {}

    def summary(m):
        if m not in summ:
            summ[m] = summarize_protein(ev[m]["matches"], uni.get(m), ev[m]["ran"]) if m in ev else {}
        return summ[m]

    by_gene = prots.groupby("gene_id_base")["protein_md5"].apply(list).to_dict()
    rows, t0 = [], time.time()
    for i, g in enumerate(genes.itertuples(index=False), 1):
        ref = g.ref_md5
        if not ref or ref not in seqs or ref not in ev:
            continue
        u = uni_ref.get(g.cellchat_gene)
        iface = interfaces.get(g.cellchat_gene)
        # C6: interfaces of a gene without a reviewed UniProt entry are numbered on its Ensembl reference protein
        ref_numbered = bool(iface) and iface.get("numbering") == "reference" and _on(rules, "reference_fallback")
        if u and u.get("md5") != ref and not ref_numbered:  # UniProt numbering -> reference numbering via shared blocks
            canon = seqs.get(u.get("md5") or "")
            u, iface = remap_uniprot(u, iface, canon, seqs[ref]) if canon else (None, None)
        els = reference_elements(g.cellchat_gene, g.roles, g.mode, seqs[ref], ev[ref]["matches"], summary(ref), u, tags,
                                 iface if (u or ref_numbered) else None,
                                 enzyme_cofactor=_on(rules, "enzyme_cofactors"),
                                 ecd_binding=_on(rules, "multipass_ecd_binding"))
        for m in by_gene.get(g.gene_id_base, []):
            if m not in seqs or m not in ev:
                continue
            pm = PairMap(seqs[ref], seqs[m], ev[m]["matches"])
            for el in els:
                p = preserve(el, seqs[ref], seqs[m], pm, summary(m), ev[m]["matches"])
                rows.append({"gene_id_base": g.gene_id_base, "cellchat_gene": g.cellchat_gene, "mode": g.mode,
                             "protein_md5": m, "is_reference": m == ref,
                             **{k: v for k, v in el.items() if not k.startswith("_")}, **p})
        if i % 200 == 0:
            log(f"   M2: {i:,}/{len(genes):,} genes, {len(rows):,} rows ({time.time() - t0:.0f} s)")
    t = pd.DataFrame(rows).reindex(columns=M2_COLS)
    if genes_subset is None:
        t.to_csv(species_dir(cfg, species) / "m2_elements.tsv.gz", sep="\t", index=False, compression="gzip")
    log(f"[{species}] M2: {len(t):,} element x protein rows, {t['protein_md5'].nunique():,} proteins, "
        f"{t.loc[t['is_reference'], 'element'].count():,} reference elements")
    return t


# =========================================================================== M3 binary per category
THRESHOLDS = {"domain_coverage": 0.9, "hmm_ratio": 0.9, "interface_kept": 0.9, "tm_coverage": 0.9, "sp_coverage": 0.9,
              "gpi_coverage": 0.9, "tail_coverage": 0.8,
              "interface_module": 0.25,      # C1: share of interface residues kept on an intact binding module
              "alt_exon_homology": 0.5,      # C3: aligned share of a replacing segment (homologous alternative exon)
              "netgpi_min_likelihood": None}  # C10: NetGPI likelihood a GPI call needs (None = the server's call)
# rule switches (config `matrices`; all on by default, off = the rules of the 2026-11-05 build). Review:
# curation/gold_standard_misses_review.md (C1-C3, A3 -> C9) and curation/binding_sites_review.md (C4-C8)
RULES = {"partial_interface": True,      # C1: interface kept on an intact overlapping binding domain (>= interface_module)
         "tm_window": True,              # C2: predicted-helix rescue of a partial TM helix needs a same-length segment
         "homologous_exon": True,        # C3: alternative-exon rescues need a homologous replacing segment
         "enzyme_cofactors": True,       # C4: agonist / antagonist enzymes judged by their catalytic core
         "cofactor_partners": True,      # C5: cofactor-only genes bind the ligands of their interactions (True = all
                                         #     cofactor roles, or a list of roles)
         "reference_fallback": True,     # C6: no reviewed UniProt entry -> interfaces on the Ensembl reference protein
         "lof_first_stop": True,         # C8: translations with internal stops are read up to the first stop
         "receptor_trap": True,          # C9: receptor intact except its SP / signal anchor -> trap_intracellular
         "isoform_gpi": True,            # C10: a protein's own GPI signal (NetGPI 1.1) is a membrane anchor
         "n_terminal_extension": True,   # C11: the reference SP kept, with its initiator Met, after an in-frame
                                         #      N-terminal extension (upstream / CUG start, L-VEGF) counts as kept
         "multipass_ecd_binding": True,  # C12: extracellular domains of multi-pass receptors are binding modules
                                         #      (decided by the partner interface when one is known), not 7TM core
         "noncoding_peptide_genes": ("MT-RNR2",)}  # CellChatDB peptides encoded in a non-coding RNA (humanin):
                                                   # their transcripts are unresolved (weight 1), not non_coding
GAIN_GPS = ("IPR000203", "IPR046338", "IPR057244")  # GPS motif / GAIN domain of adhesion GPCRs: stay in the 7TM core
COFACTOR_ROLES = ("agonist", "antagonist", "co_A_receptor", "co_I_receptor")
ENZYME_COFACTOR_ROLES = {"agonist", "antagonist"}
CATEGORIES = ("signal_peptide", "membrane_anchor", "binding", "signalling", "ligand_core", "catalytic", "core")


def settings(cfg: Optional[dict] = None, th: Optional[dict] = None) -> dict:
    """Thresholds + rule switches: defaults, then config `matrices`, then `th`."""
    return {**THRESHOLDS, **RULES, **(((cfg or {}).get("matrices")) or {}), **(th or {})}


def _on(th: Optional[dict], key: str) -> bool:
    v = (th or {}).get(key, RULES[key])
    return bool(v) and str(v).lower() not in ("false", "0", "no", "off")


def _true(x) -> "pd.Series":
    return x.astype(str).str.lower().isin(("true", "1", "1.0"))


def homologous(m2: "pd.DataFrame", th: Optional[dict] = None) -> "pd.Series":
    """C3: is the segment that replaces a domain's reference residues homologous to them (`alt_homology` >=
    alt_exon_homology)? Pure deletions (no replacing residues), M2 files without the column and the rule switched off
    count as homologous (the assumption of the alternative-exon rescues before 2026-11-12)."""
    import pandas as pd

    th = {**THRESHOLDS, **RULES, **(th or {})}
    if not _on(th, "homologous_exon") or "alt_homology" not in m2:
        return pd.Series(True, index=m2.index)
    h = pd.to_numeric(m2["alt_homology"], errors="coerce")
    return h.isna() | (h >= th["alt_exon_homology"])


def element_ok(m2: "pd.DataFrame", th: Optional[dict] = None) -> "pd.Series":
    """Is each reference element kept by the protein (thresholds: THRESHOLDS, config `matrices`)."""
    import numpy as np
    import pandas as pd

    th = {**THRESHOLDS, **RULES, **(th or {})}
    num = lambda c: pd.to_numeric(m2[c], errors="coerce") if c in m2 else pd.Series(np.nan, index=m2.index)
    et = m2["element_type"]
    cov = num("coverage").fillna(0)
    hr = num("hmm_ratio")
    st = num("sites_total")
    sk = num("sites_kept")
    sites_all = st.isna() | (sk >= st)
    pred = _true(m2["predicted"])
    binding_like = m2["category"].isin(("binding", "ligand_core"))
    iso_start = num("iso_start")
    # C2: a predicted helix rescues a partly kept TM helix only when the protein has a segment of about the helix's
    # length between the shared residues that flank it (a replacement, not an in-frame deletion inside the helix);
    # M2 files without `iso_window` (built before 2026-11-12) keep the old rule
    win = num("iso_window")
    n_ref = num("ref_end") - num("ref_start") + 1
    tm_pred = pred & (win.isna() | (win >= th["tm_coverage"] * n_ref)) if _on(th, "tm_window") else pred
    hom_ok = homologous(m2, th)
    # C11: the reference signal peptide, starting with its initiator Met, kept in frame after an N-terminal extension
    # (transcript models annotated from an upstream / non-AUG start, e.g. CUG-initiated L-VEGF): the same mRNA also
    # makes the AUG-initiated protein with the reference signal peptide (PMIDs 11731620, 11563986)
    sp_seq = lambda c: m2[c].astype(str) if c in m2 else pd.Series("", index=m2.index)
    ext = ((iso_start > 3) & (num("ref_start") == 1) & sp_seq("ref_seq").str.startswith("M") &
           sp_seq("iso_seq").str.startswith("M")) if _on(th, "n_terminal_extension") else pd.Series(False, index=m2.index)
    rules = [
        # signal peptide: predicted in the protein itself, or the reference's signal peptide kept as the protein's own
        # N-terminus (the same signal sequence; predictors can miss it, e.g. no SignalP result for that sequence)
        (et == "signal_peptide", pred | ((cov >= th["sp_coverage"]) & ((iso_start <= 3) | ext))),
        (et == "transmembrane", tm_pred | (cov >= th["tm_coverage"])),
        (et == "gpi_anchor", cov >= th["gpi_coverage"]),
        (et == "domain", ((cov >= th["domain_coverage"]) & (hr.isna() | (hr >= th["hmm_ratio"])) & sites_all)
                         # an alternative exon encoding the same full model keeps a binding / ligand domain (FGFR IIIb /
                         # IIIc, NRG1 alpha / beta); in signalling / catalytic domains (kinase, TIR) it does not.
                         # C3: the replacing segment must be homologous to the residues it replaces
                         | ((cov < th["domain_coverage"]) & (hr >= th["hmm_ratio"]) & binding_like & hom_ok)),
        (et.isin(("motif", "binding", "active", "pirsr_site")), sk >= st),
        (et == "interface", sk >= th["interface_kept"] * st),
        (et == "cytoplasmic_tail", cov >= th["tail_coverage"]),
    ]
    ok = np.select([m.to_numpy() for m, _ in rules], [v.fillna(False).to_numpy(dtype=bool) for _, v in rules], False)
    return pd.Series(ok.astype(bool), index=m2.index)


def build_m3(species: str, cfg: Optional[dict] = None, m2: Optional["pd.DataFrame"] = None,
             th: Optional[dict] = None, write: bool = True, netgpi: Optional[Dict[str, dict]] = None) -> "pd.DataFrame":
    """Per (gene, protein): for each category whether the reference has it (`<cat>_ref`) and whether the protein
    keeps it (`<cat>_ok`), the basis of binding / ligand core (interface from PDB structures, else domains) and the
    elements that failed. Binding and ligand core rest on the PDB interface with the CellChatDB partners when one is
    known (kept: >= interface_kept of its residues, or the domain carrying it is the same model, fully matched); the
    signalling module on the cytoplasmic domains when there are any, else on motifs / sites + the cytoplasmic tail
    (for pure co-receptors a bare tail without annotated motifs / sites is not required).
    C10 (`isoform_gpi`): a protein predicted GPI-anchored by NetGPI 1.1 on its own sequence (`netgpi`: {MD5: call},
    default the cache of annotate.netgpi_for_species) keeps the membrane anchor even when the reference's TM / GPI
    elements are lost (`own_gpi_anchor` = 1). GPI anchors are added in the ER, so only for genes whose reference has
    a signal peptide (export itself stays the signal-peptide requirement); no NetGPI call = the rules as before."""
    import pandas as pd

    cfg = cfg or load_config()
    th = settings(cfg, th)
    if m2 is None:
        m2 = pd.read_csv(species_dir(cfg, species) / "m2_elements.tsv.gz", sep="\t", dtype=str, keep_default_na=False)
    m2 = m2.copy()
    m2["ok"] = element_ok(m2, th)
    # interface kept also when the residues differ but the domain carrying it is the same model, fully matched
    # (alternative exons encoding the same domain: FGFR IIIb / IIIc, NRG1 alpha / beta EGF domains; C3: with a
    # replacing segment homologous to the replaced residues)
    num = lambda c: pd.to_numeric(m2[c], errors="coerce")
    dom = m2[(m2["element_type"] == "domain") & m2["category"].isin(("binding", "ligand_core"))]
    dom = dom.assign(a=num("ref_start")[dom.index], b=num("ref_end")[dom.index],
                     hmm_ok=(num("hmm_ratio")[dom.index] >= th["hmm_ratio"]) & homologous(dom, th),
                     intact=(num("hmm_ratio")[dom.index] >= th["hmm_ratio"]) &
                            (num("coverage")[dom.index] >= th["domain_coverage"]))
    # C1 (modular binding interface): a PDB contact map sums several structural modules; a whole module deleted
    # lowers affinity, residues lost inside a module break its fold. The interface counts as kept when an
    # overlapping binding domain is intact and >= interface_module of its residues remain (PRLR deltaS1, IL3RA SP2)
    partial = _on(th, "partial_interface")
    for idx in m2.index[(m2["element_type"] == "interface") & ~m2["ok"]]:
        r = m2.loc[idx]
        a, b = float(r["ref_start"]), float(r["ref_end"])
        d = dom[(dom["gene_id_base"] == r["gene_id_base"]) & (dom["protein_md5"] == r["protein_md5"]) &
                (dom["category"] == r["category"]) & (dom["a"] <= b) & (dom["b"] >= a)]
        if len(d) and d["hmm_ok"].all():
            m2.loc[idx, "ok"] = True
            m2.loc[idx, "name"] = f"{r['name']}; same domain models (alternative exon)"
        elif partial and len(d) and d["intact"].any() and \
                float(r["sites_kept"] or 0) >= th["interface_module"] * float(r["sites_total"] or 0) > 0:
            m2.loc[idx, "ok"] = True
            m2.loc[idx, "name"] = f"{r['name']}; partial interface on an intact binding module"
    use = pd.Series(True, index=m2.index)
    for cat in ("binding", "ligand_core"):                   # interface decides where a structure is known
        has_if = m2[(m2["category"] == cat) & (m2["element_type"] == "interface")].groupby("gene_id_base").size()
        use &= ~((m2["category"] == cat) & m2["gene_id_base"].isin(has_if.index) & (m2["element_type"] != "interface"))
    # signalling module: cytoplasmic domains when the receptor has them (kinase, TIR, death domain ...), else the
    # docking motifs / sites together with the cytoplasmic tail (JAK-dependent cytokine receptors)
    sig_dom = m2[(m2["category"] == "signalling") & (m2["element_type"] == "domain")]["gene_id_base"].unique()
    use &= ~((m2["category"] == "signalling") & m2["gene_id_base"].isin(sig_dom) & (m2["element_type"] != "domain"))
    # the cytoplasmic tail of a pure co-receptor without annotated domain / motif / site is not required (it signals
    # through the receptor it assists)
    roles = db_table(species, "genes", cfg=cfg, usecols=["gene_id_base", "roles"]).drop_duplicates("gene_id_base")
    co_only = set(roles.loc[roles["roles"].map(lambda r: bool(r) and set(r.split(";")) <= {"co_A_receptor", "co_I_receptor"}),
                            "gene_id_base"])
    sig_any = m2[(m2["category"] == "signalling") & (m2["element_type"] != "cytoplasmic_tail")]["gene_id_base"].unique()
    use &= ~((m2["element_type"] == "cytoplasmic_tail") & ~m2["gene_id_base"].isin(sig_any) & m2["gene_id_base"].isin(co_only))
    m2 = m2[use]
    keys = ["gene_id_base", "cellchat_gene", "mode", "protein_md5", "is_reference"]
    g = m2.groupby(keys + ["category"])
    agg = g["ok"].all().unstack("category")
    failed = m2[~m2["ok"]].groupby(keys)["element"].apply(lambda x: ";".join(x))
    out = pd.DataFrame(index=agg.index)
    for c in CATEGORIES:
        out[f"{c}_ref"] = agg[c].notna().astype(int) if c in agg else 0
        out[f"{c}_ok"] = agg[c].map({True: 1, False: 0}) if c in agg else pd.NA
    basis = m2[m2["category"].isin(("binding", "ligand_core"))].groupby("gene_id_base")["element_type"].agg(
        lambda x: "interface" if (x == "interface").any() else "domains")
    # C4: enzyme cofactors (agonist / antagonist only, with a catalytic element: PORCN, NOTUM) are judged by their
    # catalytic core, as the enzymes of small-molecule ligands; this takes precedence over a partner interface (C5)
    if _on(th, "enzyme_cofactors"):
        enz_roles = set(roles.loc[roles["roles"].map(lambda r: bool(r) and set(r.split(";")) <= ENZYME_COFACTOR_ROLES),
                                  "gene_id_base"])
        cat_genes = set(m2.loc[(m2["category"] == "catalytic") & (m2["mode"] != "small_molecule"), "gene_id_base"])
        basis = basis.reindex(basis.index.union(pd.Index(sorted(enz_roles & cat_genes))))
        basis[basis.index.isin(enz_roles & cat_genes)] = "catalytic core"
    out = out.reset_index()
    out["binding_basis"] = out["gene_id_base"].map(basis).fillna("")
    out["failed_elements"] = out.set_index(keys).index.map(failed).fillna("")
    tm = m2[m2["element_type"] == "transmembrane"].groupby(keys)["ok"].agg(["size", "sum"]).reset_index()
    out = out.merge(tm.rename(columns={"size": "n_tm_ref", "sum": "n_tm_kept"}), on=keys, how="left")
    out[["n_tm_ref", "n_tm_kept"]] = out[["n_tm_ref", "n_tm_kept"]].fillna(0).astype(int)
    out = own_gpi(out, netgpi_or_cache(species, cfg, netgpi), th)
    if write:
        out.to_csv(species_dir(cfg, species) / "m3_binary.tsv.gz", sep="\t", index=False, compression="gzip")
        log(f"[{species}] M3: {len(out):,} proteins x {len(CATEGORIES)} categories")
    return out


def netgpi_or_cache(species: str, cfg: dict, netgpi: Optional[Dict[str, dict]] = None) -> Dict[str, dict]:
    """NetGPI calls given, else the species' cache ({} when there is none, or for a toy config without resources)."""
    if netgpi is not None:
        return {k.upper(): v for k, v in netgpi.items()}
    try:
        return netgpi_calls(species, cfg)
    except (KeyError, TypeError, OSError):
        return {}


def own_gpi(m3: "pd.DataFrame", calls: Dict[str, dict], th: Optional[dict] = None) -> "pd.DataFrame":
    """C10: M3 + the protein's own NetGPI call (`netgpi` 1 / 0 / '' = not predicted, `netgpi_omega`,
    `netgpi_likelihood`) and `own_gpi_anchor` (1 = predicted GPI-anchored, likelihood >= netgpi_min_likelihood when
    set, gene reference with a signal peptide, rule isoform_gpi on); such a protein keeps its membrane anchor."""
    import pandas as pd

    th = {**THRESHOLDS, **RULES, **(th or {})}
    out = m3.copy()
    rec = out["protein_md5"].astype(str).str.upper().map(lambda m: calls.get(m))
    has = rec.map(lambda r: isinstance(r, dict))
    out["netgpi"] = rec.map(lambda r: int(bool(r["gpi"])) if isinstance(r, dict) else "")
    out["netgpi_omega"] = rec.map(lambda r: r.get("omega") if isinstance(r, dict) and r.get("omega") is not None else "")
    out["netgpi_likelihood"] = rec.map(lambda r: r.get("likelihood") if isinstance(r, dict) and
                                       r.get("likelihood") is not None else "")
    lmin = th.get("netgpi_min_likelihood")
    lmin = None if lmin in (None, "", "null", "None") else float(lmin)
    call = has & rec.map(lambda r: isinstance(r, dict) and bool(r["gpi"]) and
                         (lmin is None or (r.get("likelihood") is not None and float(r["likelihood"]) >= lmin)))
    sp_ref = pd.to_numeric(out["signal_peptide_ref"], errors="coerce").fillna(0) == 1
    own = call & sp_ref & _on(th, "isoform_gpi")
    out["own_gpi_anchor"] = own.astype(int)
    if "membrane_anchor_ref" in out:
        mref = pd.to_numeric(out["membrane_anchor_ref"], errors="coerce").fillna(0) == 1
        out.loc[own & mref, "membrane_anchor_ok"] = 1
    return out


# =========================================================================== M4 classes
CLASSES = ("competent", "no_signal", "decoy_soluble", "decoy_membrane", "trap_intracellular", "non_coding", "unresolved")
CODING = {"protein_coding", "protein_coding_LoF", "IG_C_gene", "IG_D_gene", "IG_J_gene", "IG_V_gene", "TR_C_gene",
          "TR_D_gene", "TR_J_gene", "TR_V_gene"}


def _core_ok(r: dict, ok) -> Tuple[bool, str]:
    """Ligand-side structural core: ligand core + binding + multi-pass core; for enzyme cofactors (C4, M3
    `binding_basis` = catalytic core) the catalytic elements + multi-pass core (TM helices of membrane enzymes)."""
    if r.get("binding_basis") == "catalytic core":
        return ok("catalytic") and ok("core"), "catalytic core lost"
    return ok("ligand_core") and ok("binding") and ok("core"), f"ligand core lost ({r.get('binding_basis') or 'domains'})"


def protein_class(r: dict, roles: str, active_forms: str = "", soluble_function: str = "",
                  rules: Optional[dict] = None) -> Tuple[str, str]:
    """M3 row (+ gene roles, curated active forms / soluble function) -> (class, reason).
    Ligands: a type I ligand (signal peptide) that loses its anchor is secreted (active unless curated as a decoy);
    a type II ligand (no signal peptide: the TM helix is its signal anchor) that loses it cannot enter the ER.
    Receptors (C9, `rules` receptor_trap): intact except for the signal peptide / signal anchor -> trap_intracellular
    (not exported); also binding or signalling module lost -> no_signal."""
    trap = _on(rules, "receptor_trap")
    def ref(c):
        return int(r.get(f"{c}_ref") or 0) == 1

    def ok(c):                                                 # category kept, or not required by the reference
        v = r.get(f"{c}_ok")
        return (not ref(c)) or (v is not None and str(v) not in ("", "nan", "<NA>") and int(float(v)) == 1)

    role = set(filter(None, (roles or "").split(";")))
    receptor_like = bool(role & {"receptor", "co_A_receptor", "co_I_receptor"})
    mode = r.get("mode") or "unknown"
    multipass = int(r.get("n_tm_ref") or 0) >= 2
    if mode == "intracellular" or (multipass and receptor_like):
        if not ok("core") or not ok("binding") or not ok("membrane_anchor"):
            return "no_signal", "core / binding / membrane helices lost"
        return ("competent", "") if ok("signalling") else ("no_signal", "signalling module lost")
    if receptor_like and mode not in ("secreted", "secreted_binding", "small_molecule"):
        if not ok("binding"):
            return "no_signal", f"binding lost ({r.get('binding_basis') or 'no binding elements'})"
        if not ok("signal_peptide"):
            if trap and ok("membrane_anchor") and ok("signalling"):
                return "trap_intracellular", "signal peptide lost: receptor not exported, binding and signalling kept"
            return "no_signal", "signal peptide lost: not exported"
        if not ok("membrane_anchor"):
            if trap and ref("membrane_anchor") and not ref("signal_peptide"):    # type II: the TM is the signal anchor
                return (("trap_intracellular", "signal anchor (type II TM) lost: receptor not exported, binding and "
                                               "signalling kept") if ok("signalling") else
                        ("no_signal", "signal anchor (type II TM) and signalling module lost: not exported"))
            return "decoy_soluble", "membrane anchor lost, signal peptide and binding kept"
        if not ok("signalling"):
            return "decoy_membrane", "signalling module lost, anchor and binding kept"
        return "competent", ""
    if mode == "small_molecule":
        return ("competent", "") if ok("catalytic") else ("no_signal", "catalytic core lost")
    core_ok, why = _core_ok(r, ok)
    if not core_ok:
        return "no_signal", why
    if mode in ("secreted", "ecm", "secreted_binding"):
        return ("competent", "") if ok("signal_peptide") else ("trap_intracellular", "signal peptide lost: retained")
    if mode in ("membrane", "membrane_gpi", "membrane_and_soluble"):
        if not ok("signal_peptide"):
            return "trap_intracellular", "signal peptide lost: retained"
        if not ok("membrane_anchor"):
            if not ref("signal_peptide"):
                return "trap_intracellular", "signal anchor (type II TM) lost: no entry into the ER"
            if (soluble_function or "").lower() in ("decoy", "antagonist") or (active_forms or "") == "membrane":
                return "decoy_soluble", "membrane anchor lost: soluble form curated as decoy / inactive"
            return "competent", "membrane anchor lost: secreted soluble form of the ligand"
        return "competent", ""
    return "competent", ""                                     # secreted_unconventional, unknown: core kept


LIGAND_MEMBRANE_MODES = ("membrane", "membrane_gpi", "membrane_and_soluble")


def evidence_class(r: dict, roles: str, active_forms: str = "", soluble_function: str = "",
                   location: str = "") -> Optional[Tuple[str, str]]:
    """Class of a protein whose location is known from experiment (UniProt '[Isoform N]: Secreted', experimental
    evidence). The location replaces the predicted topology (export + anchor); binding, ligand core and signalling
    stay as the rules found them. None = the location does not decide: structural loss (binding / core lost),
    enzymes of small-molecule ligands and intracellular-acting genes, multi-pass receptors outside the cell, or a
    location other than surface / secreted / intracellular."""
    if location not in ("surface", "secreted", "intracellular"):
        return None
    mode = r.get("mode") or "unknown"
    if mode in ("intracellular", "small_molecule"):
        return None

    def ok(c):
        v = r.get(f"{c}_ok")
        return int(float(r.get(f"{c}_ref") or 0)) != 1 or (v not in (None, "", "nan", "<NA>") and int(float(v)) == 1)

    role = set(filter(None, (roles or "").split(";")))
    receptor_like = bool(role & {"receptor", "co_A_receptor", "co_I_receptor"})
    multipass = int(float(r.get("n_tm_ref") or 0)) >= 2
    src = f"UniProt (experimental): isoform {location}"
    if receptor_like and mode not in ("secreted", "secreted_binding"):
        if not ok("binding") or (multipass and not ok("core")):
            return None
        if location == "intracellular":
            return "no_signal", src + ", not at the cell surface"
        if multipass:
            return None
        if location == "secreted":
            return "decoy_soluble", src + ", binding kept"
        return ("competent", src) if ok("signalling") else ("decoy_membrane", src + ", signalling module lost")
    if not _core_ok(r, ok)[0]:
        return None
    if location == "intracellular":
        return "trap_intracellular", src + ": retained"
    if location == "secreted" and mode in LIGAND_MEMBRANE_MODES and (
            (soluble_function or "").lower() in ("decoy", "antagonist") or (active_forms or "") == "membrane"):
        return "decoy_soluble", src + ", soluble form curated as decoy / inactive"
    return "competent", src


def uniprot_isoform_evidence(species: str, cfg: Optional[dict] = None) -> Tuple[Dict[Tuple[str, str], dict], Dict[str, set]]:
    """Experimental UniProt locations per protein: (gene, MD5) -> locations, PMIDs, displayed. A non-displayed isoform
    counts only with its own statement ('[Isoform 2]: Secreted'); the displayed (canonical) protein takes the entry's
    statements and its own. Also gene -> locations of the canonical protein."""
    iso: Dict[Tuple[str, str], dict] = {}
    canon: Dict[str, set] = {}
    for st in uniprot_isoform_statements(species, cfg, experimental_only=True):
        if st["canonical"]:
            canon.setdefault(st["gene"], set()).add(st["location"])
        if st["canonical"] or st["explicit"]:
            d = iso.setdefault((st["gene"], st["md5"]), {"locs": set(), "pmids": set(), "isoform": st["isoform"],
                                                         "displayed": st["canonical"]})
            d["locs"].add(st["location"])
            d["pmids"].update(st["pmids"])
    return iso, canon


def located_class(r: dict, roles: str, active_forms: str, soluble_function: str, location: str,
                  normal: set, rules: Optional[dict] = None) -> Optional[Tuple[str, str]]:
    """Class of a protein (not the gene's DB reference) whose single location is known from experiment. `normal` =
    where the gene's canonical protein is (UniProt, experimental; else the rules' location of the reference protein).
    Same place as the canonical (always so for the displayed UniProt isoform itself): the topology losses the rules
    saw (signal peptide, anchor) did not happen, so the class follows binding / core / signalling (an intracellular
    gene stays as the rules say). Different place: `evidence_class`."""
    if location in normal:
        if location == "intracellular":
            return None
        rr = dict(r)
        rr["signal_peptide_ok"] = "1"
        if location == "surface":
            rr["membrane_anchor_ok"], rr["n_tm_kept"] = "1", r.get("n_tm_ref") or "0"
        c, why = protein_class(rr, roles, active_forms, soluble_function, rules)
        return c, f"UniProt (experimental): {location}, as the canonical protein" + (f"; {why}" if why else "")
    return evidence_class(r, roles, active_forms, soluble_function, location)


ISOFORM_LOCATIONS = "isoform_locations_curated.tsv"


def curated_isoform_classes(species: str, folder: Optional[str] = None) -> Dict[str, dict]:
    """tx_id_base -> {class, location, pmids, ...} from curation/isoform_locations_curated.tsv: literature exceptions
    at the isoform level (a location the rules cannot see, e.g. an ER-retained isoform with an intact signal peptide).
    They set the final `class` (`evidence` = curated_literature); the validations score `rule_class`."""
    import pandas as pd
    from .modes import CURATION_DIR

    f = Path(folder or CURATION_DIR) / ISOFORM_LOCATIONS
    if not f.exists():
        return {}
    d = pd.read_csv(f, sep="\t", dtype=str, keep_default_na=False)
    out = {}
    for r in d[d["species"] == species].to_dict("records"):
        if r["class"] not in CLASSES:
            raise ValueError(f"{ISOFORM_LOCATIONS}: unknown class {r['class']!r} ({r['gene']})")
        for tx in (x.strip() for x in r["tx_id_base"].split(";") if x.strip()):
            out[tx] = r
    return out


def build_m4(species: str, cfg: Optional[dict] = None, m3: Optional["pd.DataFrame"] = None,
             uniprot_evidence: bool = True, write: bool = True) -> "pd.DataFrame":
    """Per transcript record of the CellChatDB genes (release bits as in isoforms.tsv.gz): class one-hot + reason.
    `rule_class` is what the structural rules say (M3 -> `protein_class`; this is what the validations score).
    `class` is the class used by IsoChat: the rule class, unless UniProt states this isoform's location with
    experimental evidence and that location changes the class (`evidence_class`; `evidence` = uniprot_experimental),
    or a curated isoform location says otherwise (`curated_isoform_classes`; `evidence` = curated_literature).
    Only proteins other than the gene's DB reference, with a single stated location, count (`located_class`):
    non-displayed isoforms with their own statement, and the displayed isoform when the DB reference is another
    protein."""
    import pandas as pd

    cfg = cfg or load_config()
    rules = settings(cfg)
    if m3 is None:
        m3 = pd.read_csv(species_dir(cfg, species) / "m3_binary.tsv.gz", sep="\t", dtype=str, keep_default_na=False)
    genes = db_table(species, "genes", cfg=cfg).drop_duplicates("gene_id_base").set_index("gene_id_base")
    uev, canon = uniprot_isoform_evidence(species, cfg) if uniprot_evidence else ({}, {})
    rows3 = m3.to_dict("records")
    ref_loc = {r["gene_id_base"]: predicted_location(r) for r in rows3 if str(r.get("is_reference")) in ("1", "True")}
    pc = {}
    for r in rows3:
        g = genes.loc[r["gene_id_base"]] if r["gene_id_base"] in genes.index else {}
        args = (g.get("roles", ""), g.get("active_forms", ""), g.get("soluble_function", ""))
        rule = protein_class(r, *args, rules=rules)
        final, evidence, loc, pmids = rule, "rules", "", ""
        u = uev.get((r.get("cellchat_gene", ""), r["protein_md5"]))
        if u and str(r.get("is_reference")) not in ("1", "True"):
            loc, pmids = "+".join(sorted(u["locs"])), ";".join(sorted(u["pmids"]))
            normal = canon.get(r.get("cellchat_gene", "")) or {ref_loc.get(r["gene_id_base"], "")}
            e = located_class(r, *args, location=next(iter(u["locs"])), normal=normal,
                              rules=rules) if len(u["locs"]) == 1 else None
            if e and e[0] != rule[0]:
                final, evidence = e, "uniprot_experimental"
        pc[(r["gene_id_base"], r["protein_md5"])] = (final, rule, evidence, loc, pmids)
    iso = db_table(species, "isoforms", cfg=cfg)
    rows = []
    for t in iso.itertuples(index=False):
        if t.tx_biotype not in CODING or not t.protein_md5:
            c = (("non_coding", t.tx_biotype or "no CDS"),) * 2 + ("rules", "", "")
        elif t.cds_start_NF == "True" or t.cds_end_NF == "True":
            c = (("unresolved", "incomplete CDS (start / end not found)"),) * 2 + ("rules", "", "")
        elif (t.gene_id_base, t.protein_md5) in pc:
            c = pc[(t.gene_id_base, t.protein_md5)]
            if t.tx_biotype == "protein_coding_LoF" and _on(rules, "lof_first_stop"):     # C8: tag the LoF models
                tag = "reference-strain LoF allele (protein_coding_LoF, read up to the first stop)"
                c = ((c[0][0], f"{c[0][1]}; {tag}" if c[0][1] else tag),
                     (c[1][0], f"{c[1][1]}; {tag}" if c[1][1] else tag)) + tuple(c[2:])
        else:
            c = (("unresolved", "no reference protein / no evidence"),) * 2 + ("rules", "", "")
        rows.append((c[0][0], c[0][1], c[1][0], c[1][1], c[2], c[3], c[4]))
    out = iso[["tx_id", "tx_id_base", "tx_name", "gene_id_base", "cellchat_gene", "gene_name", "tx_biotype",
               "protein_md5", "releases"]].copy()
    cols = ["class", "reason", "rule_class", "rule_reason", "evidence", "uniprot_location", "uniprot_pmids"]
    out[cols] = pd.DataFrame(rows, columns=cols, index=out.index)
    # peptides of CellChatDB encoded in a non-coding RNA (humanin in MT-RNR2): not judged by the rules, weight 1
    ncp = rules.get("noncoding_peptide_genes") or ()
    ncp = set([ncp] if isinstance(ncp, str) else ncp) if str(ncp).lower() not in ("false", "0", "no", "off") else set()
    hitp = out["cellchat_gene"].isin(ncp) & (out["class"] == "non_coding")
    out.loc[hitp, ["class", "reason", "rule_class", "rule_reason"]] = [
        "unresolved", "peptide encoded in a non-coding RNA (CellChatDB ligand): not judged by the rules"] * 2
    cur = curated_isoform_classes(species, cfg.get("curation_dir"))
    hit = out["tx_id_base"].isin(list(cur)) & ~out["class"].isin(("non_coding", "unresolved"))
    for i in out.index[hit]:
        r = cur[out.at[i, "tx_id_base"]]
        out.loc[i, ["class", "reason", "evidence", "uniprot_location", "uniprot_pmids"]] = [
            r["class"], f"curated isoform location: {r['location']}", "curated_literature", r["location"], r["pmids"]]
    for c in CLASSES:
        out[c] = (out["class"] == c).astype(int)
    out["decoy_type"] = out["class"].where(out["class"].isin(("decoy_soluble", "decoy_membrane", "trap_intracellular")), "")
    if write:
        out.to_csv(species_dir(cfg, species) / "m4_classes.tsv.gz", sep="\t", index=False, compression="gzip")
    n_ev = out.loc[out["evidence"] == "uniprot_experimental"].drop_duplicates(["gene_id_base", "protein_md5"])
    log(f"[{species}] M4: {len(out):,} transcript records: " + ", ".join(f"{k} {v:,}" for k, v in
                                                                      out["class"].value_counts().items())
        + f"; {len(n_ev)} proteins reclassified by experimental UniProt isoform locations, "
        + f"{int(hit.sum())} transcript records by curated isoform locations")
    return out


# =========================================================================== validation against the gold standard
GOLD_EXPECTED = {"competent": "competent", "membrane_only": "competent", "secreted_only": "competent",
                 "decoy_soluble": "decoy_soluble", "soluble_agonist": "decoy_soluble",
                 "decoy_membrane": "decoy_membrane", "trap_intracellular": "trap_intracellular",
                 "loss_of_function": "no_signal", "ligand_antagonist": "competent"}
NON_SPLICE = re.compile(r"not a splice isoform|translation initiation|CUG-initiated|AUG-initiated", re.I)


def gold_rows(species: str, cfg: Optional[dict] = None, folder: Optional[str] = None) -> "pd.DataFrame":
    """Gold-standard isoforms (curation/gold_standard_*.tsv) of a species with their protein MD5 (via the UniProt
    isoform sequence, else via the Ensembl transcript named in an optional `ensembl_transcript` column) and whether a structural rule can decide them: antagonist ligand isoforms are structurally
    intact, and isoforms made by alternative translation initiation are not transcript isoforms."""
    import pandas as pd
    from .modes import CURATION_DIR, GOLD_FILES

    cfg = cfg or load_config()
    gold = pd.concat([pd.read_csv(f, sep="\t", dtype=str, keep_default_na=False)
                      for f in ((Path(folder) if folder else CURATION_DIR) / n for n in GOLD_FILES)])
    gold = gold[gold["species"] == species].copy()
    acc2md5 = {}
    for r in JsonlStore(annotation_dir(cfg, species) / CACHE["uniprot"], "gene").records():
        for e in r.get("entries", []):
            if e.get("md5"):
                acc2md5[e["acc"]] = e["md5"]
                acc2md5.setdefault(f"{e['acc']}-1", e["md5"])
            for i in e.get("isoforms", []):
                if i.get("md5"):
                    acc2md5[i["acc"]] = i["md5"]
    gold["uniprot_acc"] = gold["uniprot_isoform"].str.split(";").str[0].str.strip()
    gold["protein_md5"] = gold["uniprot_acc"].map(acc2md5).fillna("")
    gold["mapped_by"] = gold["protein_md5"].ne("").map({True: "uniprot", False: ""})
    if "ensembl_transcript" in gold.columns:     # a row may name the Ensembl transcript of the isoform (evaluation only)
        tx = db_table(species, "transcripts", cfg=cfg)
        tx2md5 = {t: m for t, m in zip(tx["tx_id_base"], tx["protein_md5"].fillna("")) if m}
        ens = gold["ensembl_transcript"].fillna("").str.split(";").str[0].str.strip().str.split(".").str[0]
        hit = gold["protein_md5"].eq("") & ens.isin(list(tx2md5))
        gold.loc[hit, "protein_md5"] = ens[hit].map(tx2md5)
        gold.loc[hit, "mapped_by"] = "ensembl_transcript"
    gold["expected"] = gold["class"].map(GOLD_EXPECTED).fillna("")
    gold["transcript_isoform"] = ~gold["exon_structure"].str.contains(NON_SPLICE)
    gold["structure_can_tell"] = (gold["class"] != "ligand_antagonist") & gold["transcript_isoform"]
    return gold.reset_index(drop=True)


def predict_gold(gold: "pd.DataFrame", m3: "pd.DataFrame", genes: "pd.DataFrame",
                 rules: Optional[dict] = None) -> "pd.DataFrame":
    """Predicted class per gold isoform from M3 (+ the genes table), and the agreement at two levels: the class, and
    the weight it gets in IsoChat (signals: competent / unresolved = 1; does not: everything else = 0).
    A gold `trap_intracellular` row is expected as `trap_intracellular` for ligands and receptors alike (trap
    criterion of 2026-11-12; receptors reach it through rule C9, `receptor_trap`)."""
    import pandas as pd

    genes = genes.drop_duplicates("cellchat_gene").set_index("cellchat_gene")
    by_key = {(r["cellchat_gene"], r["protein_md5"]): r for r in m3.to_dict("records")}
    by_md5 = {r["protein_md5"]: r for r in m3.to_dict("records")}
    rows = []
    for g in gold.to_dict("records"):
        md5 = g["protein_md5"]
        r = by_key.get((g["gene"], md5)) or (by_md5.get(md5) if md5 else None)
        gi = genes.loc[r["cellchat_gene"]] if r and r["cellchat_gene"] in genes.index else {}
        pred, why = protein_class(r, gi.get("roles", ""), gi.get("active_forms", ""),
                                  gi.get("soluble_function", ""), rules) if r else ("", "")
        rows.append({"gene": g["gene"], "isoform": g.get("isoform_name", ""), "uniprot_isoform": g["uniprot_acc"],
                     "gold_class": g["class"], "expected": g["expected"], "structure_can_tell": g["structure_can_tell"],
                     "mapped": "in DB" if r else ("UniProt isoform not among Ensembl proteins" if md5 else
                                                  "no UniProt isoform accession"),
                     "predicted": pred, "reason": why, "binding_basis": (r or {}).get("binding_basis", ""),
                     "failed_elements": (r or {}).get("failed_elements", ""), "pmids": g.get("pmids", "")})
    v = pd.DataFrame(rows)
    w = lambda c: c.isin(("competent", "unresolved")).astype(int)
    v["agree"] = (v["predicted"] == v["expected"]) & (v["mapped"] == "in DB")
    v["agree_weight"] = (w(v["predicted"]) == w(v["expected"])) & (v["mapped"] == "in DB")
    return v


def validate_gold(species: str, cfg: Optional[dict] = None, m3: Optional["pd.DataFrame"] = None,
                  folder: Optional[str] = None) -> "pd.DataFrame":
    """Gold standard -> predicted classes; writes validation_gold_standard.tsv and logs both agreement levels."""
    import pandas as pd

    cfg = cfg or load_config()
    if m3 is None:
        m3 = pd.read_csv(species_dir(cfg, species) / "m3_binary.tsv.gz", sep="\t", dtype=str, keep_default_na=False)
    v = predict_gold(gold_rows(species, cfg, folder), m3, db_table(species, "genes", cfg=cfg), settings(cfg))
    v.to_csv(species_dir(cfg, species) / "validation_gold_standard.tsv", sep="\t", index=False)
    m = v[(v["mapped"] == "in DB") & v["structure_can_tell"]]
    if len(m):
        log(f"[{species}] gold standard: {len(v)} isoforms, {len(m)} mapped and structurally decidable; "
            f"signals yes / no {m['agree_weight'].mean():.2f}, class {m['agree'].mean():.2f}")
    return v


def threshold_sensitivity(species: Sequence[str], cfg: Optional[dict] = None, grid: Optional[Dict[str, Sequence[float]]] = None,
              m2: Optional[Dict[str, "pd.DataFrame"]] = None) -> Tuple["pd.DataFrame", dict]:
    """Sensitivity of the class calls to the rule thresholds (the rules themselves are fixed; nothing is fitted).
    Every threshold set of the grid is scored on the gold standard, and a leave-one-out check asks how much a
    threshold set chosen on the other isoforms would gain on each held-out one: if the LOO agreement equals the
    agreement of the fixed (a priori) thresholds, the calls do not depend on fine-tuning them.
    Returns (table of every threshold set with its agreement, summary)."""
    import itertools
    import pandas as pd

    cfg = cfg or load_config()
    grid = grid or {"interface_kept": (0.5, 0.6, 0.7, 0.8, 0.9), "domain_coverage": (0.7, 0.8, 0.9),
                    "hmm_ratio": (0.7, 0.8, 0.9), "tail_coverage": (0.3, 0.5, 0.8)}
    base = settings(cfg)
    data = {}
    for sp in species:
        gold = gold_rows(sp, cfg)
        gold = gold[gold["structure_can_tell"] & (gold["protein_md5"] != "")]
        genes = db_table(sp, "genes", cfg=cfg)
        t = m2[sp] if m2 and sp in m2 else pd.read_csv(species_dir(cfg, sp) / "m2_elements.tsv.gz", sep="\t", dtype=str,
                                                        keep_default_na=False)
        data[sp] = (gold, genes, t[t["gene_id_base"].isin(set(t.loc[t["protein_md5"].isin(set(gold["protein_md5"])),
                                                                      "gene_id_base"]))])
    keys = list(grid)
    rows, hits = [], []
    for combo in itertools.product(*(grid[k] for k in keys)):
        th = {**base, **dict(zip(keys, combo))}
        vv = []
        for sp, (gold, genes, t) in data.items():
            m3 = build_m3(sp, cfg, m2=t, th=th, write=False)
            vv.append(predict_gold(gold, m3, genes, th).assign(species=sp))
        v = pd.concat(vv, ignore_index=True)
        v = v[v["mapped"] == "in DB"]
        rows.append({**dict(zip(keys, combo)), "n": len(v), "class": v["agree"].mean(), "weight": v["agree_weight"].mean()})
        hits.append(v["agree"].to_numpy())
    table = pd.DataFrame(rows).sort_values(["class", "weight"], ascending=False).reset_index(drop=True)
    import numpy as np
    H = np.vstack(hits).astype(float)                                  # combos x isoforms
    tot = H.sum(axis=1)
    loo = [H[np.argmax(tot - H[:, i]), i] for i in range(H.shape[1])]   # best combo without isoform i, judged on i
    best = table.iloc[0].to_dict()
    return table, {"best": {k: best[k] for k in keys}, "best_class_agreement": round(best["class"], 3),
                   "loo_class_agreement": round(float(np.mean(loo)), 3), "n_isoforms": int(H.shape[1]),
                   "current": {k: base[k] for k in keys}}


# =========================================================================== QC: Ensembl canonical isoforms
def canonical_check(species: str, release: int, cfg: Optional[dict] = None,
                    m4: Optional["pd.DataFrame"] = None) -> "pd.DataFrame":
    """Ensembl canonical isoform of every CellChatDB gene in a release and its class. Canonical isoforms are expected
    to be functional, so non-competent ones are worth a look (a sanity check, not a validation)."""
    import pandas as pd

    cfg = cfg or load_config()
    i = db_manifest(species, cfg)["release"].index(release)
    iso = db_table(species, "isoforms", cfg=cfg)
    iso = iso[(iso["releases"].str[i] == "1") & iso["canonical"].astype(str).str.lower().isin(("true", "1"))]
    if m4 is None:
        m4 = pd.read_csv(species_dir(cfg, species) / "m4_classes.tsv.gz", sep="\t", dtype=str, keep_default_na=False)
    m4 = m4[m4["releases"].str[i] == "1"].drop_duplicates("tx_id")
    out = iso.drop_duplicates("gene_id_base")[["cellchat_gene", "tx_name", "tx_id", "aa_len"]].merge(
        m4[["tx_id", "class", "reason"]], on="tx_id", how="left")
    bad = ~out["class"].isin(("competent", "unresolved", "non_coding"))
    log(f"[{species}] e{release} Ensembl canonical isoforms: {len(out):,}; non-competent {int(bad.sum())} "
        f"({100 * bad.mean():.1f}%)")
    return out.assign(non_competent=bad)


def binding_candidates(species: str, cfg: Optional[dict] = None, write: bool = True) -> "pd.DataFrame":
    """Curation queue for curation/binding_sites_curated.tsv: genes whose binding rests on all reference domains (no
    PDB / curated interface) and where complete coding proteins are called no_signal because a domain was lost.
    Genes whose Ensembl canonical / MANE protein is among them come first (likely an optional domain in the reference)."""
    import pandas as pd

    cfg = cfg or load_config()
    d = species_dir(cfg, species)
    m3 = pd.read_csv(d / "m3_binary.tsv.gz", sep="\t", dtype=str, keep_default_na=False)
    m4 = pd.read_csv(d / "m4_classes.tsv.gz", sep="\t", dtype=str, keep_default_na=False)
    iso = db_table(species, "isoforms", cfg=cfg)
    flag = lambda c: iso[c].astype(str).str.lower().isin(("true", "1")) if c in iso else False
    principal = set(iso.loc[flag("canonical") | flag("mane_select"), "protein_md5"])
    hit = m4[m4["reason"].isin(("binding lost (domains)", "ligand core lost (domains)"))].drop_duplicates(
        ["gene_id_base", "protein_md5"])
    hit = hit.merge(m3[["gene_id_base", "protein_md5", "failed_elements"]], on=["gene_id_base", "protein_md5"], how="left")
    rows = []
    for g, x in hit.groupby("cellchat_gene"):
        lost = sorted({e for f in x["failed_elements"] for e in f.split(";") if e.startswith("domain:")})
        rows.append({"gene": g, "proteins_binding_lost": len(x), "principal_affected": bool(set(x["protein_md5"]) & principal),
                     "domains_lost": ";".join(lost), "examples": ";".join(x["tx_name"].head(5))})
    out = pd.DataFrame(rows).sort_values(["principal_affected", "proteins_binding_lost"], ascending=False)
    if write:
        from .modes import CURATION_DIR
        f = Path(cfg.get("curation_dir") or CURATION_DIR) / f"binding_candidates_{species}.tsv"
        out.to_csv(f, sep="\t", index=False)
        log(f"[{species}] binding-residue curation queue: {len(out)} genes ({int(out['principal_affected'].sum())} with "
            f"the canonical / MANE protein affected) -> {f.name}")
    return out


# =========================================================================== independent validation: UniProt isoforms
SURFACE_LOC = ("cell membrane", "cell surface", "apical cell membrane", "basolateral cell membrane", "membrane raft",
               "cell junction", "synapse", "postsynaptic cell membrane", "presynaptic cell membrane", "cell projection",
               "membrane", "lateral cell membrane", "peripheral membrane")


def _uniprot_location(loc: str) -> str:
    l = loc.lower()
    if l.startswith("secreted"):
        return "secreted"
    if l.startswith(SURFACE_LOC) and not any(x in l for x in ("endoplasmic", "golgi", "endosome", "lysosome",
                                                               "mitochondri", "nucle", "vesicle", "peroxisom")):
        return "surface"
    return "intracellular"


def predicted_location(r: dict) -> str:
    """Where the rules place a protein, from its M3 row: surface (membrane anchor / TM helices kept, or C10 its own
    GPI signal `own_gpi_anchor`, and exported),
    secreted (exported without an anchor, or an unconventionally secreted ligand), intracellular (not exported: signal
    peptide or signal anchor lost, or neither in the reference protein)."""
    def ref(c):
        return int(float(r.get(f"{c}_ref") or 0)) == 1

    def ok(c):
        v = r.get(f"{c}_ok")
        return (not ref(c)) or (v not in (None, "", "nan", "<NA>") and int(float(v)) == 1)

    mode = r.get("mode") or ""
    n_tm_ref, n_tm_kept = int(float(r.get("n_tm_ref") or 0)), int(float(r.get("n_tm_kept") or 0))
    exported = ok("signal_peptide")
    own_gpi = str(r.get("own_gpi_anchor") or "0") in ("1", "1.0", "True")   # C10: own GPI signal (NetGPI)
    if mode == "intracellular":
        return "intracellular"
    if ref("membrane_anchor") or n_tm_ref >= 2 or own_gpi:
        anchored = own_gpi or (ok("membrane_anchor") if ref("membrane_anchor") else n_tm_kept >= 1)
        if not exported:
            return "intracellular"
        if anchored:
            return "surface"
        return "secreted" if ref("signal_peptide") else "intracellular"      # type II: the TM was the signal anchor
    if mode == "secreted_unconventional":
        return "secreted"
    if not ref("signal_peptide"):
        return "intracellular"          # no signal peptide, no TM helix: not exported (enzymes, nuclear receptors)
    return "secreted" if exported else "intracellular"


def uniprot_isoform_statements(species: str, cfg: Optional[dict] = None, experimental_only: bool = True) -> List[dict]:
    """UniProt subcellular-location statements of the CellChatDB genes, one per statement, mapped to protein MD5:
    gene, uniprot, isoform, md5, canonical (the displayed isoform), explicit (made for a named isoform,
    '[Isoform 2]: Secreted', rather than for the entry), location (surface / secreted / intracellular), pmids.
    Processed chains are skipped (not transcript isoforms)."""
    from .modes import EXPERIMENTAL_ECO

    cfg = cfg or load_config()
    out = []
    for rec in JsonlStore(annotation_dir(cfg, species) / CACHE["uniprot"], "gene").records():
        for e in gene_entries(rec)[:1]:
            names = {}
            for n in e.get("isoform_names", []):
                for alias in [n.get("name", "")] + list(n.get("synonyms") or []):
                    names[alias] = (n.get("ids") or [""])[0], n.get("status") == "Displayed"
            acc2md5 = {i["acc"]: i["md5"] for i in e.get("isoforms", []) if i.get("md5")}
            for s in e.get("subcell", []):
                if "loc" not in s:
                    continue
                if experimental_only and not any(x.split("|")[0] in EXPERIMENTAL_ECO for x in s.get("ev", [])):
                    continue
                mol = s.get("molecule", "")
                if not mol:
                    md5, canonical, iso, explicit = e.get("md5"), True, "canonical", False
                elif mol.startswith("Isoform "):
                    iid, disp = names.get(mol[len("Isoform "):].strip(), ("", False))
                    md5 = e.get("md5") if disp else acc2md5.get(iid)
                    canonical, iso, explicit = disp, iid or mol, True
                else:
                    continue
                if not md5:
                    continue
                out.append({"gene": rec["gene"], "uniprot": e.get("acc"), "isoform": iso, "md5": md5,
                            "canonical": canonical, "explicit": explicit, "location": _uniprot_location(s["loc"]),
                            "pmids": {x.split("PubMed:")[1] for x in s.get("ev", []) if "PubMed:" in x}})
    return out


def validate_uniprot(species: str, cfg: Optional[dict] = None, m3: Optional["pd.DataFrame"] = None,
                     experimental_only: bool = True) -> "pd.DataFrame":
    """Independent test of the rules: UniProt subcellular location of individual isoforms ('[Isoform 2]: Secreted',
    experimental evidence codes by default) for the CellChatDB genes, mapped to our proteins by sequence, against the
    location the rules imply (`predicted_location`). The rules never read these isoform statements (they use the
    isoforms' predicted signal peptide / TM / domains and the reference protein), so this is a held-out check. It
    scores the rules (M3 -> `protein_class`), not the final M4 classes, where these statements may override the
    predicted location (`build_m4`, column `evidence`).
    Writes validation_uniprot.tsv; `canonical` marks the displayed UniProt isoform (an easy case, reported apart).
    Genes of non-protein ligands (mode small_molecule: synthesizing enzymes, transporters) are left out: their class
    rests on the catalytic core, so a location says nothing about the rules (fixed 2026-11-13)."""
    import pandas as pd

    cfg = cfg or load_config()
    if m3 is None:
        m3 = pd.read_csv(species_dir(cfg, species) / "m3_binary.tsv.gz", sep="\t", dtype=str, keep_default_na=False)
    by_key = {(r["cellchat_gene"], r["protein_md5"]): r for r in m3.to_dict("records")}
    labels: Dict[Tuple[str, str, bool], dict] = {}
    for st in uniprot_isoform_statements(species, cfg, experimental_only):
        d = labels.setdefault((st["gene"], st["md5"], st["canonical"]),
                              {"uniprot": st["uniprot"], "isoform": st["isoform"], "locs": set(), "pmids": set()})
        d["locs"].add(st["location"])
        d["pmids"].update(st["pmids"])
    rows, out_of_scope = [], set()
    for (gene, md5, canonical), d in labels.items():
        r = by_key.get((gene, md5))
        if r and r.get("mode") == "small_molecule":       # enzymes / transporters of non-protein ligands: their class
            out_of_scope.add(gene)                         # rests on the catalytic core, not on a location
            continue
        pred = predicted_location(r) if r else ""
        rows.append({"gene": gene, "uniprot": d["uniprot"], "isoform": d["isoform"], "canonical": canonical,
                     "protein_md5": md5, "uniprot_location": "+".join(sorted(d["locs"])),
                     "in_db": r is not None, "predicted_location": pred,
                     "agree": bool(r) and pred in d["locs"], "pmids": ";".join(sorted(d["pmids"]))})
    v = pd.DataFrame(rows)
    if out_of_scope:
        log(f"[{species}] UniProt location test: {len(out_of_scope)} small-molecule-ligand genes left out (class by "
            f"catalytic core, not location): {', '.join(sorted(out_of_scope))}")
    v.to_csv(species_dir(cfg, species) / "validation_uniprot.tsv", sep="\t", index=False)
    if len(v):
        alt = v[v["in_db"] & ~v["canonical"]]
        can = v[v["in_db"] & v["canonical"]]
        log(f"[{species}] UniProt isoform locations ({'experimental' if experimental_only else 'all'}): "
            f"{len(v)} isoforms, {int(v['in_db'].sum())} in the DB; alternative isoforms {alt['agree'].mean():.2f} "
            f"agreement (n = {len(alt)}), displayed isoforms {can['agree'].mean():.2f} (n = {len(can)})")
    return v
