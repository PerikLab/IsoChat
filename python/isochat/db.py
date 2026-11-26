"""
isochat.db — the IsoChat DB: one compact catalog per species over every release.

resources/isochat_db/<species>/
  manifest.json       release order (character i of every `releases` string = releases[i]), per-release counts,
                      CellChatDB / InterPro versions, build date
  transcripts.tsv.gz  every transcript record of every release once; `releases` = membership bit string.
                      A transcript whose name / biotype / tags change between releases has one row per variant.
  isoforms.tsv.gz     the records of CellChatDB genes (same columns and bits) + their CellChatDB symbol
                      [+ class / decoy_type / reason from isochat.rules]
  genes.tsv.gz        CellChatDB genes (stable gene ID): roles, pathways, reference protein + how it was chosen,
                      secretion mode with sources (isochat.modes)
  proteins.tsv.gz     one row per (gene, protein MD5): evidence source, UniProt accession / isoform, topology,
                      domains, comparison to the gene's reference protein [+ protein class from isochat.rules]

Protein evidence is keyed by sequence and the reference protein is chosen once per gene, so only membership
depends on the release: one table instead of a copy per release (human e98-e116: 5.6 M rows -> ~1.0 M records).
Detection (isochat.detect, R isochat_detect_reference) reads the same transcripts table.
"""
from __future__ import annotations

import gzip
import json
import time
from pathlib import Path
from typing import TYPE_CHECKING, Dict, Iterable, List, Optional, Sequence, Tuple

from .annotate import (CACHE, JsonlStore, gene_entries, annotation_dir, cellchat_gene_ids, cellchat_gene_roles, db_dir, evidence,
                       load_cellchatdb, prepared_refs, read_tx_table, uniprot_by_md5)
from .annotate import RAN  # noqa: F401  (re-exported for rules)
from . import __version__
from .io import log, rel
from .refs import catalog, load_config, reference_config, resources_dir

if TYPE_CHECKING:
    import pandas as pd


# =========================================================================== evidence -> per-protein summary
def _span(locs) -> List[Tuple[int, int]]:
    return [(int(l[0]), int(l[1])) for l in locs if l and l[0] is not None and l[1] is not None]


def _merged_len(iv: List[Tuple[int, int]]) -> int:
    total, cur = 0, None
    for s, e in sorted(iv):
        if cur and s <= cur[1] + 1:
            cur[1] = max(cur[1], e)
        else:
            if cur:
                total += cur[1] - cur[0] + 1
            cur = [s, e]
    return total + (cur[1] - cur[0] + 1 if cur else 0)


def _is(m: dict, name: str) -> bool:
    return any(str(m.get(k) or "").lower().startswith(name) for k in ("src", "lib"))


