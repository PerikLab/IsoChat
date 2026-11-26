"""
isochat.annotate — protein evidence for the IsoChat DB through public APIs (batched, resumable).

Per species, for any number of prepared releases (resources/refprep/<REF>/):

1. UniProt          reviewed entries of the CellChatDB genes: subcellular location per molecule, isoform
                    names, Signal / Transmembrane / Topological domain / Lipidation (GPI) / Chain / Binding and
                    active sites / Motif / Domain / Alternative sequence with evidence codes, Ensembl xrefs and
                    isoform sequences (linked to the Ensembl proteins by sequence MD5)
2. targets          CellChatDB genes -> stable Ensembl gene IDs (gene names, else UniProt xrefs, else CellChatDB
                    synonyms) -> their transcripts in each release -> unique protein MD5s (refprep proteins.fa.gz)
3. Matches API      precomputed InterProScan 6 results for UniParc sequences, 100 MD5s per request:
                    InterPro member DBs (with HMM model coordinates and functional sites) + Phobius, SignalP 6,
                    TMbed, COILS, MobiDB-lite
4. Job Dispatcher   InterProScan 6 jobs for the sequences the Matches API does not know
                    (one sequence per job, at most `max_jobs` at a time, EBI fair use)
5. NetGPI 1.1       GPI-anchor prediction per isoform sequence (DTU Health Tech web server, 2,500 sequences per
                    job, one job at a time) for the proteins of membrane genes (`netgpi_for_species`); used by the
                    M3 rule `isoform_gpi` (an isoform's own GPI signal is its membrane anchor)

Every answer is appended to a JSONL cache in resources/annotation/<species>/ (key = protein MD5, upper case,
or gene symbol). A run stops cleanly on quota / network trouble / time budget (`Stop`) and the next run
continues from the cache. Evidence is release-independent: a sequence is queried once for all releases,
so extra releases cost only their few new sequences.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import TYPE_CHECKING, Dict, Iterable, Iterator, List, Optional, Sequence, Tuple

from .io import iter_fasta, log
from .refs import load_config, prep_dir, resources_dir

if TYPE_CHECKING:
    import pandas as pd

UA = "IsoChat/0.1 (isoform-aware CellChat; protein annotation)"
# topology predictors run on every sequence of each evidence source (no match = negative only if it ran):
# the Matches API carries the InterPro production pipeline (Phobius, SignalP 6, TMbed, COILS, MobiDB-lite);
# the Job Dispatcher iprscan6 default `appl` has Phobius and SignalP-Euk but no TMbed.
RAN = {"matches_api": {"signalp", "tmbed", "phobius", "coils", "mobidb-lite"},
       "interproscan": {"signalp", "phobius", "coils", "mobidb-lite"}}
TAXON = {"homo_sapiens": 9606, "mus_musculus": 10090}
BACKOFF = 10          # seconds; doubled per retry (capped at 300) when no Retry-After is given
# cache files: per match the HMM model coordinates and functional sites; per UniProt entry the subcellular
# location per molecule, isoform names, chain / propeptide / disulfide / binding / active sites, with evidence codes
CACHE = {"matches": "matches_api.jsonl", "scans": "interproscan.jsonl", "jobs": "jobs.jsonl", "uniprot": "uniprot.jsonl",
         "netgpi": "netgpi.jsonl", "netgpi_jobs": "netgpi_jobs.jsonl"}
CELLCHAT_SPECIES = {"homo_sapiens": "human", "mus_musculus": "mouse"}


# =========================================================================== plumbing
class Stop(Exception):
    """Stop the run cleanly (quota, network, time budget); the caches keep everything done so far."""


class ApiError(Exception):
    pass


class Budget:
    def __init__(self, max_minutes: Optional[float] = None):
        self.t_end = time.time() + 60 * max_minutes if max_minutes else None

    def check(self) -> None:
        if self.t_end and time.time() > self.t_end:
            raise Stop("time budget used up")

    def left(self) -> float:
        return float("inf") if self.t_end is None else self.t_end - time.time()


def http(url: str, data: Optional[bytes] = None, headers: Optional[dict] = None, method: Optional[str] = None,
         timeout: int = 120, retries: int = 6, budget: Optional[Budget] = None,
         response_headers: Optional[dict] = None) -> Tuple[int, bytes]:
    """HTTP with back-off. 2xx and 404 are returned; 429 / 5xx / network errors are retried
    (Retry-After honoured) and raise Stop when retries run out; other 4xx raise ApiError.
    `response_headers` receives the answer's headers (lower case) and, as ':url', the final URL after redirects."""
    hdr = {"User-Agent": UA, **(headers or {})}
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=data, headers=hdr, method=method)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if response_headers is not None:
                    response_headers.update({k.lower(): v for k, v in r.headers.items()})
                    response_headers[":url"] = r.geturl()
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            body = e.read() if hasattr(e, "read") else b""
            if e.code == 404:
                return 404, body
            if e.code not in (408, 429, 500, 502, 503, 504):
                raise ApiError(f"HTTP {e.code} {url}: {body[:300]!r}")
            wait = e.headers.get("Retry-After") if e.headers else None
            wait = float(wait) if wait and str(wait).replace(".", "", 1).isdigit() else min(300, BACKOFF * 2 ** attempt)
            why = f"HTTP {e.code}"
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            wait, why = min(300, BACKOFF * 2 ** attempt), f"{type(e).__name__}: {e}"
        if attempt == retries:
            raise Stop(f"{why} after {retries} retries: {url[:120]}")
        if budget is not None and budget.left() < wait:
            raise Stop(f"{why}; no time left to wait {wait:.0f}s")
        log(f"   {why}; retry {attempt + 1}/{retries} in {wait:.0f}s")
        time.sleep(wait)
    raise Stop("unreachable")


def http_json(url: str, payload=None, form: Optional[dict] = None, **kw):
    if payload is not None:
        status, body = http(url, json.dumps(payload).encode(), {"Content-Type": "application/json",
                                                               "Accept": "application/json"}, "POST", **kw)
    elif form is not None:
        status, body = http(url, urllib.parse.urlencode(form, doseq=True).encode(),
                            {"Content-Type": "application/x-www-form-urlencoded"}, "POST", **kw)
    else:
        status, body = http(url, headers={"Accept": "application/json"}, **kw)
    return status, (json.loads(body) if status != 404 and body[:1] in (b"{", b"[") else body.decode(errors="replace"))


class JsonlStore:
    """Append-only JSONL cache keyed by one field; a torn last line (crash) is ignored."""

    def __init__(self, path: Path, key: str):
        self.path, self.key = Path(path), key
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._keys = {r[key] for r in self.records()}

    def records(self) -> Iterator[dict]:
        if not self.path.exists():
            return
        with open(self.path) as fh:
            for line in fh:
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    continue

    def __contains__(self, k) -> bool:
        return k in self._keys

    def __len__(self) -> int:
        return len(self._keys)

    def put(self, rec: dict) -> None:
        with open(self.path, "a") as fh:
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
        self._keys.add(rec[self.key])


def annotation_dir(cfg: dict, species: str) -> Path:
    return resources_dir(cfg) / "annotation" / species


