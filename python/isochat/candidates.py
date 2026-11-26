"""Validation-set candidates from UniProt isoform-level FUNCTION statements.

Blind to IsoChat's calls by construction: this module reads only the CellChatDB gene roles, the current gold standard
(to route its genes) and UniProt. It never reads the matrices M1-M4, the DB classes or any validation output, so the
candidate list and its development / held-out split cannot be steered by what the rules predict.

Protocol (CONCEPT.md §8, 1a):
1. every reviewed UniProt entry of a CellChatDB gene; FUNCTION comments that name an isoform ("[Isoform 2]: ...")
   with experimental evidence (ECO:0000269 + PubMed) -> one candidate per alternative isoform;
2. a keyword hint of the class (only a hint: the class is set by reading the primary paper);
3. the split is fixed before any curation: genes of the current gold standard -> `dev` (keeps the held-out set
   gene-disjoint); every other gene -> `dev` with probability `dev_fraction[class]` from a seeded hash of the gene
   symbol, else `heldout`. Classes the development set lacks get a share; the others go entirely to `heldout`.
"""
from __future__ import annotations

import hashlib
import re
import time
from typing import Dict, Iterable, List, Optional

from .annotate import (CACHE, JsonlStore, TAXON, Budget, _evidence, _uniprot_search, annotation_dir, gene_entries)
from .io import log
from .modes import CURATION_DIR, GOLD_FILES
from .refs import load_config

CACHE_FUNCTION = "uniprot_function.jsonl"
FUNCTION_FIELDS = "accession,gene_primary,gene_names,cc_function,cc_alternative_products"
SEED = 20261111
# development share per class hint. Development set (87 scored isoforms) after the relabels proposed by the miss review
# of 2026-11-11: competent 40, decoy_soluble 23, decoy_membrane 13, no_signal 7, trap_intracellular 4 -> trap gets half
# of its candidates, no_signal and decoy_membrane a third; unlisted classes -> held-out only
DEV_FRACTION = {"trap_intracellular": 1 / 2, "no_signal": 1 / 3, "decoy_membrane": 1 / 3}


def compact_function(e: dict) -> dict:
    """UniProt entry -> {acc, gene, synonyms, functions: [{molecule, text, ev}], isoforms: [{name, synonyms, ids, status}]}"""
    functions, isoforms = [], []
    for c in e.get("comments") or []:
        if c.get("commentType") == "FUNCTION":
            for t in c.get("texts") or []:
                functions.append({"molecule": c.get("molecule", ""), "text": t.get("value", ""),
                                  "ev": _evidence(t.get("evidences"))})
        elif c.get("commentType") == "ALTERNATIVE PRODUCTS":
            for iso in c.get("isoforms") or []:
                isoforms.append({"name": (iso.get("name") or {}).get("value", ""),
                                 "synonyms": [s.get("value") for s in iso.get("synonyms") or []],
                                 "ids": iso.get("isoformIds") or [], "status": iso.get("isoformSequenceStatus", "")})
    genes = e.get("genes") or [{}]
    return {"acc": e.get("primaryAccession"), "gene": (genes[0].get("geneName") or {}).get("value"),
            "synonyms": [s.get("value") for g in genes for s in g.get("synonyms") or []],
            "functions": functions, "isoforms": isoforms}