def summarize_protein(matches: List[dict], uni: Optional[dict] = None, ran: Optional[set] = None) -> dict:
    """Topology + domains of one protein from its matches (+ UniProt features for the exact sequence).

    ran   analyses run on this sequence (RAN[source]); a predictor that ran without a match = negative,
          one that did not run = None (unknown)
    sp_*  signal peptide per predictor; sp = SignalP 6 or TMbed or UniProt, else (neither ran) Phobius
    n_tm  TM helices: TMbed, else Phobius, else UniProt
    gpi   UniProt GPI-anchor lipidation (exact canonical sequence only; NetGPI later)
    domains  InterPro entries (Domain / Repeat / Homologous_superfamily / Family) -> merged residues covered
    """
    ran = set(ran) if ran is not None else {n for n in RAN["matches_api"] if any(_is(m, n) for m in matches)}
    s = {"sp_signalp": None, "sp_tmbed": None, "sp_phobius": None, "sp_uniprot": None, "sp_end": None,
         "tm_tmbed": None, "tm_phobius": None, "tm_uniprot": None, "tm_ranges": "", "gpi": None,
         "disorder": 0, "coils": 0}
    if "signalp" in ran:
        sp = [m for m in matches if _is(m, "signalp") and str(m.get("acc", "")).startswith("SignalP-Sec")]
        euk = [m for m in sp if "eukarya" in str(m.get("model") or "")] or sp
        s["sp_signalp"] = bool(euk)
        if euk and euk[0]["loc"]:
            s["sp_end"] = euk[0]["loc"][0][1]
    if "tmbed" in ran:
        tb = [m for m in matches if _is(m, "tmbed")]
        s["sp_tmbed"] = any(m.get("acc") == "Signal_peptide" for m in tb)
        helices = [l for m in tb if str(m.get("acc", "")).startswith("TMhelix") for l in _span(m["loc"])]
        s["tm_tmbed"] = len(helices)
        s["tm_ranges"] = ";".join(f"{a}-{b}" for a, b in sorted(helices))
    if "phobius" in ran:
        ph = [m for m in matches if _is(m, "phobius")]
        s["sp_phobius"] = any(m.get("acc") == "SIGNAL_PEPTIDE" for m in ph)
        tm = sorted(l for m in ph if m.get("acc") == "TRANSMEMBRANE" for l in _span(m["loc"]))
        s["tm_phobius"] = len(tm)
        if not s["tm_ranges"] and tm:
            s["tm_ranges"] = ";".join(f"{a}-{b}" for a, b in tm)
    if uni and uni.get("canonical"):
        f = uni["features"]
        s["sp_uniprot"] = any(x["type"] == "Signal" for x in f)
        s["tm_uniprot"] = sum(1 for x in f if x["type"] == "Transmembrane")
        s["gpi"] = any(x["type"] == "Lipidation" and "GPI" in (x.get("desc") or "") for x in f)
    s["disorder"] = sum(len(_span(m["loc"])) for m in matches if _is(m, "mobidb"))
    s["coils"] = sum(len(_span(m["loc"])) for m in matches if _is(m, "coils"))
    first = lambda *k: next((s[x] for x in k if s[x] is not None), None)
    # signal peptide: SignalP 6 or TMbed or UniProt (either one predicting it is enough: the Matches API has no
    # SignalP result for some sequences, and on canonical UniProt sequences where SignalP is silent but TMbed predicts
    # a signal peptide, UniProt annotates one in 81-86%); Phobius only when neither SignalP nor TMbed ran
    if any(s[x] is True for x in ("sp_signalp", "sp_tmbed", "sp_uniprot")):
        s["sp"] = True
    elif s["sp_signalp"] is not None or s["sp_tmbed"] is not None:
        s["sp"] = False
    else:
        s["sp"] = first("sp_phobius", "sp_uniprot")
    s["n_tm"] = first("tm_tmbed", "tm_phobius", "tm_uniprot")
    dom: Dict[str, List[Tuple[int, int]]] = {}
    names: Dict[str, str] = {}
    for m in matches:
        if _is(m, "interpro-n") or not m.get("ipr"):
            continue
        if m.get("ipr_type") and m["ipr_type"].lower() not in ("domain", "repeat", "homologous_superfamily", "family"):
            continue
        dom.setdefault(m["ipr"], []).extend(_span(m["loc"]))
        names.setdefault(m["ipr"], m.get("ipr_name") or m.get("ipr_desc") or "")
    s["domains"] = ";".join(f"{k}:{_merged_len(v)}" for k, v in sorted(dom.items()))
    s["domain_names"] = ";".join(f"{k}={names[k]}" for k in sorted(dom))
    return s


def _domain_lengths(sig: str) -> Dict[str, int]:
    return {k: int(v) for k, v in (x.split(":") for x in sig.split(";") if ":" in x)} if sig else {}


def compare_to_reference(iso: dict, ref: dict, min_cov: float = 0.8) -> dict:
    """Mechanical canonical-relative comparison (input of the competence rules; no class assigned here)."""
    di, dr = _domain_lengths(iso.get("domains", "")), _domain_lengths(ref.get("domains", ""))
    cov = {k: min(1.0, di.get(k, 0) / v) for k, v in dr.items() if v > 0}
    lost = sorted(k for k, c in cov.items() if c < min_cov)
    return {"ref_sp": ref.get("sp"), "ref_n_tm": ref.get("n_tm"), "ref_gpi": ref.get("gpi"),
            "sp_lost": bool(ref.get("sp")) and iso.get("sp") is False,
            "tm_lost": (ref.get("n_tm") or 0) > 0 and iso.get("n_tm") == 0,
            "tm_delta": None if iso.get("n_tm") is None or ref.get("n_tm") is None else iso["n_tm"] - ref["n_tm"],
            "dom_cov_min": round(min(cov.values()), 3) if cov else None,
            "domains_lost": ";".join(lost), "domains_new": ";".join(sorted(set(di) - set(dr)))}