def db_dir(cfg: dict) -> Path:
    return resources_dir(cfg) / "isochat_db"


def md5_of(seq: str) -> str:
    return hashlib.md5(seq.upper().rstrip("*").encode()).hexdigest().upper()


# =========================================================================== targets
def load_cellchatdb(species: str, cfg: Optional[dict] = None) -> Dict[str, "pd.DataFrame"]:
    """Frozen CellChatDB tables (resources/cellchatdb/CellChatDB.<human|mouse>.<table>.csv)."""
    import pandas as pd

    cfg = cfg or load_config()
    d = resources_dir(cfg) / "cellchatdb"
    sp = CELLCHAT_SPECIES[species]
    out = {}
    for tb in ("interaction", "complex", "cofactor", "geneInfo"):
        f = d / f"CellChatDB.{sp}.{tb}.csv"
        if not f.exists():
            raise FileNotFoundError(f"{f} (run IsoChat/2. Export_CellChatDB.ipynb first)")
        t = pd.read_csv(f, dtype=str, keep_default_na=False)
        first = t.columns[0]
        if first in ("", "Unnamed: 0", "X"):
            t = t.set_index(first)
            t.index.name = None
        out[tb] = t
    return out


def cellchat_gene_roles(db: Dict[str, "pd.DataFrame"]) -> "pd.DataFrame":
    """One row per CellChatDB gene: roles (ligand / receptor / agonist / antagonist / co_A_receptor /
    co_I_receptor), number of interactions and pathways. Complexes and cofactor groups are expanded."""
    import pandas as pd

    cx, cf = db["complex"], db["cofactor"]
    sub_cols = [c for c in cx.columns if c.startswith("subunit")]
    cof_cols = [c for c in cf.columns if c.startswith("cofactor")]

    def members(name: str, table, cols) -> List[str]:
        if not name:
            return []
        if name in table.index:
            v = table.loc[name, cols]
            v = [v] if isinstance(v, str) else list(v.values.ravel())
            return [x for x in v if x]
        return [name]

    roles: Dict[str, Dict[str, set]] = {}
    for _, r in db["interaction"].iterrows():
        for role in ("ligand", "receptor"):
            for g in members(r.get(role, ""), cx, sub_cols):
                d = roles.setdefault(g, {"roles": set(), "ix": set(), "pw": set()})
                d["roles"].add(role); d["ix"].add(r.get("interaction_name", "")); d["pw"].add(r.get("pathway_name", ""))
        for role in ("agonist", "antagonist", "co_A_receptor", "co_I_receptor"):
            for grp in [x for x in str(r.get(role, "")).split(",") if x.strip()]:
                for g in members(grp.strip(), cf, cof_cols):
                    d = roles.setdefault(g, {"roles": set(), "ix": set(), "pw": set()})
                    d["roles"].add(role); d["ix"].add(r.get("interaction_name", "")); d["pw"].add(r.get("pathway_name", ""))
    gi = db["geneInfo"]
    known = set(gi["Symbol"]) if "Symbol" in gi.columns else set()
    rows = [{"gene": g, "roles": ";".join(sorted(v["roles"])), "n_interactions": len(v["ix"]),
             "pathways": ";".join(sorted(p for p in v["pw"] if p)), "in_geneInfo": g in known}
            for g, v in roles.items()]
    return pd.DataFrame(rows).sort_values("gene").reset_index(drop=True)


def read_tx_table(ref: str, cfg: dict, usecols: Optional[Sequence[str]] = None) -> "pd.DataFrame":
    import pandas as pd

    f = prep_dir(cfg, ref) / "tx_table.tsv.gz"
    if not f.exists():
        raise FileNotFoundError(f"{f} (1. Build_references.ipynb: download + prepare {ref})")
    t = pd.read_csv(f, sep="\t", dtype=str, keep_default_na=False, usecols=usecols)
    if "protein_md5" in t.columns:
        t["protein_md5"] = t["protein_md5"].str.upper()
    return t


def cellchat_gene_ids(species: str, refs: Sequence[str], cfg: Optional[dict] = None,
                      roles: Optional["pd.DataFrame"] = None) -> Dict[str, str]:
    """Stable Ensembl gene ID -> CellChatDB symbol, over all releases, from databases only:
    1. the symbol is the gene name in some release (renamed genes stay in through their stable ID);
    2. else the gene IDs of the symbol's reviewed UniProt entry (Ensembl cross-references; e.g. mouse Ccl21 ->
       Ccl21a/b/..., H2-D -> H2-D1), needs the UniProt cache (annotate_proteins queries UniProt first);
    3. else a CellChatDB geneInfo synonym that is a gene name in some release.
    Writes resources/annotation/<species>/symbol_map.tsv (symbol, gene_id_base, gene_name, via) and
    unmapped_symbols.tsv (symbols absent from every release: other strains / ALT haplotypes / no ortholog)."""
    import pandas as pd

    cfg = cfg or load_config()
    db = load_cellchatdb(species, cfg)
    roles = cellchat_gene_roles(db) if roles is None else roles
    symbols = set(roles["gene"])
    name_ids: Dict[str, set] = {}                       # gene name (any release) -> stable gene IDs
    id_name: Dict[str, str] = {}
    for ref in refs:
        t = read_tx_table(ref, cfg, usecols=["gene_id_base", "gene_name"]).drop_duplicates()
        for g, n in t.itertuples(index=False):
            name_ids.setdefault(n, set()).add(g)
            id_name[g] = n                              # newest release last wins when refs are oldest first
    out: Dict[str, str] = {}
    rows = []

    def take(sym, ids, via):
        for g in sorted(ids):
            if g not in out:
                out[g] = sym
                rows.append({"symbol": sym, "gene_id_base": g, "gene_name": id_name.get(g, ""), "via": via})

    for sym in sorted(symbols):
        if sym in name_ids:
            take(sym, name_ids[sym], "gene_name")
    missing = sorted(symbols - set(out.values()))
    ustore = annotation_dir(cfg, species) / CACHE["uniprot"]
    if missing and ustore.exists():
        by_sym = {r["gene"]: r for r in JsonlStore(ustore, "gene").records()}
        for sym in missing:
            ids = {x["gene"].split(".")[0] for e in gene_entries(by_sym.get(sym, {})) for x in e.get("ensembl", [])
                   if x.get("gene")}
            take(sym, {g for g in ids if g in id_name}, "uniprot_xref")
    missing = sorted(symbols - set(out.values()))
    gi = db["geneInfo"]
    if missing and "Synonym" in gi.columns:
        syn = dict(zip(gi["Symbol"], gi["Synonym"]))
        for sym in missing:
            alts = [x.strip() for x in str(syn.get(sym, "")).replace(",", " ").split() if x.strip() not in ("", "NA")]
            take(sym, {g for a in alts for g in name_ids.get(a, ())}, "cellchatdb_synonym")
    d = annotation_dir(cfg, species)
    d.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=["symbol", "gene_id_base", "gene_name", "via"]).to_csv(d / "symbol_map.tsv", sep="\t", index=False)
    unmapped = sorted(symbols - set(out.values()))
    (d / "unmapped_symbols.tsv").write_text("symbol\n" + "".join(f"{u}\n" for u in unmapped))
    via = pd.Series([r["via"] for r in rows]).value_counts().to_dict() if rows else {}
    log(f"[{species}] CellChatDB symbols {len(symbols):,}: mapped {len(symbols) - len(unmapped):,} {via}; "
        f"not in any release {len(unmapped)} -> unmapped_symbols.tsv")
    return out