def run_uniprot_function(genes: Iterable[str], species: str, store: JsonlStore, base: str, batch: int = 40,
                         budget: Optional[Budget] = None, pause: float = 1.0) -> dict:
    """FUNCTION + ALTERNATIVE PRODUCTS of the reviewed UniProt entries per gene symbol (cached, resumable)."""
    todo = sorted(set(genes) - store._keys)
    log(f"UniProt function comments: {len(todo):,} genes to query ({len(store):,} cached)")
    for i in range(0, len(todo), batch):
        if budget:
            budget.check()
        chunk = todo[i:i + batch]
        q = f"(organism_id:{TAXON[species]}) AND (reviewed:true) AND (" + \
            " OR ".join(f'gene_exact:"{g}"' for g in chunk) + ")"
        entries = [compact_function(e) for e in _uniprot_search(base, q, FUNCTION_FIELDS, budget=budget)]
        lc = {g.lower(): g for g in chunk}
        by_gene: Dict[str, List[dict]] = {g: [] for g in chunk}
        for e in entries:
            names = [n for n in [e["gene"], *e["synonyms"]] if n]
            hit = [lc[n.lower()] for n in names if n.lower() in lc]
            for g in dict.fromkeys(hit[:1] or []):
                by_gene[g].append(e)
        t = time.strftime("%Y-%m-%d %H:%M:%S")
        for g in chunk:
            store.put({"gene": g, "entries": gene_entries({"gene": g, "entries": by_gene[g]}), "date": t})
        log(f"   {min(i + batch, len(todo)):,}/{len(todo):,} genes")
        time.sleep(pause)
    return {"queried": len(todo), "cached": len(store)}


_ISO = re.compile(r"^Isoforms?\s+(.+)$")


def _isoform_names(molecule: str) -> List[str]:
    """'Isoform 2' -> ['2']; 'Isoforms 2 and 3' / 'Isoform 2, 3' -> ['2', '3']; other molecules (chains) -> []"""
    m = _ISO.match(molecule.strip())
    if not m:
        return []
    return [x.strip() for x in re.split(r",|\band\b", m.group(1)) if x.strip()]


_HINTS = [   # (class, pattern); first match wins, so the specific statements come first
    ("decoy_soluble", r"(soluble|secreted)\b.*\b(decoy|antagon|inhibit|neutrali|sequest|block|binds?)|decoy receptor|"
                      r"\b(decoy|antagon|neutrali|sequest)\w*.*\b(soluble|secreted)"),
    ("decoy_membrane", r"dominant[- ]negative|\bdecoy\b|(binds?|bound)\b.*\b(unable|fail|not|no)\b.*\b(signal|transduc|"
                       r"activat|phosphorylat)"),
    ("trap_intracellular", r"not secreted|non-?secreted|nonsecretable|retained in|intracellular(ly)? retained|"
                           r"remains? (in|inside)|nuclear|cytoplasmic (form|isoform)"),
    ("no_signal", r"\binactive\b|non-?functional|does not bind|unable to (bind|mediate|activate|induce|transduce|signal)|"
                  r"lacks? .*\b(activity|binding)|loss of function|devoid of|does not (activate|induce|transduce|"
                  r"signal|stimulate)|no (detectable )?(kinase |binding |signaling )?activity"),
    ("competent", r"\b(activat|induc|stimulat|promot|mediat|transduc|phosphorylat|binds?|agonist|signal)"),
]


def class_hint(text: str) -> str:
    """Keyword hint of the IsoChat class of an isoform-level FUNCTION statement (only a hint)."""
    s = text.lower()
    for cls, pat in _HINTS:
        if re.search(pat, s):
            return cls
    return "unclear"


def _u(seed: int, species: str, gene: str) -> float:
    h = hashlib.sha256(f"{seed}:{species}:{gene}".encode()).hexdigest()
    return int(h[:12], 16) / float(16 ** 12)


def gold_genes(species: str) -> set:
    """Lower-case symbols of the genes in the current gold standard (development set) of a species."""
    import pandas as pd

    gold = pd.concat([pd.read_csv(f, sep="\t", dtype=str, keep_default_na=False)
                      for f in (CURATION_DIR / n for n in GOLD_FILES)])
    return {g.lower() for g in gold.loc[gold["species"] == species, "gene"]}