# =========================================================================== reference protein per gene


def uniprot_canonical_by_gene(species: str, cfg: dict) -> Dict[str, set]:
    """CellChatDB symbol -> MD5s of its reviewed UniProt canonical sequence(s) (from the UniProt cache)."""
    out: Dict[str, set] = {}
    for r in JsonlStore(annotation_dir(cfg, species) / CACHE["uniprot"], "gene").records():
        for e in gene_entries(r):
            if e.get("md5"):
                out.setdefault(r["gene"], set()).add(e["md5"])
    return out


def reference_proteins(species: str, cfg: dict, tabs: Dict[str, "pd.DataFrame"],
                       uni_canonical: Optional[Dict[str, set]] = None,
                       cc_symbol: Optional[Dict[str, str]] = None) -> Dict[str, Tuple[str, str]]:
    """Reference protein per stable gene ID -> (MD5, how it was chosen), the same for every release:
    1. the reviewed UniProt canonical sequence, when an Ensembl translation of the gene is identical to it
       (curated functional full-length form);
    2. else Ensembl_canonical of annotation.reference_for_canonical (newest release), then of any release;
    3. else MANE Select; 4. else the longest basic protein-coding model.
    Role hallmarks (signal peptide for secreted ligands, TM for receptors) are checked afterwards in
    build_db (`functional_reference`)."""
    rel = lambda r: int(reference_config(cfg, r).get("release", 0))
    order = [cfg.get("annotation", {}).get("reference_for_canonical", {}).get(species)]
    order = [r for r in order if r in tabs] + [r for r in sorted(tabs, key=rel, reverse=True) if r not in order]
    ref: Dict[str, Tuple[str, str]] = {}
    if uni_canonical and cc_symbol:
        for r in order:
            t = tabs[r]
            pc = t[t["protein_md5"] != ""]
            for g, m in pc[["gene_id_base", "protein_md5"]].itertuples(index=False):
                if g not in ref and m in uni_canonical.get(cc_symbol.get(g, ""), ()):
                    ref[g] = (m, "uniprot_canonical")
    for flag, why in (("canonical", "ensembl_canonical"), ("mane_select", "mane_select")):
        for r in order:
            t = tabs[r]
            pc = t[(t["protein_md5"] != "") & (t[flag] == "True")]
            for g, m in pc[["gene_id_base", "protein_md5"]].itertuples(index=False):
                ref.setdefault(g, (m, why))
    for r in order:
        t = tabs[r]
        pc = t[(t["protein_md5"] != "") & (t["tx_biotype"] == "protein_coding")].copy()
        pc["L"] = pc["aa_len"].astype(int)
        pc = pc.sort_values(["basic", "L"], ascending=False).drop_duplicates("gene_id_base")
        for g, m in pc[["gene_id_base", "protein_md5"]].itertuples(index=False):
            ref.setdefault(g, (m, "longest"))
    return ref


def functional_reference(ref: Tuple[str, str], candidates: List[Tuple[str, int]], roles: str,
                         summary, min_cov: float, mode: str = "") -> Tuple[str, str]:
    """Hallmark check of a gene's reference protein against its secretion mode (isochat.modes): a secreted / ECM
    ligand whose reference has no signal peptide, or a membrane ligand / receptor whose reference has neither TM
    nor GPI, while another complete model of the gene has the hallmark and keeps the reference's domains ->
    that model (the longest such) becomes the reference. Without a mode the CellChatDB role decides
    (ligand -> signal peptide, receptor -> membrane anchor). Leaderless, type-II and enzyme 'ligands' keep theirs.
    candidates: (MD5, aa length) of complete protein-coding models of the gene (any release)."""
    md5, why = ref
    r = summary(md5)
    if not r or not (roles or mode):
        return ref
    role = set((roles or "").split(";"))
    receptor_only = bool(role & {"receptor", "co_A_receptor", "co_I_receptor"}) and "ligand" not in role
    need = None
    if mode in ("secreted", "ecm") or (not mode and role == {"ligand"}):
        need = "sp" if r.get("sp") is False else None
    elif mode in ("membrane", "membrane_and_soluble") or (not mode and receptor_only):
        need = "tm" if r.get("n_tm") == 0 and not r.get("gpi") else None
    if need is None:
        return ref
    best = None
    for m, L in sorted(candidates, key=lambda x: -x[1]):
        s = summary(m)
        if not s or m == md5:
            continue
        ok = s.get("sp") is True if need == "sp" else (s.get("n_tm") or 0) > 0
        if ok and (compare_to_reference(s, r, min_cov)["domains_lost"] == ""):
            best = m
            break
    return (best, f"{why}+{need}") if best else ref