def collect_targets(species: str, refs: Sequence[str], cfg: Optional[dict] = None):
    """-> (targets DataFrame: one row per (ref, transcript) of a CellChatDB gene, {MD5: sequence}, roles)."""
    import pandas as pd

    cfg = cfg or load_config()
    roles = cellchat_gene_roles(load_cellchatdb(species, cfg))
    gene_ids = cellchat_gene_ids(species, refs, cfg, roles)
    parts, seqs = [], {}
    for ref in refs:
        t = read_tx_table(ref, cfg)
        sel = t[t["gene_id_base"].isin(gene_ids.keys())].copy()
        del t
        sel.insert(0, "ref", ref)
        sel["cellchat_gene"] = sel["gene_id_base"].map(gene_ids)
        parts.append(sel)
        need = set(sel["protein_md5"]) - {""} - set(seqs)
        pf = prep_dir(cfg, ref) / "proteins.fa.gz"
        if need and pf.exists():
            for h, s in iter_fasta(pf):
                if h.upper() in need:
                    seqs[h.upper()] = s
    targets = pd.concat(parts, ignore_index=True)
    missing = set(targets["protein_md5"]) - {""} - set(seqs)
    if missing:
        log(f"   {len(missing)} protein MD5s without a sequence in proteins.fa.gz (re-run prepare_reference)")
    log(f"[{species}] {targets['tx_id'].nunique():,} transcripts of {targets['cellchat_gene'].nunique():,} CellChatDB genes, "
        f"{len(seqs):,} unique proteins over {len(refs)} release(s)")
    return targets, seqs, roles


# =========================================================================== match normalisation
def compact_match(m: dict) -> dict:
    """InterProScan-6 / Matches API match -> the fields IsoChat uses (hyphenated keys handled)."""
    sig = m.get("signature") or {}
    lib = sig.get("signatureLibraryRelease") or {}
    ent = sig.get("entry") or {}
    locs = []
    for l in m.get("locations") or []:
        loc = [l.get("start"), l.get("end"), l.get("score")]
        extra = {}
        frags = [[f.get("start"), f.get("end")] for f in l.get("location-fragments") or [] if f.get("start") is not None]
        if len(frags) > 1:
            extra["frags"] = frags
        if l.get("hmmLength") is not None or l.get("hmmStart") is not None:
            extra["hmm"] = [l.get("hmmStart"), l.get("hmmEnd"), l.get("hmmLength"), l.get("hmmBounds")]
        if l.get("envelopeStart") is not None:
            extra["env"] = [l.get("envelopeStart"), l.get("envelopeEnd")]
        sites = []
        for st in l.get("sites") or []:
            res = [[x.get("start"), x.get("end"), x.get("residue")] for x in st.get("siteLocations") or []]
            sites.append([st.get("description", ""), st.get("numLocations", len(res)), res])
        if sites:
            extra["sites"] = sites
        if extra:
            loc.append(extra)
        locs.append(loc)
    out = {"src": m.get("source") or lib.get("library"), "lib": lib.get("library"), "ver": lib.get("version"),
           "acc": sig.get("accession"), "name": sig.get("name"), "desc": sig.get("description"),
           "stype": sig.get("type"), "model": m.get("model-ac"),
           "ipr": ent.get("accession"), "ipr_name": ent.get("name"), "ipr_desc": ent.get("description"),
           "ipr_type": ent.get("type"), "score": m.get("score"), "evalue": m.get("evalue"), "loc": locs}
    go = [x.get("id") for x in ent.get("goXRefs") or [] if x.get("id")]
    if go:
        out["go"] = go
    return out


def parse_ips_json(obj) -> Dict[str, List[dict]]:
    """InterProScan JSON output (job result) -> {MD5: [compact matches]}."""
    out: Dict[str, List[dict]] = {}
    for r in (obj.get("results") or []) if isinstance(obj, dict) else []:
        md5 = (r.get("md5") or "").upper()
        if not md5 and r.get("sequence"):
            md5 = md5_of(r["sequence"])
        out[md5] = [compact_match(m) for m in r.get("matches") or []]
    return out


def parse_ips_tsv(text: str) -> Dict[str, List[dict]]:
    """InterProScan TSV (fallback result type) -> {MD5: [compact matches]} (one location per line)."""
    out: Dict[str, List[dict]] = {}
    for line in text.splitlines():
        f = line.rstrip("\n").split("\t")
        if len(f) < 11 or line.startswith("#"):
            continue
        g = lambda i: f[i] if len(f) > i and f[i] not in ("-", "") else None
        to_num = lambda x: None if x is None else (float(x) if re.match(r"^[-+0-9.eE]+$", x) else None)
        out.setdefault(f[1].upper(), []).append({
            "src": f[3], "lib": f[3], "ver": None, "acc": g(4), "name": None, "desc": g(5), "stype": None,
            "model": None, "ipr": g(11), "ipr_name": None, "ipr_desc": g(12), "ipr_type": None,
            "score": None, "evalue": to_num(g(8)), "loc": [[int(f[6]), int(f[7]), to_num(g(8))]]})
    return out


# =========================================================================== 2 · Matches API
def matches_info(base: str, budget: Optional[Budget] = None) -> dict:
    status, info = http_json(base.rstrip("/") + "/info", budget=budget)
    return info if status == 200 and isinstance(info, dict) else {}


def _analysis_names(info: dict) -> set:
    names = set()
    for a in info.get("analyses") or []:
        n = a if isinstance(a, str) else (a.get("name") or a.get("library") or "")
        names.add(str(n).split()[0].lower())
    return names


