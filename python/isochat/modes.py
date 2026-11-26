"""
isochat.modes — how each CellChatDB gene product reaches its partner (secretion / membrane mode), with sources.

The mode decides which hallmark an isoform must keep to stay classically competent (a secreted ligand needs
its signal peptide, a contact ligand or a receptor its membrane anchor) and which soluble forms exist at all.

Evidence, in order of precedence:
  1. curated     curation/secretion_modes_curated_*.tsv (literature exceptions with PubMed IDs; human symbols,
                 mouse by `mouse_gene` or the capitalised symbol)
  2. UniProt     reviewed entry: SUBCELLULAR LOCATION statements per molecule with ECO codes / PubMed IDs
                 ([Isoform 2]: Secreted = soluble form by splicing; [Soluble KIT ligand]: Secreted = by
                 processing / shedding), Signal / Transmembrane / GPI-anchor features
                 (fresh UniProt cache if present, else the UniProt text frozen in CellChatDB geneInfo$Location)
  3. predicted   signal peptide / TM helices / GPI of the gene's reference protein (SignalP 6, TMbed, Phobius)
  4. CellChatDB  interaction annotation (Secreted Signaling / Cell-Cell Contact / ECM-Receptor / Non-protein)

Modes. Ligand side: secreted, secreted_unconventional (no signal peptide), membrane, membrane_and_soluble
(membrane form + a soluble form by splicing and/or processing), membrane_gpi, ecm, small_molecule (enzyme /
transporter standing for a non-protein ligand), intracellular, unknown. Receptor side: membrane, membrane_gpi,
secreted_binding (soluble receptor / binding protein), intracellular (nuclear receptors), unknown.
`soluble_origin` = splicing / processing / both / none; `needs_literature` flags what the rules cannot settle
(leaderless secretion, shed vs spliced soluble forms, decoy vs agonist soluble receptors, conflicts, no evidence).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING, Dict, List, Optional, Tuple

from .refs import TOOL_DIR

if TYPE_CHECKING:
    import pandas as pd

ECO_RE = re.compile(r"\{([^{}]*)\}")
EXPERIMENTAL_ECO = {"ECO:0000269", "ECO:0000314", "ECO:0000315", "ECO:0000316", "ECO:0000353", "ECO:0000270"}
CURATION_DIR = TOOL_DIR / "curation"
# the gold standard (development set): exactly these two files (a glob would also read staging / review files)
GOLD_FILES = ("gold_standard_receptors.tsv", "gold_standard_ligands.tsv")
MEMBRANE_LOC = ("cell membrane", "membrane", "cell surface", "apical cell membrane", "basolateral cell membrane",
                "postsynaptic cell membrane", "presynaptic cell membrane", "synapse", "cell projection")
LIGAND_ROLES = {"ligand", "agonist"}
RECEPTOR_ROLES = {"receptor", "co_A_receptor", "co_I_receptor"}


# --------------------------------------------------------------------------- UniProt subcellular text
def _ev_list(text: str) -> List[str]:
    return [e.strip() for grp in ECO_RE.findall(text) for e in grp.split(",") if e.strip()]


def parse_subcellular(text: str) -> List[dict]:
    """UniProt 'SUBCELLULAR LOCATION:' text (CellChatDB geneInfo$Location) -> [{molecule, loc, topology, ev}]
    plus {molecule, note, ev}; ev items like 'ECO:0000269|PubMed:28060820'."""
    out: List[dict] = []
    if not text or text == "NA":
        return out
    for block in text.split("SUBCELLULAR LOCATION:")[1:]:
        block = block.strip().rstrip(";").strip()
        mol = ""
        m = re.match(r"^\[([^\]]+)\]:\s*", block)
        if m:
            mol, block = m.group(1), block[m.end():]
        note = ""
        if "Note=" in block:
            block, note = block.split("Note=", 1)
        depth, cur, parts = 0, "", []
        for ch in block:                                   # statements end with '.' outside {evidence}
            depth += (ch == "{") - (ch == "}")
            if ch == "." and depth == 0:
                parts.append(cur)
                cur = ""
            else:
                cur += ch
        parts.append(cur)
        for p in (x.strip() for x in parts):
            if not p:
                continue
            loc, _, topo = p.partition(";")
            loc, topo = ECO_RE.sub("", loc).strip(), ECO_RE.sub("", topo).strip()
            if loc:
                out.append({"molecule": mol, "loc": loc, "topology": topo, "ev": _ev_list(p)})
        if note.strip():
            out.append({"molecule": mol, "note": ECO_RE.sub("", note).strip(), "ev": _ev_list(note)})
    return out


def _pmids(ev: List[str], experimental_only: bool = True) -> List[str]:
    out = []
    for e in ev:
        code, _, src = e.partition("|")
        if src.startswith("PubMed:") and (not experimental_only or code in EXPERIMENTAL_ECO):
            out.append(src.split(":", 1)[1])
    return out


def _is_membrane(s: dict) -> bool:
    loc, topo = s.get("loc", "").lower(), s.get("topology", "").lower()
    if "basement membrane" in loc or loc.startswith("secreted"):
        return False
    return any(loc.startswith(x) for x in MEMBRANE_LOC) or "membrane protein" in topo or "anchor" in topo


def _is_secreted(s: dict) -> bool:
    return s.get("loc", "").lower().startswith("secreted")


def _is_secretory_store(s: dict) -> bool:
    """Stored for regulated secretion (neuropeptides: 'Cytoplasmic vesicle, secretory vesicle')."""
    loc = s.get("loc", "").lower()
    return ("secretory vesicle" in loc or "secretory granule" in loc) and "membrane" not in loc


def _is_ecm(s: dict) -> bool:
    loc = s.get("loc", "").lower()
    return loc.startswith("secreted") and ("extracellular matrix" in loc or "basement membrane" in loc)


def _is_intracellular(s: dict) -> bool:
    loc = s.get("loc", "").lower()
    return any(loc.startswith(x) for x in ("nucleus", "cytoplasm", "mitochondrion", "endoplasmic reticulum",
                                           "golgi", "lysosome", "endosome", "peroxisome")) and not _is_membrane(s)


def molecule_kind(mol: str, isoform_names: Optional[List[dict]] = None, gene: str = "") -> str:
    """'' / the gene symbol / displayed isoform -> 'canonical'; another '[Isoform N]' -> 'isoform';
    any other name (a processed chain, e.g. 'Soluble KIT ligand') -> 'chain'."""
    if not mol or (gene and mol.upper() == gene.upper()):
        return "canonical"
    m = re.match(r"^Isoform (.+)$", mol)
    if not m:
        return "chain"
    name = m.group(1).strip()
    if isoform_names:
        for n in isoform_names:
            if n.get("name") == name or name in (n.get("synonyms") or []):
                return "canonical" if n.get("status") == "Displayed" else "isoform"
    return "canonical" if name == "1" else "isoform"


# --------------------------------------------------------------------------- per-gene mode
def derive_mode(roles: str, annotations: set, statements: List[dict], features: Optional[List[dict]] = None,
                isoform_names: Optional[List[dict]] = None, predicted: Optional[dict] = None, gene: str = "") -> dict:
    """Mode of one gene from its UniProt statements / features, the reference protein's predictions and the
    CellChatDB interaction annotations. Pure function (unit-tested)."""
    role = set(filter(None, (roles or "").split(";")))
    features = features or []
    predicted = predicted or {}
    st = [s for s in statements if "loc" in s]
    kind = [(molecule_kind(s["molecule"], isoform_names, gene), s) for s in st]
    canon = [s for k, s in kind if k == "canonical"]
    if not canon and any(k == "isoform" for k, _ in kind):
        # only isoform-tagged statements (e.g. VEGFA '[Isoform VEGF165]: Secreted'): they describe the gene;
        # an isoform counts as a soluble splice form only where the others are membrane-bound
        iso = [s for k, s in kind if k == "isoform"]
        mem_iso = {s["molecule"] for s in iso if _is_membrane(s)}
        canon = [s for s in iso if not mem_iso or s["molecule"] in mem_iso]
        kind = [("canonical" if s in canon else k, s) for k, s in kind]
    if not canon:
        # only processed chains described (TGFB1 '[Latency-associated peptide]', SHH '[Sonic hedgehog protein
        # N-product]'): the mature products are the gene's signalling form
        canon = [s for k, s in kind if k == "chain"]
        kind = [("canonical", s) for _, s in kind]
    has_uni = bool(st) or bool(features)
    signal = any(f.get("type") == "Signal" for f in features) if features else None
    n_tm = sum(1 for f in features if f.get("type") == "Transmembrane") if features else None
    gpi = any(f.get("type") == "Lipidation" and "GPI" in (f.get("desc") or "") for f in features) if features else None
    gpi = gpi or any("gpi-anchor" in s.get("topology", "").lower() for s in canon)
    # classical secretion is possible when the UniProt canonical has a signal peptide, or any complete model of
    # the gene has one predicted (predicted['sp_any']; e.g. VEGFA, whose displayed L-VEGF189 has an internal one)
    if predicted.get("sp_any") is True or (signal is None and predicted.get("sp") is not None):
        signal = True if predicted.get("sp_any") is True else predicted.get("sp")
    if n_tm is None:
        n_tm = predicted.get("n_tm")
    membrane = any(_is_membrane(s) for s in canon) or bool(n_tm) or bool(gpi)
    secreted_canon = any(_is_secreted(s) for s in canon) or (not membrane and (
        any(_is_secretory_store(s) for s in canon)                                  # regulated secretion
        or any(k == "chain" and _is_secreted(s) for k, s in kind)))                 # precursor -> secreted mature chain
    ecm = any(_is_ecm(s) for s in canon) and ("ECM-Receptor" in annotations or "Secreted Signaling" not in annotations)
    intracellular = bool(canon) and all(_is_intracellular(s) for s in canon) and not secreted_canon
    spliced = [s for k, s in kind if k == "isoform" and _is_secreted(s)] if membrane else []
    processed = [s for k, s in kind if k == "chain" and _is_secreted(s)] if membrane else []
    if membrane and secreted_canon and not processed and not spliced:
        processed = [s for s in canon if _is_secreted(s)]         # 'Cell membrane. Secreted.' = released form
    origin = ("both" if spliced and processed else "splicing" if spliced else "processing" if processed else "none")
    soluble = "; ".join(f"{'splicing' if s in spliced else 'processing'}:{s['molecule'] or 'canonical'}"
                        + (f" [{','.join(_pmids(s['ev']))}]" if _pmids(s["ev"]) else "")
                        for s in spliced + processed)
    ev_all = [e for s in statements for e in s.get("ev", [])] + [e for f in features for e in f.get("ev", [])]
    pmids = sorted(set(_pmids(ev_all)), key=int)
    level = "experimental" if pmids else "curated" if has_uni else "predicted" if predicted else "none"

    side = ("ligand+receptor" if role & LIGAND_ROLES and role & RECEPTOR_ROLES else
            "ligand" if role & LIGAND_ROLES else "receptor" if role & RECEPTOR_ROLES else "cofactor")
    why = []
    if side in ("ligand", "ligand+receptor"):
        if annotations and annotations <= {"Non-protein Signaling"}:
            mode = "small_molecule"
        elif ecm:
            mode = "ecm"
        elif gpi:
            mode = "membrane_gpi"
            if origin != "none":
                why.append("GPI-anchored ligand with a released form")
        elif membrane and origin != "none":
            mode = "membrane_and_soluble"
            why.append(f"membrane ligand with a soluble form ({origin})")
        elif membrane:
            mode = "membrane"
            if "Secreted Signaling" in annotations:
                why.append("membrane ligand in a Secreted Signaling interaction")
        elif secreted_canon or ("Secreted Signaling" in annotations and not st):
            if signal is False:
                mode = "secreted_unconventional"
                why.append("secreted without a signal peptide")
            else:
                mode = "secreted"
                if signal is None:
                    why.append("signal peptide unknown")
        elif intracellular:
            mode = "intracellular"
            why.append("ligand annotated intracellular only")
        else:
            mode = "unknown"
            why.append("no location evidence")
    elif side == "receptor":
        if intracellular:
            mode = "intracellular"
        elif gpi:
            mode = "membrane_gpi"
        elif membrane:
            mode = "membrane"
        elif secreted_canon:
            mode = "secreted_binding"
            why.append("soluble receptor / binding protein: decoy or agonist")
        else:
            mode = "unknown"
            why.append("no location evidence")
        if origin != "none" and mode != "secreted_binding":
            why.append(f"soluble receptor form ({origin}): decoy or agonist")
    else:
        mode = "secreted" if secreted_canon else "membrane" if membrane else "intracellular" if intracellular else "unknown"
    if level in ("predicted", "none") and mode not in ("small_molecule", "unknown"):
        why.append(f"mode from {level} evidence only")
    return {"side": side, "mode": mode, "soluble_origin": origin, "soluble_forms": soluble,
            "signal_peptide": signal, "n_tm": n_tm, "gpi": bool(gpi), "evidence_level": level,
            "evidence_pmids": ";".join(pmids), "needs_literature": bool(why), "literature_reason": "; ".join(why)}


# --------------------------------------------------------------------------- per-species table
def read_curated(species: str, folder: Optional[Path] = None) -> Dict[str, dict]:
    """Curated modes from every curation/secretion_modes_curated_*.tsv, keyed by upper-case symbol of `species`."""
    import pandas as pd

    out = {}
    for f in sorted(Path(folder or CURATION_DIR).glob("secretion_modes_curated_*.tsv")):
        t = pd.read_csv(f, sep="\t", dtype=str, keep_default_na=False, comment="#")
        for r in t.to_dict("records"):
            key = r.get("gene", "")
            if species == "mus_musculus":
                key = r.get("mouse_gene") or key.capitalize()
            out[key.upper()] = r
    return out


def secretion_modes(species: str, cfg: dict, genes: "pd.DataFrame", uniprot_entries: Optional[Dict[str, dict]] = None,
                    predicted: Optional[Dict[str, dict]] = None, curated: Optional[Dict[str, dict]] = None,
                    ortholog: Optional[Dict[str, dict]] = None,
                    families: Optional[Dict[str, Tuple[str, str]]] = None) -> "pd.DataFrame":
    """One row per CellChatDB gene (genes: cellchat_gene, roles). uniprot_entries: symbol -> canonical entry
    from the UniProt cache (subcell / features / isoform_names); predicted: symbol -> reference-protein summary;
    ortholog: upper-case symbol -> mode row of the other species (mouse genes without UniProt evidence take the
    mode of their human ortholog when that one rests on UniProt or curation); families: symbol -> (PANTHER family,
    subfamily) of the reference protein: genes still resting on predictions take the mode shared by >= 75% (and >= 2)
    of their PANTHER subfamily (else family) members with UniProt / curated / ortholog evidence (paralog clusters such
    as protocadherins, MHC class I, chemokine copies)."""
    import pandas as pd
    from .annotate import load_cellchatdb

    db = load_cellchatdb(species, cfg)
    ann: Dict[str, set] = {}
    cx = db["complex"]
    sub_cols = [c for c in cx.columns if c.startswith("subunit")]
    for name, a in zip(db["interaction"]["ligand"], db["interaction"]["annotation"]):
        members = [x for x in cx.loc[name, sub_cols].values.ravel() if x] if name in cx.index else [name]
        for g in members:
            ann.setdefault(g, set()).add(a)
    gi = db["geneInfo"].drop_duplicates("Symbol").set_index("Symbol")["Location"].to_dict() \
        if "Location" in db["geneInfo"].columns else {}
    uniprot_entries = uniprot_entries or {}
    predicted = predicted or {}
    curated = read_curated(species, cfg.get("curation_dir")) if curated is None else curated
    rows = []
    for g, roles in genes[["cellchat_gene", "roles"]].drop_duplicates("cellchat_gene").itertuples(index=False):
        e = uniprot_entries.get(g)
        if e and e.get("subcell"):
            st, src = e["subcell"], "uniprot"
        else:
            st, src = parse_subcellular(gi.get(g, "")), "cellchatdb_geneinfo"
        rec = derive_mode(roles, ann.get(g, set()), st, (e or {}).get("features"), (e or {}).get("isoform_names"),
                          predicted.get(g), g)
        rec["mode_source"] = src if st or (e and e.get("features")) else ("prediction" if predicted.get(g) else "cellchatdb")
        c = curated.get(g.upper())
        if c:
            rec.update({"mode": c.get("mode") or rec["mode"],
                        "soluble_origin": c.get("soluble_origin") or rec["soluble_origin"],
                        "soluble_function": c.get("soluble_function", ""), "active_forms": c.get("active_forms", ""),
                        "curated_pmids": c.get("pmids", ""), "curation_note": c.get("summary", ""),
                        "mode_source": "curated", "needs_literature": False, "literature_reason": ""})
        o = (ortholog or {}).get(g.upper())
        if o is not None and rec["mode_source"] not in ("curated",) and \
                (rec["evidence_level"] in ("predicted", "none") or rec["needs_literature"]) and \
                o.get("mode_source") in ("uniprot", "curated") and str(o.get("needs_literature")) in ("False", "false", "0"):
            rec.update({"mode": o["mode"], "soluble_origin": o.get("soluble_origin", rec["soluble_origin"]),
                        "soluble_forms": o.get("soluble_forms", ""), "mode_source": "human_ortholog",
                        "needs_literature": False, "literature_reason": ""})
        rows.append({"cellchat_gene": g, "cc_annotation": ";".join(sorted(ann.get(g, set()))), **rec})
    if families:
        solid = [r for r in rows if r["mode_source"] in ("uniprot", "curated", "human_ortholog") and not r["needs_literature"]]
        for r in rows:
            if r["mode_source"] in ("curated", "human_ortholog") or r["evidence_level"] not in ("predicted", "none"):
                continue                                        # only genes without UniProt location evidence
            fam = families.get(r["cellchat_gene"])
            for k in (1, 0):                                    # subfamily, then family
                if not fam or not fam[k]:
                    continue
                peers = [p["mode"] for p in solid if p is not r and families.get(p["cellchat_gene"], ("", ""))[k] == fam[k]]
                top = max(set(peers), key=peers.count) if peers else None
                if top and len(peers) >= 2 and peers.count(top) >= 0.75 * len(peers):
                    r.update({"mode": top, "mode_source": f"panther_{'subfamily' if k else 'family'}:{fam[k]}",
                              "needs_literature": False, "literature_reason": ""})
                    break
    out = pd.DataFrame(rows)
    for c in ("soluble_function", "active_forms", "curated_pmids", "curation_note"):
        if c not in out.columns:
            out[c] = ""
    return out.fillna({"soluble_function": "", "active_forms": "", "curated_pmids": "", "curation_note": ""})