# =========================================================================== the compact multi-release DB
SLIM_COLS = ["tx_id", "tx_id_base", "tx_name", "gene_id_base", "gene_name", "tx_biotype", "basic", "canonical",
             "mane_select", "tsl", "cds_start_NF", "cds_end_NF", "mRNA_start_NF", "mRNA_end_NF", "has_cds",
             "protein_md5", "aa_len"]
SUMMARY_COLS = ("sp", "sp_end", "sp_signalp", "sp_tmbed", "sp_phobius", "sp_uniprot", "n_tm", "tm_ranges", "gpi",
                "disorder", "domains", "domain_names")
TABLES = ("transcripts", "isoforms", "genes", "proteins")


def species_dir(cfg: dict, species: str) -> Path:
    return db_dir(cfg) / species


def catalog_refs(species: str, cfg: dict) -> List[str]:
    """Prepared releases of the species' catalog, oldest first = the bit order of the DB."""
    prepared = set(prepared_refs(cfg, species))
    return sorted((r for r in catalog(cfg, species) if r in prepared),
                  key=lambda r: int(reference_config(cfg, r)["release"]))


def _lines(t, cols):
    return t[cols[0]].str.cat([t[c] for c in cols[1:]], sep="\t").values


def _bits(mask: int, n: int) -> str:
    return "".join("1" if mask >> i & 1 else "0" for i in range(n))


def _uniprot_entries(species: str, cfg: dict) -> Dict[str, dict]:
    """CellChatDB symbol -> first reviewed UniProt entry (subcell / features / isoform names) from the cache."""
    out = {}
    for r in JsonlStore(annotation_dir(cfg, species) / CACHE["uniprot"], "gene").records():
        if r.get("entries"):
            out[r["gene"]] = gene_entries(r)[0]
    return out