def run_matches(md5s: Iterable[str], store: JsonlStore, base: str, batch: int = 100,
                budget: Optional[Budget] = None, pause: float = 0.5) -> dict:
    """Query the Matches API for every MD5 not yet in the cache (found and not-found are both cached)."""
    todo = sorted({m.upper() for m in md5s} - store._keys)
    info = matches_info(base, budget) if todo else {}
    rel = info.get("release")
    if info:
        (store.path.parent / "matches_api_info.json").write_text(json.dumps(info, indent=2))
    log(f"Matches API: {len(todo):,} to query ({len(store):,} cached), InterPro release {rel}")
    n_found = 0
    for i in range(0, len(todo), batch):
        if budget:
            budget.check()
        chunk = todo[i:i + batch]
        status, res = http_json(base.rstrip("/") + "/matches", payload={"md5": chunk}, budget=budget)
        if status != 200 or not isinstance(res, dict):
            raise Stop(f"Matches API answered {status}: {str(res)[:200]}")
        t = time.strftime("%Y-%m-%d %H:%M:%S")
        for r in res.get("results", []):
            md5 = (r.get("md5") or "").upper()
            if md5 in chunk and md5 not in store:
                found = bool(r.get("found", bool(r.get("matches"))))
                n_found += found
                store.put({"md5": md5, "found": found, "matches": [compact_match(m) for m in r.get("matches") or []],
                           "release": rel, "date": t})
        if (i // batch) % 20 == 0:
            log(f"   {min(i + batch, len(todo)):,}/{len(todo):,}")
        time.sleep(pause)
    return {"queried": len(todo), "found": n_found, "release": rel}


# =========================================================================== 3 · Job Dispatcher (InterProScan 6)
def _jd_result_types(base: str, job: str, budget=None) -> List[str]:
    status, body = http(f"{base}/resulttypes/{job}", headers={"Accept": "application/xml"}, budget=budget)
    if status != 200:
        return []
    try:
        root = ET.fromstring(body)
        return [e.text for e in root.iter() if e.tag.endswith("identifier") and e.text]
    except ET.ParseError:
        return []


def jd_result(base: str, job: str, budget=None) -> Dict[str, List[dict]]:
    types = _jd_result_types(base, job, budget)
    pick = next((t for t in ("json", "out", "tsv") if t in types), "json")
    status, body = http(f"{base}/result/{job}/{pick}", budget=budget)
    if status != 200:
        raise ApiError(f"result {job}/{pick}: HTTP {status}")
    text = body.decode(errors="replace")
    if text.lstrip().startswith("{"):
        return parse_ips_json(json.loads(text))
    return parse_ips_tsv(text)


def job_sequence(seq: str) -> Tuple[str, str]:
    """Sequence as the Job Dispatcher accepts it + a note. Ensembl translations of polymorphic pseudogenes
    (e.g. KIR2DS4) carry internal stops ('*'), which InterProScan rejects; the reference genome encodes the
    protein up to the first stop, so that part is scanned and the evidence is flagged."""
    s = seq.upper().rstrip("*")
    if "*" not in s:
        return s, ""
    head = s.split("*", 1)[0]
    return head, f"internal stop: scanned residues 1-{len(head)} of {len(s)}"


def run_scans(md5s: Iterable[str], seqs: Dict[str, str], store: JsonlStore, jobs_path: Path, base: str,
              email: str, max_jobs: int = 25, poll: int = 30, max_attempts: int = 3,
              extra_params: Optional[dict] = None, budget: Optional[Budget] = None) -> dict:
    """InterProScan 6 jobs for MD5s the Matches API does not know. Job IDs are logged in jobs.jsonl, so
    jobs submitted before a stop are collected by the next run (EBI keeps results ~24 h)."""
    if not email or "@" not in email:
        raise Stop("set annotation.email in IsoChat/config.yaml (EBI Job Dispatcher requires a valid address)")
    base = base.rstrip("/")
    jobs: Dict[str, dict] = {}
    if Path(jobs_path).exists():
        for line in open(jobs_path):
            try:
                r = json.loads(line)
                jobs[r["md5"]] = r
            except json.JSONDecodeError:
                continue

    def note(rec: dict) -> None:
        jobs[rec["md5"]] = rec
        with open(jobs_path, "a") as fh:
            fh.write(json.dumps(rec) + "\n")

    todo = [m for m in sorted({x.upper() for x in md5s}) if m not in store and m in seqs]
    stale = 20 * 3600
    active = [m for m in todo if jobs.get(m, {}).get("state") in ("submitted", "running")
              and time.time() - jobs[m]["t"] < stale]
    queue = [m for m in todo if m not in active and jobs.get(m, {}).get("attempts", 0) < max_attempts]
    failed = [m for m in todo if m not in active and m not in queue]
    log(f"InterProScan jobs: {len(todo):,} sequences to scan ({len(active)} running from a previous run, "
        f"{len(failed)} gave up after {max_attempts} attempts)")
    done = 0
    params = {"goterms": "false", "pathways": "false", **(extra_params or {})}
    while queue or active:
        if budget:
            budget.check()
        while queue and len(active) < max_jobs:
            m = queue.pop(0)
            seq, why = job_sequence(seqs[m])
            if len(seq) < 10:
                store.put({"md5": m, "found": False, "matches": [], "note": f"not scanned: {why or 'too short'}",
                           "date": time.strftime("%Y-%m-%d %H:%M:%S")})
                continue
            form = {"email": email, "title": f"IsoChat_{m[:12]}", "sequence": f">{m}\n{seq}", **params}
            try:
                status, job = http_json(f"{base}/run", form=form, budget=budget)
            except ApiError as e:
                msg = str(e)
                if "400" in msg and "sequence" in msg.lower():   # this sequence is rejected: record it, go on
                    log(f"   {m}: sequence rejected by the job dispatcher; recorded, continuing")
                    note({"md5": m, "job": "", "state": "rejected", "t": time.time(), "attempts": max_attempts,
                          "error": msg[:300]})
                    continue
                if params and "400" in msg:              # optional params unknown to this service -> drop them
                    log("   job dispatcher rejected optional parameters; retrying with email/title/sequence only")
                    params = {}
                    queue.insert(0, m)
                    continue
                raise
            job = str(job).strip()
            if status != 200 or not job:
                raise Stop(f"job submission answered {status}: {job[:200]}")
            note({"md5": m, "job": job, "state": "submitted", "t": time.time(), "note": why,
                  "attempts": jobs.get(m, {}).get("attempts", 0) + 1})
            active.append(m)
        time.sleep(poll)
        for m in list(active):
            job = jobs[m]["job"]
            status, st = http(f"{base}/status/{job}", budget=budget)
            st = st.decode().strip().upper() if status == 200 else "NOT_FOUND"
            if st == "FINISHED":
                res = jd_result(base, job, budget)
                matches = res.get(m) or (next(iter(res.values())) if len(res) == 1 else [])
                store.put({"md5": m, "found": True, "matches": matches, "job": job, "note": jobs[m].get("note", ""),
                           "date": time.strftime("%Y-%m-%d %H:%M:%S")})
                note({**jobs[m], "state": "done", "t": time.time()})
                active.remove(m)
                done += 1
            elif st in ("ERROR", "FAILURE", "NOT_FOUND"):
                note({**jobs[m], "state": "failed", "status": st, "t": time.time()})
                active.remove(m)
                if jobs[m]["attempts"] < max_attempts:
                    queue.append(m)
        log(f"   scanned {done:,}; running {len(active)}; queued {len(queue):,}")
    return {"scanned": done, "gave_up": len(failed)}


# =========================================================================== 4 · UniProt
UNIPROT_FIELDS = ("accession,id,gene_primary,gene_names,length,sequence,cc_subcellular_location,cc_alternative_products,"
                  "ft_signal,ft_chain,ft_propep,ft_peptide,ft_transmem,ft_topo_dom,ft_intramem,ft_lipid,"
                  "ft_disulfid,ft_binding,ft_act_site,ft_site,ft_motif,ft_domain,ft_region,ft_var_seq,xref_ensembl")


def _evidence(items) -> List[str]:
    """UniProt evidences -> ['ECO:0000269|PubMed:12345', 'ECO:0000255|PROSITE-ProRule:PRU00114', ...]."""
    out = []
    for ev in items or []:
        code = ev.get("evidenceCode", "")
        src = f"{ev.get('source')}:{ev.get('id')}" if ev.get("source") else ""
        out.append(f"{code}|{src}" if src else code)
    return out


def _uniprot_search(base: str, query: str, fields: str, isoforms: bool = False, budget=None) -> List[dict]:
    """UniProt REST search (paged, 500 per page, `Link: rel="next"` followed)."""
    q = {"format": "json", "query": query, "fields": fields, "size": 500}
    if isoforms:
        q["includeIsoform"] = "true"
    url, out = f"{base}?{urllib.parse.urlencode(q)}", []
    while url:
        hdr: Dict[str, str] = {}
        status, res = http_json(url, budget=budget, timeout=300, response_headers=hdr)
        if status != 200 or not isinstance(res, dict):
            raise Stop(f"UniProt answered {status}: {str(res)[:200]}")
        out += res.get("results", [])
        nxt = re.search(r'<([^>]+)>;\s*rel="next"', hdr.get("link", ""))
        url = nxt.group(1) if nxt else None
    return out


def gene_entries(record: dict) -> List[dict]:
    """Reviewed UniProt entries of a cached gene record: the entries whose primary gene name is the symbol, if any.
    The UniProt search also matches synonyms (NRP2 is a synonym of NELL2, CCR4 of NOCT), and the order of the results
    then decided which entry stood for the gene; a synonym hit is used only when no entry carries the symbol as its
    primary gene name."""
    entries = record.get("entries") or []
    g = (record.get("gene") or "").lower()
    own = [e for e in entries if (e.get("gene") or "").lower() == g]
    return own or entries


def compact_uniprot(e: dict) -> dict:
    seq = (e.get("sequence") or {}).get("value", "")
    feats = []
    for f in e.get("features") or []:
        loc = f.get("location") or {}
        rec = {"type": f.get("type"), "start": (loc.get("start") or {}).get("value"),
               "end": (loc.get("end") or {}).get("value"), "desc": f.get("description", "")}
        ev = _evidence(f.get("evidences"))
        if ev:
            rec["ev"] = ev
        if f.get("ligand"):
            rec["ligand"] = (f["ligand"] or {}).get("name", "")
        feats.append(rec)
    subcell, isoforms = [], []
    for c in e.get("comments") or []:
        if c.get("commentType") == "ALTERNATIVE PRODUCTS":
            # isoform names as used in "[Isoform 2]: Secreted" -> accessions (P08887-2) and which one is displayed
            for iso in c.get("isoforms") or []:
                isoforms.append({"name": (iso.get("name") or {}).get("value", ""),
                                 "synonyms": [s.get("value") for s in iso.get("synonyms") or []],
                                 "ids": iso.get("isoformIds") or [],
                                 "status": iso.get("isoformSequenceStatus", ""),
                                 "note": " ".join(t.get("value", "") for t in (iso.get("note") or {}).get("texts") or []),
                                 "ev": _evidence([ev for t in (iso.get("note") or {}).get("texts") or []
                                                  for ev in t.get("evidences") or []])})
            continue
        if c.get("commentType") != "SUBCELLULAR LOCATION":
            continue
        mol = c.get("molecule", "")
        for sl in c.get("subcellularLocations") or []:
            subcell.append({"molecule": mol, "loc": (sl.get("location") or {}).get("value", ""),
                            "topology": (sl.get("topology") or {}).get("value", ""),
                            "orientation": (sl.get("orientation") or {}).get("value", ""),
                            "ev": _evidence((sl.get("location") or {}).get("evidences"))
                                  + _evidence((sl.get("topology") or {}).get("evidences"))})
        for t in (c.get("note") or {}).get("texts") or []:
            subcell.append({"molecule": mol, "note": t.get("value", ""), "ev": _evidence(t.get("evidences"))})
    xrefs = []
    for x in e.get("uniProtKBCrossReferences") or []:
        if x.get("database") != "Ensembl":
            continue
        p = {d.get("key"): d.get("value") for d in x.get("properties") or []}
        xrefs.append({"tx": x.get("id"), "prot": p.get("ProteinId"), "gene": p.get("GeneId"),
                      "isoform": x.get("isoformId")})
    genes = e.get("genes") or [{}]
    return {"acc": e.get("primaryAccession"), "id": e.get("uniProtkbId"),
            "gene": ((genes[0].get("geneName") or {}).get("value")),
            "synonyms": [s.get("value") for g in genes for s in g.get("synonyms") or []],
            "length": len(seq), "md5": md5_of(seq) if seq else None, "features": feats, "subcell": subcell,
            "isoform_names": isoforms, "ensembl": xrefs}


def run_uniprot(genes: Iterable[str], species: str, store: JsonlStore, base: str, batch: int = 40,
                budget: Optional[Budget] = None, pause: float = 1.0) -> dict:
    """Reviewed UniProt entries per gene symbol (+ isoform sequences). Genes without an entry are cached too."""
    todo = sorted(set(genes) - store._keys)
    log(f"UniProt: {len(todo):,} genes to query ({len(store):,} cached)")
    n_entries = 0
    for i in range(0, len(todo), batch):
        if budget:
            budget.check()
        chunk = todo[i:i + batch]
        q = f"(organism_id:{TAXON[species]}) AND (reviewed:true) AND (" + \
            " OR ".join(f'gene_exact:"{g}"' for g in chunk) + ")"
        entries = [compact_uniprot(e) for e in _uniprot_search(base, q, UNIPROT_FIELDS, budget=budget)]
        accs = [e["acc"] for e in entries if e["acc"]]
        iso: Dict[str, List[dict]] = {}
        if accs:
            iq = " OR ".join(f"accession:{a}" for a in accs)
            for r in _uniprot_search(base, iq, "accession,length,sequence", isoforms=True, budget=budget):
                acc = r.get("primaryAccession", "")
                s = (r.get("sequence") or {}).get("value", "")
                iso.setdefault(acc.split("-")[0], []).append({"acc": acc, "length": len(s), "md5": md5_of(s) if s else None})
        lc = {g.lower(): g for g in chunk}
        by_gene: Dict[str, List[dict]] = {g: [] for g in chunk}
        for e in entries:
            e["isoforms"] = iso.get(e["acc"], [])
            names = [n for n in [e["gene"], *e["synonyms"]] if n]
            hit = [lc[n.lower()] for n in names if n.lower() in lc]
            for g in dict.fromkeys(hit[:1] or []):          # primary name first; else first synonym hit
                by_gene[g].append(e)
        t = time.strftime("%Y-%m-%d %H:%M:%S")
        for g in chunk:
            by_gene[g] = gene_entries({"gene": g, "entries": by_gene[g]})
            store.put({"gene": g, "entries": by_gene[g], "date": t})
            n_entries += len(by_gene[g])
        log(f"   {min(i + batch, len(todo)):,}/{len(todo):,} genes")
        time.sleep(pause)
    return {"queried": len(todo), "entries": n_entries}


# =========================================================================== run everything
def annotate_proteins(species: str, refs: Optional[Sequence[str]] = None, cfg: Optional[dict] = None,
             max_minutes: Optional[float] = None, scan_misses: bool = True, uniprot: bool = True) -> dict:
    """UniProt (by symbol) -> Matches API -> InterProScan jobs for misses, for all CellChatDB proteins of `refs`
    (default: every prepared release of the species' catalog plus the pinned references).
    Safe to interrupt and re-run; returns a status dict ('complete' or the reason it stopped)."""
    cfg = cfg or load_config()
    ann = cfg.get("annotation", {})
    refs = list(refs or prepared_refs(cfg, species))
    if not refs:
        raise FileNotFoundError(f"no prepared reference for {species} (1. Build_references.ipynb)")
    out = annotation_dir(cfg, species)
    out.mkdir(parents=True, exist_ok=True)
    budget = Budget(max_minutes)
    roles = cellchat_gene_roles(load_cellchatdb(species, cfg))
    roles.to_csv(out / "cellchat_roles.tsv", sep="\t", index=False)
    stores = {"matches": JsonlStore(out / CACHE["matches"], "md5"),
              "scans": JsonlStore(out / CACHE["scans"], "md5"),
              "uniprot": JsonlStore(out / CACHE["uniprot"], "gene")}
    status = {"species": species, "refs": refs, "state": "complete"}
    md5s: List[str] = []
    uniprot_stop = None
    try:
        # UniProt first: its Ensembl cross-references map CellChatDB symbols that are no gene name in Ensembl.
        # A UniProt outage does not block InterPro; the next run completes UniProt (and the symbols it maps).
        if uniprot:
            try:
                status["uniprot"] = run_uniprot(roles["gene"], species, stores["uniprot"],
                                                ann.get("uniprot", "https://rest.uniprot.org/uniprotkb/search"), budget=budget)
            except Stop as e:
                uniprot_stop = str(e)
                status["uniprot"] = f"stopped: {e}"
                log(f"UniProt stopped ({e}); going on with InterPro, re-run later to finish UniProt")
        targets, seqs, _ = collect_targets(species, refs, cfg)
        md5s = sorted(set(targets["protein_md5"]) - {""})
        status["proteins"] = len(md5s)
        status["matches_api"] = run_matches(md5s, stores["matches"], ann.get("matches_api", "https://www.ebi.ac.uk/interpro/matches/api"), budget=budget)
        found = {r["md5"] for r in stores["matches"].records() if r.get("found")}
        misses = [m for m in md5s if m in stores["matches"] and m not in found]
        email = ann.get("email", "")
        if scan_misses and misses and "@" not in str(email):
            status["interproscan"] = f"skipped: {len(misses)} sequences need jobs; set annotation.email in config.yaml"
            log(f"   {status['interproscan']}")
        elif scan_misses and misses:
            status["interproscan"] = run_scans(misses, seqs, stores["scans"], out / CACHE["jobs"],
                                               ann.get("job_dispatcher", "https://www.ebi.ac.uk/Tools/services/rest/iprscan6"),
                                               ann.get("email", ""), int(ann.get("max_jobs", 25)),
                                               poll=int(ann.get("poll_seconds", 30)), budget=budget)
    except Stop as e:
        status["state"] = f"stopped: {e}"
        log(f"STOPPED ({e}). Everything done so far is cached; re-run to continue.")
    status.update(coverage(md5s, stores, out / CACHE["jobs"]))
    if status["state"] == "complete" and status["evidence_missing"] > status["unresolvable"]:
        status["state"] = f"incomplete: {status['evidence_missing'] - status['unresolvable']} proteins still to annotate"
    if status["state"] == "complete" and uniprot_stop:
        status["state"] = f"incomplete: UniProt not finished ({uniprot_stop})"
    (out / "status.json").write_text(json.dumps(status, indent=2, default=str))
    return status


def coverage(md5s: Sequence[str], stores: dict, jobs_path: Optional[Path] = None) -> dict:
    found = {r["md5"] for r in stores["matches"].records() if r.get("found")}
    scanned = {r["md5"] for r in stores["scans"].records() if r.get("found")}
    dead = {r["md5"] for r in stores["scans"].records() if not r.get("found")}     # not scannable (recorded)
    if jobs_path is not None and Path(jobs_path).exists():
        last = {}
        for line in open(jobs_path):
            try:
                r = json.loads(line)
                last[r["md5"]] = r
            except json.JSONDecodeError:
                continue
        dead |= {m for m, r in last.items() if r.get("state") == "rejected"}
    queried = stores["matches"]._keys
    n = max(1, len(md5s))
    missing = [m for m in md5s if m not in found and m not in scanned]
    return {"evidence_matches_api": round(len(found & set(md5s)) / n, 4),
            "evidence_interproscan": round(len(scanned & set(md5s)) / n, 4),
            "evidence_missing": len(missing), "unresolvable": sum(1 for m in missing if m in dead),
            "not_yet_queried": sum(1 for m in md5s if m not in queried)}


def prepared_refs(cfg: dict, species: str) -> List[str]:
    """Prepared releases (tx_table present) of a species: pinned references + the catalog."""
    from .refs import catalog

    names = [n for n, r in cfg["references"].items() if r.get("species") == species] + catalog(cfg, species)
    seen = []
    for n in names:
        if n not in seen and (prep_dir(cfg, n) / "tx_table.tsv.gz").exists():
            seen.append(n)
    return seen


# =========================================================================== evidence -> per-protein summary
def evidence(species: str, cfg: Optional[dict] = None) -> Dict[str, dict]:
    """{MD5: {"source": "matches_api"|"interproscan", "ran": analyses, "matches": [...]}} (Matches API wins)."""
    cfg = cfg or load_config()
    out = annotation_dir(cfg, species)
    ran = dict(RAN)
    info_f = out / "matches_api_info.json"
    if info_f.exists():
        names = _analysis_names(json.loads(info_f.read_text()))
        if names:
            ran["matches_api"] = {n for n in RAN["matches_api"] if n in names}
    ev: Dict[str, dict] = {}
    for src, f in (("interproscan", CACHE["scans"]), ("matches_api", CACHE["matches"])):
        for r in JsonlStore(out / f, "md5").records():
            if not r.get("found"):
                continue
            ev[r["md5"]] = {"source": src, "ran": ran[src], "matches": r.get("matches", []),
                            "release": r.get("release"), "note": r.get("note", "")}
    return ev


def uniprot_by_md5(species: str, cfg: Optional[dict] = None) -> Dict[str, dict]:
    """{sequence MD5: {acc, gene, canonical: bool, features (canonical only)}} from the UniProt cache."""
    cfg = cfg or load_config()
    out: Dict[str, dict] = {}
    for r in JsonlStore(annotation_dir(cfg, species) / CACHE["uniprot"], "gene").records():
        for e in gene_entries(r):
            name_of = {i: n["name"] for n in e.get("isoform_names", []) for i in n.get("ids", [])}
            if e.get("md5"):
                out[e["md5"]] = {"acc": e["acc"], "gene": e["gene"], "canonical": True, "features": e["features"],
                                 "subcell": e.get("subcell", []),
                                 "isoform": next((n["name"] for n in e.get("isoform_names", [])
                                                  if n.get("status") == "Displayed"), "")}
            for i in e.get("isoforms", []):
                if i.get("md5") and i["md5"] not in out:
                    out[i["md5"]] = {"acc": i["acc"], "gene": e["gene"], "canonical": False, "features": [],
                                     "isoform": name_of.get(i["acc"], "")}
    return out


# =========================================================================== 5 · NetGPI (GPI anchor per isoform)
# DTU Health Tech web server, the protocol of ragp::get_netGPI: multipart upload -> redirect to the job page
# (jobid=...) -> poll the job page (wait=20) until "Prediction summary" -> tab-separated table per protein
NETGPI = {"server": "https://services.healthtech.dtu.dk/cgi-bin/webface2.fcgi",
          "configfile": "/var/www/html/services/NetGPI-1.1/webface.cf",
          "results": "https://services.healthtech.dtu.dk/services/NetGPI-1.1/tmp"}
NETGPI_MAX = 5000                                   # sequences per job (server limit)
NETGPI_MODES = ("membrane", "membrane_gpi", "membrane_and_soluble")
STANDARD_AA = frozenset("ACDEFGHIKLMNPQRSTVWY")
_NETGPI_LINE = re.compile(r"^\s*(\S+)\s+(\d+)\s+((?:Not\s+)?GPI-Anchored)\s+(\S+)\s+(\S+)", re.I)


class NetGpiRejected(Stop):
    """The server refused a job ('Illegal ...'); the message is the server's."""


def netgpi_sequence(seq: str) -> Tuple[str, str]:
    """Sequence as NetGPI gets it (trailing stop removed) + why it is not submitted ('' = submitted)."""
    s = seq.upper().rstrip("*")
    bad = sorted(set(s) - STANDARD_AA)
    if bad:
        return s, "not predicted: non-standard residues " + "".join(bad)
    return s, ("not predicted: shorter than 10 residues" if len(s) < 10 else "")


def multipart(parts: Sequence[Tuple[str, object, Optional[str]]]) -> Tuple[bytes, str]:
    """multipart/form-data body + its Content-Type; parts = (field, value, file name or None)."""
    boundary = "IsoChat" + hashlib.md5(f"{time.time()}".encode()).hexdigest()
    out = []
    for name, value, fname in parts:
        disp = f'form-data; name="{name}"' + (f'; filename="{fname}"' if fname else "")
        out += [f"--{boundary}\r\nContent-Disposition: {disp}\r\n".encode(),
                b"Content-Type: text/plain\r\n" if fname else b"", b"\r\n",
                value if isinstance(value, bytes) else str(value).encode(), b"\r\n"]
    out.append(f"--{boundary}--\r\n".encode())
    return b"".join(out), f"multipart/form-data; boundary={boundary}"


def parse_netgpi(text: str) -> Dict[str, dict]:
    """output_protein_type.txt -> {ID (upper case): {gpi, omega, likelihood}}. Columns (tab-separated): ID, length,
    'GPI-Anchored' / 'Not GPI-Anchored', omega-site position or '-', likelihood; '#' lines and headers are skipped."""
    out: Dict[str, dict] = {}
    for line in text.splitlines():
        m = None if line.lstrip().startswith("#") else _NETGPI_LINE.match(line)
        if not m:
            continue
        omega = re.search(r"\d+", m.group(4))
        try:
            lik = float(m.group(5))
        except ValueError:
            lik = None
        out[m.group(1).upper()] = {"gpi": not m.group(3).lower().startswith("not"),
                                   "omega": int(omega.group()) if omega else None, "likelihood": lik}
    return out


def _netgpi_refused(page: str) -> None:
    if "Illegal" in page:
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))
        raise NetGpiRejected("NetGPI: " + txt[txt.index("Illegal"):][:300].strip())