def split_for(species: str, gene: str, hints: Iterable[str], gold: Optional[set] = None, seed: int = SEED,
              dev_fraction: Optional[Dict[str, float]] = None) -> str:
    """The pre-registered split of a gene: 'dev' if it is in the gold standard, else 'dev' with probability
    max(dev_fraction[hint]) from a seeded hash of the symbol, else 'heldout'. Used for every candidate source
    (UniProt statements, literature), so the rule is the same for all."""
    dev_fraction = DEV_FRACTION if dev_fraction is None else dev_fraction
    gold = gold_genes(species) if gold is None else gold
    if gene.lower() in gold:
        return "dev"
    f = max([dev_fraction.get(h, 0.0) for h in hints] or [0.0])
    return "dev" if _u(seed, species, gene) < f else "heldout"


def validation_candidates(species: str, cfg: Optional[dict] = None, fetch: bool = True, seed: int = SEED,
                          dev_fraction: Optional[Dict[str, float]] = None, write: bool = True,
                          budget: Optional[Budget] = None) -> "pd.DataFrame":
    """One row per alternative isoform of a CellChatDB gene with an experimental isoform-level FUNCTION statement:
    gene, role(s), UniProt isoform, statement, PMIDs, class hint, split (dev / heldout). Blind to IsoChat's calls."""
    import pandas as pd

    cfg = cfg or load_config()
    dev_fraction = DEV_FRACTION if dev_fraction is None else dev_fraction
    adir = annotation_dir(cfg, species)
    roles = pd.read_csv(adir / "cellchat_roles.tsv", sep="\t", dtype=str)
    role_of = dict(zip(roles["gene"], roles["roles"]))
    store = JsonlStore(adir / CACHE_FUNCTION, "gene")
    if fetch:
        run_uniprot_function(roles["gene"], species, store, cfg["annotation"]["uniprot"], budget=budget)
    gold = pd.concat([pd.read_csv(f, sep="\t", dtype=str, keep_default_na=False)
                      for f in (CURATION_DIR / n for n in GOLD_FILES)])
    gold = gold[gold["species"] == species]
    gold_genes = {g.lower() for g in gold["gene"]}
    gold_iso = {a.strip() for x in gold["uniprot_isoform"] for a in x.split(";") if a.strip()}

    rows = []
    for r in store.records():
        for e in gene_entries(r)[:1]:
            iso_by_name = {i["name"]: i for i in e["isoforms"]}
            for f in e["functions"]:
                for name in _isoform_names(f["molecule"]):
                    iso = iso_by_name.get(name)
                    if iso is None or iso["status"] == "Displayed":     # canonical sequence: not an alternative isoform
                        continue
                    exp = sorted({v.split("PubMed:")[1] for v in f["ev"] if v.startswith("ECO:0000269|PubMed:")})
                    if not exp:
                        continue
                    acc = ";".join(iso["ids"])
                    rows.append({"species": species, "gene": r["gene"], "roles": role_of.get(r["gene"], ""),
                                 "uniprot": e["acc"], "isoform": f"Isoform {name}", "isoform_acc": acc,
                                 "synonyms": ";".join(s for s in iso["synonyms"] if s),
                                 "statement": f["text"], "pmids": ";".join(exp),
                                 "evidence_all": ";".join(f["ev"]), "class_hint": class_hint(f["text"]),
                                 "in_development_set": any(a in gold_iso for a in iso["ids"])})
    df = pd.DataFrame(rows)
    if not len(df):
        log(f"[{species}] no isoform-level FUNCTION statements with experimental evidence")
        return df
    df = df[~df["in_development_set"]].drop(columns="in_development_set")
    df = df.drop_duplicates(["gene", "isoform_acc", "statement"])
    # split per gene, fixed before any curation
    split = {g: split_for(species, g, sub["class_hint"], gold_genes, seed, dev_fraction) for g, sub in df.groupby("gene")}
    df["split"] = df["gene"].map(split)
    df["seed"] = seed
    df["retrieved"] = time.strftime("%Y-%m-%d")
    df = df.sort_values(["split", "class_hint", "gene", "isoform"]).reset_index(drop=True)
    if write:
        out = CURATION_DIR / f"validation_candidates_{species}.tsv"
        df.to_csv(out, sep="\t", index=False)
        log(f"[{species}] {len(df)} candidate isoforms of {df['gene'].nunique()} genes -> {out.name}")
    return df