def build_db(species: str, refs: Optional[Sequence[str]] = None, cfg: Optional[dict] = None,
             min_cov: Optional[float] = None, allow_incomplete: bool = False) -> Path:
    """resources/isochat_db/<species>/ over all prepared catalog releases (see the module docstring).
    Needs complete protein evidence (annotate_proteins state 'complete'); allow_incomplete=True only for tests."""
    import pandas as pd
    from .modes import secretion_modes

    cfg = cfg or load_config()
    st_f = annotation_dir(cfg, species) / "status.json"
    state = json.loads(st_f.read_text()).get("state", "?") if st_f.exists() else "not run"
    if state != "complete" and not allow_incomplete:
        raise RuntimeError(f"[{species}] protein evidence is '{state}': re-run annotate_proteins "
                           f"(3. Build_IsoChat_DB.ipynb section 3) until it says 'complete', then build the DB")
    refs = sorted(refs or catalog_refs(species, cfg), key=lambda r: int(reference_config(cfg, r)["release"]))
    if not refs:
        raise FileNotFoundError(f"no prepared catalog release for {species} (3. Build_IsoChat_DB.ipynb section 1)")
    n = len(refs)
    min_cov = min_cov if min_cov is not None else float(cfg.get("rules", {}).get("domain_coverage_min", 0.8))
    roles = cellchat_gene_roles(load_cellchatdb(species, cfg))

    # pass 1: stable gene IDs of the CellChatDB symbols in any release (renamed genes, UniProt xrefs, synonyms)
    cc_symbol = cellchat_gene_ids(species, refs, cfg, roles)
    # pass 2: every transcript record once with its release bits; CellChatDB subsets kept for the references
    all_rows: Dict[str, int] = {}
    db_rows: Dict[str, int] = {}
    db_tabs: Dict[str, "pd.DataFrame"] = {}
    names_seen: Dict[str, set] = {}
    per_release = {}
    for i, r in enumerate(refs):
        t = read_tx_table(r, cfg)[SLIM_COLS]
        bit = 1 << i
        for line in _lines(t, SLIM_COLS):
            all_rows[line] = all_rows.get(line, 0) | bit
        sub = t[t["gene_id_base"].isin(cc_symbol.keys())].copy()
        for line in _lines(sub, SLIM_COLS):
            db_rows[line] = db_rows.get(line, 0) | bit
        for g, nm in sub[["gene_id_base", "gene_name"]].drop_duplicates().itertuples(index=False):
            names_seen.setdefault(g, set()).add(nm)
        db_tabs[r] = sub
        rc = reference_config(cfg, r)
        per_release[r] = {"release": int(rc["release"]), "assembly": rc.get("assembly", ""),
                          "gencode": rc.get("gencode", ""), "n_transcripts": int(len(t)),
                          "n_cellchat_transcripts": int(len(sub)), "n_cellchat_genes": int(sub["gene_id_base"].nunique()),
                          "n_cellchat_proteins": int(sub.loc[sub["protein_md5"] != "", "protein_md5"].nunique())}
        log(f"   {r}: {len(t):,} transcripts, {len(sub):,} of CellChatDB genes; {len(all_rows):,} records so far")
        del t

    # genes + secretion modes; reference protein per gene (UniProt canonical first, then the mode hallmark check)
    ev, uni = evidence(species, cfg), uniprot_by_md5(species, cfg)
    summ: Dict[str, dict] = {}

    def summary(md5: str) -> dict:
        if md5 not in summ:
            summ[md5] = summarize_protein(ev[md5]["matches"], uni.get(md5), ev[md5]["ran"]) if md5 in ev else {}
        return summ[md5]

    refprot = reference_proteins(species, cfg, db_tabs, uniprot_canonical_by_gene(species, cfg), cc_symbol)
    genes = pd.DataFrame([{"gene_id_base": g, "cellchat_gene": s, "gene_names": ";".join(sorted(names_seen.get(g, {s})))}
                          for g, s in sorted(cc_symbol.items())])
    genes = genes.merge(roles.rename(columns={"gene": "cellchat_gene"}), on="cellchat_gene", how="left")
    nf_cols = ["cds_start_NF", "cds_end_NF", "mRNA_start_NF", "mRNA_end_NF"]
    cand: Dict[str, Dict[str, int]] = {}                 # complete protein-coding models per gene (any release)
    for sub in db_tabs.values():
        pc = sub[(sub["protein_md5"] != "") & (sub["tx_biotype"] == "protein_coding")]
        pc = pc[~(pc[nf_cols] == "True").any(axis=1)]
        for g, m, L in pc[["gene_id_base", "protein_md5", "aa_len"]].itertuples(index=False):
            cand.setdefault(g, {})[m] = int(L)
    predicted: Dict[str, dict] = {}                      # reference-protein predictions for the mode fallback
    for g, (m, _) in refprot.items():
        if g in cc_symbol and m:
            p = dict(summary(m))
            p["sp_any"] = any(summary(x).get("sp") is True for x in cand.get(g, {}))
            predicted[cc_symbol[g]] = p
    ortholog = None
    if species == "mus_musculus" and (species_dir(cfg, "homo_sapiens") / "genes.tsv.gz").exists():
        hg = db_table("homo_sapiens", "genes", cfg=cfg).drop_duplicates("cellchat_gene")
        ortholog = {r["cellchat_gene"].upper(): r for r in hg.to_dict("records")}
    families = {}                                        # PANTHER family / subfamily of each reference protein
    for g, (m, _) in refprot.items():
        pan = [x for x in ev.get(m, {}).get("matches", []) if str(x.get("src", "")).upper() == "PANTHER"] if m else []
        if g in cc_symbol and pan:
            families[cc_symbol[g]] = (pan[0].get("acc") or "", pan[0].get("model") or "")
    modes = secretion_modes(species, cfg, genes, _uniprot_entries(species, cfg), predicted, ortholog=ortholog,
                            families=families)
    mode_of = dict(zip(modes["cellchat_gene"], modes["mode"]))
    role_of = dict(zip(roles["gene"], roles["roles"]))
    for g in list(refprot):
        if g in cc_symbol:
            s = cc_symbol[g]
            refprot[g] = functional_reference(refprot[g], list(cand.get(g, {}).items()), role_of.get(s, ""),
                                              summary, min_cov, mode_of.get(s, ""))
    genes["ref_md5"] = genes["gene_id_base"].map(lambda g: refprot.get(g, ("", ""))[0])
    genes["ref_choice"] = genes["gene_id_base"].map(lambda g: refprot.get(g, ("", ""))[1])
    genes = genes.merge(modes, on="cellchat_gene", how="left")

    # proteins: one row per (gene, sequence)
    pairs = set()
    for sub in db_tabs.values():
        pairs |= set(sub.loc[sub["protein_md5"] != "", ["gene_id_base", "protein_md5", "aa_len"]]
                     .itertuples(index=False, name=None))
    prows = []
    for g, md5, L in sorted(pairs):
        ref_md5 = refprot.get(g, ("", ""))[0]
        u = uni.get(md5, {})
        rec = {"gene_id_base": g, "cellchat_gene": cc_symbol[g], "protein_md5": md5, "aa_len": int(L),
               "evidence": ev[md5]["source"] if md5 in ev else "pending", "evidence_note": ev.get(md5, {}).get("note", ""),
               "uniprot": u.get("acc", ""), "uniprot_isoform": u.get("isoform", ""),
               "uniprot_canonical": u.get("canonical", ""), "is_reference": md5 == ref_md5}
        if md5 in ev:
            s = summary(md5)
            rec.update({k: s.get(k) for k in SUMMARY_COLS})
            if ref_md5 in ev:
                rec.update(compare_to_reference(s, summary(ref_md5), min_cov))
        prows.append(rec)
    proteins = pd.DataFrame(prows)

    out = species_dir(cfg, species)
    out.mkdir(parents=True, exist_ok=True)
    with gzip.open(out / "transcripts.tsv.gz", "wt", compresslevel=6) as fh:
        fh.write("\t".join(SLIM_COLS + ["releases"]) + "\n")
        for line in sorted(all_rows):
            fh.write(f"{line}\t{_bits(all_rows[line], n)}\n")
    keys = sorted(db_rows)
    iso = pd.DataFrame([k.split("\t") for k in keys], columns=SLIM_COLS)
    iso["releases"] = [_bits(db_rows[k], n) for k in keys]
    iso.insert(5, "cellchat_gene", iso["gene_id_base"].map(cc_symbol))
    iso.to_csv(out / "isoforms.tsv.gz", sep="\t", index=False, compression="gzip")
    genes.to_csv(out / "genes.tsv.gz", sep="\t", index=False, compression="gzip")
    proteins.to_csv(out / "proteins.tsv.gz", sep="\t", index=False, compression="gzip")
    info_f = annotation_dir(cfg, species) / "matches_api_info.json"
    ver_f = resources_dir(cfg) / "cellchatdb" / "VERSION.txt"
    man = {"isochat": __version__, "species": species, "releases": refs,
           "release": [per_release[r]["release"] for r in refs], "assembly": [per_release[r]["assembly"] for r in refs],
           "gencode": [per_release[r]["gencode"] for r in refs], "per_release": per_release,
           "n_records": len(all_rows), "n_rows_one_table_per_release": sum(v["n_transcripts"] for v in per_release.values()),
           "n_cellchat_records": len(db_rows), "n_cellchat_genes": int(len(genes)), "n_proteins": int(len(proteins)),
           "evidence": proteins["evidence"].value_counts().to_dict() if len(proteins) else {},
           "reference_choice": genes["ref_choice"].value_counts().to_dict(),
           "modes": genes["mode"].value_counts().to_dict(), "needs_literature": int(genes["needs_literature"].sum()),
           "min_domain_coverage": min_cov, "classes": "pending (isochat.rules)",
           "cellchatdb": ver_f.read_text().splitlines()[0] if ver_f.exists() else "",
           "interpro": json.loads(info_f.read_text()).get("release", "") if info_f.exists() else "",
           "date": time.strftime("%Y-%m-%d %H:%M:%S")}
    (out / "manifest.json").write_text(json.dumps(man, indent=2, default=str))
    log(f"[{species}] {n} releases -> {rel(out)}: {len(all_rows):,} transcript records "
        f"(instead of {man['n_rows_one_table_per_release']:,}), {len(db_rows):,} records of {len(genes):,} CellChatDB "
        f"genes, {len(proteins):,} proteins; modes needing literature: {man['needs_literature']}")
    return out