def netgpi_submit(fasta: str, server: str = NETGPI["server"], budget: Optional[Budget] = None) -> str:
    """Upload one FASTA (format=short); the job ID is in the URL the server redirects to."""
    body, ctype = multipart([("configfile", NETGPI["configfile"], None),
                             ("uploadfile", fasta.encode(), "isochat.fasta"), ("format", "short", None)])
    hdr: dict = {}
    status, page = http(server, body, {"Content-Type": ctype}, "POST", budget=budget, response_headers=hdr)
    text = page.decode(errors="replace")
    _netgpi_refused(text)
    m = re.search(r"jobid=([A-Za-z0-9_-]+)", hdr.get(":url", "")) or re.search(r"jobid=([A-Za-z0-9_-]+)", text)
    if status != 200 or not m:
        raise Stop(f"NetGPI submission answered {status} without a job id: {re.sub(r'<[^>]+>', ' ', text)[:200]!r}")
    return m.group(1)


def netgpi_result(job: str, server: str = NETGPI["server"], results: str = NETGPI["results"],
                  budget: Optional[Budget] = None, poll: float = 5, max_wait: float = 6 * 3600) -> Dict[str, dict]:
    """Wait for a job (job page with wait=20 until 'Prediction summary'), then read output_protein_type.txt.
    ApiError when the server no longer knows the job (the caller submits the sequences again)."""
    t0 = time.time()
    while True:
        if budget:
            budget.check()
        status, page = http(f"{server}?jobid={job}&wait=20", budget=budget)
        text = page.decode(errors="replace")
        if status == 404:
            raise ApiError(f"NetGPI job {job} unknown to the server")
        if "Prediction summary" in text:
            break
        _netgpi_refused(text)
        if time.time() - t0 > max_wait:
            raise Stop(f"NetGPI job {job} not finished after {max_wait / 3600:.1f} h; re-run to keep waiting")
        time.sleep(poll)
    status, body = http(f"{results.rstrip('/')}/{job}/output_protein_type.txt", budget=budget)
    if status == 404:
        raise ApiError(f"NetGPI job {job}: no output_protein_type.txt")
    return parse_netgpi(body.decode(errors="replace"))