# ============================================================ systematic PubMed harvest (held-out set 2, v1.1)
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
CACHE_PUBMED = "pubmed_harvest.jsonl"
# isoform-level terms (title / abstract) x species filter; the gene symbol is quoted in title / abstract
PUBMED_TERMS = ('"splice variant"[tiab] OR "splice variants"[tiab] OR "splice isoform"[tiab] OR '
                '"splice isoforms"[tiab] OR "alternative splicing"[tiab] OR "alternatively spliced"[tiab] OR '
                'isoform[tiab] OR isoforms[tiab] OR "soluble form"[tiab] OR "truncated form"[tiab] OR '
                '"dominant negative"[tiab] OR "dominant-negative"[tiab] OR "secreted form"[tiab]')
PUBMED_SPECIES = {"homo_sapiens": "humans[mh]", "mus_musculus": "mice[mh]"}
_SENT_ISO = re.compile(r"isoform|splice|splicing|variant|soluble form|truncated|secreted form|short form|exon", re.I)
_SENT_FUN = re.compile(r"bind|secret|retain|retention|signal|activat|inhibit|antagon|decoy|dominant|phosphorylat|"
                       r"surface|membrane|intracellular|nuclear|function|ligand|receptor", re.I)


def pubmed_query(gene: str, species: str) -> str:
    return f'("{gene}"[tiab]) AND ({PUBMED_TERMS}) AND ({PUBMED_SPECIES[species]})'


def _parse_pubmed_xml(xml: str) -> List[dict]:
    """efetch XML -> [{pmid, year, title, abstract}]"""
    import xml.etree.ElementTree as ET

    out = []
    root = ET.fromstring(xml)
    for art in root.iter("PubmedArticle"):
        pmid = art.findtext(".//MedlineCitation/PMID") or ""
        title = "".join(art.find(".//ArticleTitle").itertext()) if art.find(".//ArticleTitle") is not None else ""
        abstract = " ".join("".join(t.itertext()) for t in art.iter("AbstractText"))
        year = art.findtext(".//PubDate/Year") or (art.findtext(".//PubDate/MedlineDate") or "")[:4]
        out.append({"pmid": pmid, "year": year, "title": title.strip(), "abstract": abstract.strip()})
    return out


def isoform_sentences(gene: str, text: str, max_n: int = 3) -> List[str]:
    """Sentences of a title + abstract that mention the gene and both an isoform term and a function term."""
    sents = re.split(r"(?<=[.!?])\s+(?=[A-Z(])", text)
    g = re.compile(rf"\b{re.escape(gene)}\b", re.I)
    hits = [s for s in sents if _SENT_ISO.search(s) and _SENT_FUN.search(s)]
    hits.sort(key=lambda s: not g.search(s))          # sentences naming the gene first
    return hits[:max_n]