# =========================================================================== reading the DB
def db_manifest(species: str, cfg: Optional[dict] = None) -> dict:
    cfg = cfg or load_config()
    f = species_dir(cfg, species) / "manifest.json"
    if not f.exists():
        raise FileNotFoundError(f"{f} (3. Build_IsoChat_DB.ipynb: isochat.build_db)")
    return json.loads(f.read_text())


def release_position(man: dict, release) -> int:
    """Bit position of a release given as name ('Human_GRCh38_e113'), number (113) or 'e113'."""
    if isinstance(release, str) and release in man["releases"]:
        return man["releases"].index(release)
    num = int(str(release).rsplit("_", 1)[-1].lstrip("e"))
    if num not in man["release"]:
        raise KeyError(f"release {release} not in the {man['species']} DB ({man['releases'][0]} .. {man['releases'][-1]})")
    return man["release"].index(num)


def db_table(species: str, table: str = "isoforms", release=None, cfg: Optional[dict] = None,
             usecols: Optional[Sequence[str]] = None) -> "pd.DataFrame":
    """One table of the species DB; with `release`, only the records of that release (transcripts / isoforms)."""
    import pandas as pd

    if table not in TABLES:
        raise ValueError(f"table must be one of {TABLES}")
    cfg = cfg or load_config()
    f = species_dir(cfg, species) / f"{table}.tsv.gz"
    if not f.exists():
        raise FileNotFoundError(f"{f} (3. Build_IsoChat_DB.ipynb: isochat.build_db)")
    cols = None if usecols is None else list(dict.fromkeys(list(usecols) + (["releases"] if release is not None else [])))
    t = pd.read_csv(f, sep="\t", dtype=str, keep_default_na=False, usecols=cols)
    if release is not None:
        if "releases" not in t.columns:
            raise ValueError(f"{table} is release-independent")
        i = release_position(db_manifest(species, cfg), release)
        t = t[t["releases"].str[i] == "1"].reset_index(drop=True)
    return t