def run_netgpi(seqs: Dict[str, str], store: JsonlStore, budget: Optional[Budget] = None, batch: int = 2500,
               server: str = NETGPI["server"], results: str = NETGPI["results"], jobs_path: Optional[Path] = None,
               pause: float = 30, poll: float = 5, max_wait: float = 6 * 3600) -> dict:
    """NetGPI 1.1 on the sequences {MD5: sequence} not yet in `store` (append-only, key md5; records md5, gpi,
    omega, likelihood, job, date; gpi = null + note for sequences not submitted: non-standard residues, internal
    stops, < 10 residues, or no line in the server's table). One job of `batch` (<= 5000) sequences at a time,
    FASTA IDs = MD5s, `pause` seconds between jobs. Job IDs are logged (netgpi_jobs.jsonl next to the store), so a
    run stopped while the server works (time budget, network) collects that job instead of submitting it again."""
    batch = max(1, min(int(batch), NETGPI_MAX))
    jobs_path = Path(jobs_path or store.path.with_name(CACHE["netgpi_jobs"]))
    now = lambda: time.strftime("%Y-%m-%d %H:%M:%S")
    jobs: Dict[str, dict] = {}
    if jobs_path.exists():
        for line in open(jobs_path):
            try:
                r = json.loads(line)
                jobs[r["job"]] = r
            except (json.JSONDecodeError, KeyError):
                continue

    def note(rec: dict) -> None:
        jobs[rec["job"]] = rec
        with open(jobs_path, "a") as fh:
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")

    todo: Dict[str, str] = {}
    skipped, cached = 0, len(store)
    for m, s in sorted((k.upper(), v) for k, v in seqs.items()):
        if m in store or m in todo:
            continue
        s, why = netgpi_sequence(s)
        if why:
            store.put({"md5": m, "gpi": None, "omega": None, "likelihood": None, "note": why, "date": now()})
            skipped += 1
        else:
            todo[m] = s
    stats = {"jobs": 0, "predicted": 0, "not_predicted": skipped}

    def collect(job: str, md5s: List[str]) -> None:
        try:
            res = netgpi_result(job, server, results, budget, poll, max_wait)
        except NetGpiRejected:
            note({**jobs[job], "state": "rejected", "t": time.time()})
            raise
        for m in md5s:
            if m in store:
                continue
            r = res.get(m)
            if r is None:
                store.put({"md5": m, "gpi": None, "omega": None, "likelihood": None, "job": job,
                           "note": "not predicted: no line in the server's table", "date": now()})
                stats["not_predicted"] += 1
            else:
                store.put({"md5": m, **r, "job": job, "date": now()})
                stats["predicted"] += 1
        note({**jobs[job], "state": "done", "t": time.time()})

    pending = [r for r in jobs.values() if r.get("state") == "submitted" and time.time() - r.get("t", 0) < 20 * 3600
               and any(m in todo for m in r.get("md5s", []))]
    log(f"NetGPI: {len(todo):,} sequences to predict ({skipped} not submittable, {cached:,} cached, "
        f"{len(pending)} job(s) of a previous run to collect)")
    for r in pending:
        try:
            log(f"   collecting job {r['job']} ({len(r['md5s']):,} sequences)")
            collect(r["job"], r["md5s"])
        except ApiError as e:
            log(f"   {e}; submitting its sequences again")
            note({**r, "state": "expired", "t": time.time()})
    queue = [m for m in todo if m not in store]
    for i in range(0, len(queue), batch):
        if budget:
            budget.check()
        if stats["jobs"] or pending:
            time.sleep(pause)                              # one job at a time, a pause between jobs
        chunk = queue[i:i + batch]
        fasta = "".join(f">{m}\n" + "\n".join(todo[m][j:j + 60] for j in range(0, len(todo[m]), 60)) + "\n"
                        for m in chunk)
        job = netgpi_submit(fasta, server, budget)
        note({"job": job, "state": "submitted", "t": time.time(), "n": len(chunk), "md5s": chunk})
        stats["jobs"] += 1
        log(f"   job {job}: {len(chunk):,} sequences ({i + len(chunk):,}/{len(queue):,})")
        try:
            collect(job, chunk)
        except ApiError as e:
            note({**jobs[job], "state": "expired", "t": time.time()})
            raise Stop(f"{e}; re-run to submit again")
    return stats