def run_pubmed_harvest(genes: Iterable[str], species: str, store: JsonlStore, cfg: dict, max_papers: int = 40,
                       budget: Optional[Budget] = None) -> dict:
    """Per gene: PubMed search (pubmed_query), the newest `max_papers` abstracts, the isoform sentences of each.
    Cached per gene (resumable). NCBI asks for <= 3 requests / s without an API key (`annotation.ncbi_api_key`)."""
    import json as _json
    import urllib.parse
    from .annotate import http

    ann = cfg.get("annotation", {})
    common = {"tool": "isochat", **({"email": ann["email"]} if ann.get("email") else {}),
              **({"api_key": ann["ncbi_api_key"]} if ann.get("ncbi_api_key") else {})}
    pause = 0.12 if ann.get("ncbi_api_key") else 0.4
    todo = sorted(set(genes) - store._keys)
    log(f"[{species}] PubMed harvest: {len(todo):,} genes to query ({len(store):,} cached)")
    for i, g in enumerate(todo):
        if budget:
            budget.check()
        q = {"db": "pubmed", "term": pubmed_query(g, species), "retmax": max_papers, "retmode": "json",
             "sort": "relevance", **common}
        _, body = http(f"{EUTILS}/esearch.fcgi?{urllib.parse.urlencode(q)}", budget=budget)
        res = _json.loads(body)["esearchresult"]
        ids, n = res.get("idlist", []), int(res.get("count", 0))
        papers = []
        if ids:
            time.sleep(pause)
            f = {"db": "pubmed", "id": ",".join(ids), "retmode": "xml", **common}
            _, xml = http(f"{EUTILS}/efetch.fcgi?{urllib.parse.urlencode(f)}", budget=budget)
            for p in _parse_pubmed_xml(xml.decode(errors="replace")):
                s = isoform_sentences(g, f"{p['title']} {p['abstract']}")
                if s:
                    papers.append({"pmid": p["pmid"], "year": p["year"], "title": p["title"], "sentences": s})
        store.put({"gene": g, "count": n, "papers": papers, "date": time.strftime("%Y-%m-%d")})
        if (i + 1) % 50 == 0:
            log(f"   {i + 1:,}/{len(todo):,} genes")
        time.sleep(pause)
    return {"queried": len(todo), "cached": len(store)}


def pubmed_candidates(species: str, cfg: Optional[dict] = None, fetch: bool = True, exclude_genes: Optional[set] = None,
                      write: bool = True, budget: Optional[Budget] = None) -> "pd.DataFrame":
    """Held-out set 2 candidates: one row per (gene, paper) with isoform-level function sentences, for CellChatDB genes
    that are in neither the development set nor held-out set 1 (gene-disjoint; `exclude_genes` adds more). Blind to
    IsoChat's calls. Writes curation/validation_candidates_pubmed_<species>.tsv (split = heldout2)."""
    import pandas as pd

    cfg = cfg or load_config()
    adir = annotation_dir(cfg, species)
    roles = pd.read_csv(adir / "cellchat_roles.tsv", sep="\t", dtype=str)
    role_of = dict(zip(roles["gene"], roles["roles"]))
    used = gold_genes(species)
    for f in ("heldout_receptors.tsv", "heldout_ligands.tsv"):
        p = CURATION_DIR / f
        if p.exists():
            h = pd.read_csv(p, sep="\t", dtype=str, keep_default_na=False)
            used |= {g.lower() for g in h.loc[h["species"] == species, "gene"]}
    used |= {g.lower() for g in (exclude_genes or set())}
    genes = [g for g in roles["gene"] if g.lower() not in used]
    store = JsonlStore(adir / CACHE_PUBMED, "gene")
    if fetch:
        run_pubmed_harvest(genes, species, store, cfg, budget=budget)
    keep = {g.lower() for g in genes}
    rows = []
    for r in store.records():
        if r["gene"].lower() not in keep:
            continue
        for p in r["papers"]:
            text = " ".join(p["sentences"])
            rows.append({"species": species, "gene": r["gene"], "roles": role_of.get(r["gene"], ""), "pmid": p["pmid"],
                         "year": p["year"], "title": p["title"], "sentences": " | ".join(p["sentences"]),
                         "class_hint": class_hint(text), "papers_found": r["count"], "split": "heldout2",
                         "retrieved": r.get("date", "")})
    df = pd.DataFrame(rows)
    if write and len(df):
        out = CURATION_DIR / f"validation_candidates_pubmed_{species}.tsv"
        df.to_csv(out, sep="\t", index=False)
        log(f"[{species}] {len(df)} paper candidates for {df['gene'].nunique()} genes -> {out.name}")
    return df