def release_view(release: str, cfg: Optional[dict] = None) -> "pd.DataFrame":
    """CellChatDB transcripts of one release joined with their protein and gene annotation (one flat table)."""
    cfg = cfg or load_config()
    species = reference_config(cfg, release)["species"]
    iso = db_table(species, "isoforms", release, cfg)
    prot = db_table(species, "proteins", cfg=cfg).drop(columns=["cellchat_gene", "aa_len"])
    genes = db_table(species, "genes", cfg=cfg).drop(columns=["cellchat_gene"])
    return (iso.merge(prot, on=["gene_id_base", "protein_md5"], how="left")
               .merge(genes, on="gene_id_base", how="left", suffixes=("", "_gene")))



# =========================================================================== release differences
def release_diff(a: str, b: str, cfg: Optional[dict] = None, genes: Optional[Iterable[str]] = None) -> dict:
    """What changes between two prepared releases (optionally for a gene set): transcripts and protein
    sequences added / removed / changed. Shows how little new annotation an extra release needs."""
    cfg = cfg or load_config()
    ta, tb = read_tx_table(a, cfg), read_tx_table(b, cfg)
    if genes is not None:
        g = set(genes)
        ta, tb = ta[ta["gene_name"].isin(g)], tb[tb["gene_name"].isin(g)]
    ia, ib = set(ta["tx_id"]), set(tb["tx_id"])
    ba, bb = set(ta["tx_id_base"]), set(tb["tx_id_base"])
    ma, mb = set(ta["protein_md5"]) - {""}, set(tb["protein_md5"]) - {""}
    return {"a": a, "b": b, "transcripts_a": len(ia), "transcripts_b": len(ib),
            "same_id_and_version": len(ia & ib), "version_changed": len((ba & bb)) - len(ia & ib),
            "new_ids": len(bb - ba), "retired_ids": len(ba - bb),
            "proteins_a": len(ma), "proteins_b": len(mb), "new_protein_sequences": len(mb - ma),
            "share_new_sequences": round(len(mb - ma) / max(1, len(mb)), 4)}