def netgpi_calls(species: str, cfg: Optional[dict] = None) -> Dict[str, dict]:
    """{MD5: {gpi, omega, likelihood}} from the NetGPI cache (predicted sequences only; {} without a cache)."""
    cfg = cfg or load_config()
    f = annotation_dir(cfg, species) / CACHE["netgpi"]
    if not f.exists():
        return {}
    return {r["md5"].upper(): {"gpi": bool(r["gpi"]), "omega": r.get("omega"), "likelihood": r.get("likelihood")}
            for r in JsonlStore(f, "md5").records() if r.get("gpi") is not None}


def netgpi_targets(species: str, cfg: Optional[dict] = None) -> Dict[str, str]:
    """{MD5: sequence} for NetGPI: every protein of the CellChatDB genes whose DB reference protein is membrane-anchored
    (genes table: `n_tm` >= 1 or `gpi`) or whose mode is membrane / membrane_gpi / membrane_and_soluble (receptors,
    co-receptors and membrane ligands), sequences from the DB's sequences.fa.gz."""
    import pandas as pd
    from .db import db_table, species_dir

    cfg = cfg or load_config()
    g = db_table(species, "genes", cfg=cfg, usecols=["gene_id_base", "mode", "n_tm", "gpi"])
    anchored = (pd.to_numeric(g["n_tm"], errors="coerce").fillna(0) >= 1) | \
               g["gpi"].astype(str).str.lower().isin(("true", "1", "1.0"))
    keep = set(g.loc[anchored | g["mode"].isin(NETGPI_MODES), "gene_id_base"])
    p = db_table(species, "proteins", cfg=cfg, usecols=["gene_id_base", "protein_md5"])
    want = set(p.loc[p["gene_id_base"].isin(keep), "protein_md5"].str.upper()) - {""}
    f = species_dir(cfg, species) / "sequences.fa.gz"
    if not f.exists():
        raise FileNotFoundError(f"{f} (4. Build_IsoChat_matrices.ipynb writes it: M.protein_sequences)")
    return {h.split()[0].upper(): s for h, s in iter_fasta(f) if h.split()[0].upper() in want}


def netgpi_for_species(species: str, cfg: Optional[dict] = None, fetch: bool = True,
                       max_minutes: Optional[float] = None, batch: int = 2500) -> dict:
    """NetGPI 1.1 on the proteins of the membrane genes (`netgpi_targets`), cached in
    resources/annotation/<species>/netgpi.jsonl; fetch=False only reports the cache. Safe to interrupt and re-run;
    returns a status dict ('complete' or the reason it stopped)."""
    cfg = cfg or load_config()
    ann = cfg.get("annotation", {})
    seqs = netgpi_targets(species, cfg)
    store = JsonlStore(annotation_dir(cfg, species) / CACHE["netgpi"], "md5")
    status: dict = {"species": species, "proteins": len(seqs), "state": "complete"}
    if fetch:
        try:
            status.update(run_netgpi(seqs, store, Budget(max_minutes), batch,
                                     server=ann.get("netgpi_server", NETGPI["server"]),
                                     results=ann.get("netgpi_results", NETGPI["results"]),
                                     pause=float(ann.get("netgpi_pause", 30))))
        except Stop as e:
            status["state"] = f"stopped: {e}"
            log(f"STOPPED ({e}). Everything done so far is cached; re-run to continue.")
    calls = netgpi_calls(species, cfg)
    status["gpi_anchored"] = sum(1 for m in seqs if calls.get(m, {}).get("gpi"))
    status["with_prediction"] = sum(1 for m in seqs if m in calls)
    status["not_predictable"] = sum(1 for m in seqs if m in store and m not in calls)
    status["to_do"] = sum(1 for m in seqs if m not in store)
    if status["state"] == "complete" and status["to_do"]:
        status["state"] = f"incomplete: {status['to_do']:,} sequences still to predict" + ("" if fetch else " (fetch=False)")
    return status
