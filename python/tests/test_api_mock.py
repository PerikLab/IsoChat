"""Offline test of isochat.annotate / db / detect with a mock HTTP server (Matches API, Job Dispatcher, UniProt).

    python IsoChat/tests/test_api_mock.py      (no network; writes only to a temp folder)
"""
import copy, gzip, hashlib, json, shutil, sys, tempfile, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pandas as pd
import isochat
import isochat.annotate as A

TMP = Path(tempfile.mkdtemp(prefix="isochat_test_"))

# ---------------------------------------------------------------- synthetic proteins
SP = "MLAVGCALLAALLAAPGAA"
ECD = ("LAPRRCPAQEVARGVLTSLPGDSVTLTCPGVEPEDNATVHWVLRKPAAGSHPSRWAGMGRRLLLRSVQLHDSGNYSCYRAGRPAGTVHLLVDVPPEEPQLSC"
       "FRKSPLSNVVCEWGPRSTPSLTTKAVLLVRKFQNSPAEDFQEPCQYSQESQKFSCQLAVPEGDSSFYIVSMCVASSVGSKFSKTQTFQGCGILQPDPPANITV")
TM = "AFLLLVLLLLLLVALVGLAVLL"
CYT = "RRRLKKQFRKSPKSLNQGTQTS"
seqs = {
    "IL6R-201": SP + ECD + TM + CYT,             # canonical membrane receptor
    "IL6R-202": SP + ECD + "GSLRNTSS",           # soluble (no TM) -> decoy candidate
    "IL6R-203": ECD[40:] + TM + CYT,             # no signal peptide, partial ECD
    "IL6-201": SP + "VPPGEDSKDVAAPHRQPLTSSERIDKQIRYILDGISALRKETCNKSNMCESSKEALAENNLNLPKMAEKDGCFQSGFNEETCLVKIITGLLEFEVYLEYLQNRF",
    "IL6ST-201": SP + "ELLDPCGYISPESPVVQLHSNFTAVCVLKEKCMDYFHVNANYIVWKTNHFTIPKEQYTIINRTASSVTFTDIASLNIQLTCNILTFGQLEQNVYGITIISG" + TM + CYT,
    "IL6ST-202": SP + "ELLDPCGYISPESPVVQLHSNFTAV*CVLKEKCMDYFHV*NANYIVWK",       # polymorphic pseudogene: internal stops
    "CCL21A-201": SP + "SDGGAQDCCLKYSQRKIPAKVVRSYRKQEPSLGCSIPAILFLPRKRSQAELCADPKELWVQQLMQHLDKTPSPQKPAQG",  # CellChatDB 'CCL21'
}
md5 = {k: hashlib.md5(v.encode()).hexdigest() for k, v in seqs.items()}


def write_release(ref, rel, drop=()):
    d = TMP / "refprep" / ref
    d.mkdir(parents=True)
    rows = []
    for i, (name, s) in enumerate(seqs.items()):
        if name in drop:
            continue
        g = name.split("-")[0]
        rows.append(dict(tx_id=f"ENST0000000{i:04d}.{2 if (rel >= 116 and i == 1) else 1}", tx_id_base=f"ENST0000000{i:04d}",
                         tx_name=name, gene_id=f"ENSG_{g}.1", gene_id_base=f"ENSG_{g}", gene_name=g,
                         gene_biotype="protein_coding", tx_biotype="protein_coding", chrom="1", start=1, end=2, strand="+",
                         tsl="1", basic="True", canonical=str(name.endswith("-201")), mane_select=str(name.endswith("-201")),
                         cds_start_NF="False", cds_end_NF="False", mRNA_start_NF="False", mRNA_end_NF="False",
                         has_cds="True", protein_id=f"ENSP{i}", protein_md5=md5[name], aa_len=len(s), in_index="True", tags=""))
    rows.append(dict(rows[0], tx_id="ENST00000009999.1", tx_id_base="ENST00000009999", tx_name="IL6R-205",
                     tx_biotype="retained_intron", canonical="False", mane_select="False", has_cds="False",
                     protein_id="", protein_md5="", aa_len=0))
    pd.DataFrame(rows).to_csv(d / "tx_table.tsv.gz", sep="\t", index=False, compression="gzip")
    with gzip.open(d / "proteins.fa.gz", "wt") as fh:
        for name, s in seqs.items():
            fh.write(f">{md5[name]}\n{s}\n")


write_release("Human_GRCh38_e115", 115, drop=("IL6R-203",))
write_release("Human_GRCh38_e116", 116)

# ---------------------------------------------------------------- CellChatDB CSVs (as R write.csv writes them)
cdb = TMP / "cellchatdb"
cdb.mkdir()
pd.DataFrame({"interaction_name": ["IL6_IL6R_IL6ST", "CCL21_IL6R"], "pathway_name": ["IL6", "CCL"], "ligand": ["IL6", "CCL21"],
              "receptor": ["IL6R_IL6ST", "IL6R"], "agonist": ["", ""], "antagonist": ["", ""], "co_A_receptor": ["", ""],
              "co_I_receptor": ["", ""], "annotation": ["Secreted Signaling", "Secreted Signaling"]},
             index=["IL6_IL6R_IL6ST", "CCL21_IL6R"]).to_csv(cdb / "CellChatDB.human.interaction.csv")
pd.DataFrame({"subunit_1": ["IL6R"], "subunit_2": ["IL6ST"], "subunit_3": [""]},
             index=["IL6R_IL6ST"]).to_csv(cdb / "CellChatDB.human.complex.csv")
pd.DataFrame({"cofactor1": ["X"]}, index=["dummy"]).iloc[:0].to_csv(cdb / "CellChatDB.human.cofactor.csv")
pd.DataFrame({"Symbol": ["IL6", "IL6R", "IL6ST", "CCL21"]}).to_csv(cdb / "CellChatDB.human.geneInfo.csv")


# ---------------------------------------------------------------- mock server
def match(src, acc, a, b, model=None, ipr=None, ipr_type=None, lib=None, hmm=None, sites=None):
    loc = {"start": a, "end": b, "score": 0.9}
    if hmm:
        loc.update(hmmStart=hmm[0], hmmEnd=hmm[1], hmmLength=hmm[2], hmmBounds="COMPLETE", envelopeStart=a, envelopeEnd=b)
    if sites:
        loc["sites"] = sites
    return {"signature": {"accession": acc, "name": acc, "signatureLibraryRelease": {"library": lib or src, "version": "x"},
                          "entry": ({"accession": ipr, "name": ipr + "_n", "type": ipr_type,
                                     "goXRefs": [{"id": "GO:0004896", "category": "MOLECULAR_FUNCTION"}]} if ipr else None)},
            "source": src, "model-ac": model, "locations": [loc]}


def mock_matches(name):
    s, out = seqs[name], []
    if s.startswith(SP):
        out += [match("SignalP", "SignalP-Sec-SPI", 1, 19, "SignalP_fast_eukarya"), match("TMbed", "Signal_peptide", 1, 19),
                match("Phobius", "SIGNAL_PEPTIDE", 1, 19)]
    if TM in s:
        i = s.index(TM) + 1
        out += [match("TMbed", "TMhelix_out-to-in", i, i + len(TM) - 1), match("Phobius", "TRANSMEMBRANE", i, i + len(TM) - 1)]
    if ECD[40:120] in s:
        st = (s.index(ECD) + 1) if ECD in s else (s.index(ECD[40:]) + 1)
        en = s.index(ECD[40:]) + len(ECD[40:])
        full = ECD in s
        out += [match("Pfam", "PF00047", st, en, ipr="IPR013783", ipr_type="Domain",
                      hmm=(1 if full else 41, 205, 205),
                      sites=[{"description": "ligand binding site", "numLocations": 2,
                              "siteLocations": [{"start": st + 9, "end": st + 9, "residue": "C"}]
                              + ([{"start": st + 20, "end": st + 20, "residue": "V"}] if full else [])}]),
                match("InterPro-N", "PF00047", st, en, lib="Pfam")]
    return out


STATE = {"matches_calls": 0, "fail_after": None, "jd_status_calls": {}, "jd_submits": 0, "uni_calls": 0, "seen_md5": []}
MISS = {md5["IL6-201"].upper(), md5["IL6ST-202"].upper()}   # unknown to the Matches API -> InterProScan jobs
JOBS = {}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json", extra=None):
        b = body if isinstance(body, bytes) else (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/mapi/info":
            return self._send(200, {"api": "0.6.0", "release": "110.0", "analyses": [
                {"name": n, "version": "1"} for n in ("Pfam", "Phobius", "SignalP", "TMbed", "COILS", "MobiDB-lite")]})
        if u.path.startswith("/jd/status/"):
            if STATE.get("status_down"):
                return self._send(503, {"detail": "down"})
            j = u.path.rsplit("/", 1)[1]
            n = STATE["jd_status_calls"].get(j, 0) + 1
            STATE["jd_status_calls"][j] = n
            return self._send(200, "RUNNING" if n < 2 else "FINISHED", "text/plain")
        if u.path.startswith("/jd/resulttypes/"):
            return self._send(200, "<types><type><identifier>out</identifier></type>"
                                   "<type><identifier>json</identifier></type></types>", "application/xml")
        if u.path.startswith("/jd/result/"):
            name = JOBS[u.path.split("/")[3]]
            return self._send(200, {"results": [{"md5": md5[name], "sequence": seqs[name],
                                                 "matches": [m for m in mock_matches(name) if m["source"] != "TMbed"]}]})
        if u.path == "/uni":
            if STATE.get("uni_down"):
                return self._send(503, {"detail": "down"})
            STATE["uni_calls"] += 1
            q = urllib.parse.parse_qs(u.query)
            if "includeIsoform" in q:
                return self._send(200, {"results": [{"primaryAccession": "P08887", "sequence": {"value": seqs["IL6R-201"]}},
                                                    {"primaryAccession": "P08887-2", "sequence": {"value": seqs["IL6R-202"]}}]})
            res = []
            if "IL6R" in q["query"][0]:
                res.append({"primaryAccession": "P08887", "uniProtkbId": "IL6RA_HUMAN", "genes": [{"geneName": {"value": "IL6R"}}],
                            "sequence": {"value": seqs["IL6R-201"]},
                            "comments": [
                                {"commentType": "ALTERNATIVE PRODUCTS", "events": ["Alternative splicing"], "isoforms": [
                                    {"name": {"value": "1"}, "isoformIds": ["P08887-1"], "isoformSequenceStatus": "Displayed"},
                                    {"name": {"value": "2"}, "synonyms": [{"value": "sIL6R"}], "isoformIds": ["P08887-2"],
                                     "isoformSequenceStatus": "Described"}]},
                                {"commentType": "SUBCELLULAR LOCATION", "molecule": "Isoform 1", "subcellularLocations": [
                                    {"location": {"value": "Cell membrane", "evidences": [{"evidenceCode": "ECO:0000269",
                                                                                           "source": "PubMed", "id": "111"}]},
                                     "topology": {"value": "Single-pass type I membrane protein"}}]},
                                {"commentType": "SUBCELLULAR LOCATION", "molecule": "Isoform 2", "subcellularLocations": [
                                    {"location": {"value": "Secreted", "evidences": [{"evidenceCode": "ECO:0000269",
                                                                                      "source": "PubMed", "id": "222"}]}}]}],
                            "features": [{"type": "Signal", "location": {"start": {"value": 1}, "end": {"value": 19}},
                                          "evidences": [{"evidenceCode": "ECO:0000255"}]},
                                         {"type": "Transmembrane", "location": {"start": {"value": 400}, "end": {"value": 421}},
                                          "description": "Helical"}],
                            "uniProtKBCrossReferences": [{"database": "Ensembl", "id": "ENST00000000000.1",
                                                          "properties": [{"key": "ProteinId", "value": "ENSP0.1"},
                                                                         {"key": "GeneId", "value": "ENSG1.1"}],
                                                          "isoformId": "P08887-1"}]})
            if "CCL21" in q["query"][0]:          # symbol that is no Ensembl gene name: mapped through the xref
                res.append({"primaryAccession": "Q99999", "uniProtkbId": "CC21A_HUMAN",
                            "genes": [{"geneName": {"value": "CCL21A"}, "synonyms": [{"value": "CCL21"}]}],
                            "sequence": {"value": seqs["CCL21A-201"]}, "features": [], "comments": [],
                            "uniProtKBCrossReferences": [{"database": "Ensembl", "id": "ENST00000000006.1",
                                                          "properties": [{"key": "ProteinId", "value": "ENSP6.1"},
                                                                         {"key": "GeneId", "value": "ENSG_CCL21A.1"}]}]})
            return self._send(200, {"results": res})
        return self._send(404, {"detail": "no"})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if u.path == "/mapi/matches":
            STATE["matches_calls"] += 1
            if STATE["matches_calls"] == 1:
                return self._send(429, {"detail": "slow down"}, extra={"Retry-After": "1"})
            if STATE["fail_after"] is not None and STATE["matches_calls"] > STATE["fail_after"]:
                return self._send(503, {"detail": "Service not ready"})
            req = json.loads(body)["md5"]
            assert len(req) <= 100
            STATE["seen_md5"].extend(req)
            name_of = {v.upper(): k for k, v in md5.items()}
            return self._send(200, {"results": [{"md5": m, "found": m not in MISS,
                                                 "matches": [] if m in MISS else mock_matches(name_of[m])} for m in req]})
        if u.path == "/jd/run":
            f = urllib.parse.parse_qs(body.decode())
            assert f["email"][0] == "test@example.org"
            seq = f["sequence"][0].split("\n", 1)[1]
            if "*" in seq:
                return self._send(400, "<error><description>Invalid parameters: Sequence -> asterix (*)</description></error>",
                                  "application/xml")
            STATE["jd_submits"] += 1
            j = f"iprscan6-{STATE['jd_submits']}"
            JOBS[j] = next(k for k, v in seqs.items() if v.split("*")[0] == seq)
            return self._send(200, j, "text/plain")
        return self._send(404, {"detail": "no"})


srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_address[1]}"

cfg = copy.deepcopy(isochat.load_config())
cfg["project"]["resources_dir"] = str(TMP)
cfg["db_catalog"] = {"homo_sapiens": [115, 116], "mus_musculus": [116, 116]}
cfg["annotation"].update({"email": "test@example.org", "matches_api": base + "/mapi", "job_dispatcher": base + "/jd",
                          "uniprot": base + "/uni", "poll_seconds": 0, "max_jobs": 2})
A.BACKOFF = 0.01
(TMP / "curation").mkdir()                                  # curated exceptions: one test row
(TMP / "curation" / "secretion_modes_curated_test.tsv").write_text(
    "gene\tmouse_gene\tside\tmode\tactive_forms\tsoluble_origin\tshedding_protease\tsplice_isoform\tsoluble_function\tpmids\tsummary\tconfidence\n"
    "IL6ST\t\treceptor\tmembrane_and_soluble\tmembrane\tboth\tADAM10\t\tdecoy\t123\ttest row\thigh\n")
cfg["curation_dir"] = str(TMP / "curation")

refs = ["Human_GRCh38_e115", "Human_GRCh38_e116"]
assert isochat.prepared_refs(cfg, "homo_sapiens") == ["Human_GRCh38_e116", "Human_GRCh38_e115"] or \
       sorted(isochat.prepared_refs(cfg, "homo_sapiens")) == refs, isochat.prepared_refs(cfg, "homo_sapiens")

# run 1: outage (429 retried, then 503 for good) -> clean stop
STATE["fail_after"] = 1
st1 = isochat.annotate_proteins("homo_sapiens", cfg=cfg)
print("run1:", st1["state"])
assert st1["state"].startswith("stopped"), st1
# run 2: service back -> resumes and completes
STATE["fail_after"] = None
st2 = isochat.annotate_proteins("homo_sapiens", cfg=cfg)
print("run2:", st2["state"], st2.get("matches_api"), st2.get("interproscan"), st2.get("uniprot"))
assert st2["state"] == "complete", st2
assert st2["evidence_missing"] == 0 and st2["not_yet_queried"] == 0, st2
assert sorted(STATE["seen_md5"]) == sorted({m.upper() for m in md5.values()}), "each MD5 queried exactly once"
assert STATE["jd_submits"] == 2                       # IL6 + IL6ST-202 truncated at its first stop
sc = {r["md5"]: r for r in A.JsonlStore(TMP / "annotation" / "homo_sapiens" / "interproscan.jsonl", "md5").records()}
assert sc[md5["IL6ST-202"].upper()]["note"].startswith("internal stop: scanned residues 1-44"), sc
# run 3: nothing left -> no request at all
calls = (STATE["matches_calls"], STATE["jd_submits"], STATE["uni_calls"])
isochat.annotate_proteins("homo_sapiens", cfg=cfg)
assert (STATE["matches_calls"], STATE["jd_submits"], STATE["uni_calls"]) == calls, "re-run must not query again"

# cache content: HMM coordinates, sites, GO; UniProt subcellular location per molecule + isoform names
mc = {r["md5"]: r for r in A.JsonlStore(TMP / "annotation" / "homo_sapiens" / "matches_api.jsonl", "md5").records()}
pf = next(m for m in mc[md5["IL6R-201"].upper()]["matches"] if m["acc"] == "PF00047" and m["src"] == "Pfam")
assert pf["loc"][0][3]["hmm"] == [1, 205, 205, "COMPLETE"] and pf["loc"][0][3]["sites"][0][1] == 2 and pf["go"] == ["GO:0004896"], pf
un = next(A.JsonlStore(TMP / "annotation" / "homo_sapiens" / "uniprot.jsonl", "gene").records())
ue = [r for r in A.JsonlStore(TMP / "annotation" / "homo_sapiens" / "uniprot.jsonl", "gene").records() if r["gene"] == "IL6R"][0]["entries"][0]
assert [x["status"] for x in ue["isoform_names"]] == ["Displayed", "Described"], ue["isoform_names"]
assert ue["subcell"][1] == {"molecule": "Isoform 2", "loc": "Secreted", "topology": "", "orientation": "",
                            "ev": ["ECO:0000269|PubMed:222"]}, ue["subcell"]

# DB: one table over all releases (refused while the evidence is incomplete)
st_path = TMP / "annotation" / "homo_sapiens" / "status.json"
good = st_path.read_text()
st_path.write_text(json.dumps({"state": "stopped: test"}))
try:
    isochat.build_db("homo_sapiens", cfg=cfg)
    raise AssertionError("build_db must refuse incomplete evidence")
except RuntimeError as e:
    assert "stopped: test" in str(e)
st_path.write_text(good)
out = isochat.build_db("homo_sapiens", cfg=cfg)
man = isochat.db_manifest("homo_sapiens", cfg)
assert man["releases"] == refs and man["n_rows_one_table_per_release"] == 15 and man["n_records"] == 9, man
tx = isochat.db_table("homo_sapiens", "transcripts", cfg=cfg).set_index("tx_id")
assert tx.loc["ENST00000000001.1", "releases"] == "10" and tx.loc["ENST00000000001.2", "releases"] == "01"   # version bump
assert tx.loc["ENST00000000002.1", "releases"] == "01" and tx.loc["ENST00000000000.1", "releases"] == "11"  # new in e116
assert len(isochat.db_table("homo_sapiens", "transcripts", "Human_GRCh38_e115", cfg)) == 7
assert len(isochat.db_table("homo_sapiens", "isoforms", 116, cfg)) == 8
sm = pd.read_csv(TMP / "annotation" / "homo_sapiens" / "symbol_map.tsv", sep="\t").set_index("symbol")
assert sm.loc["CCL21", "gene_name"] == "CCL21A" and sm.loc["CCL21", "via"] == "uniprot_xref", sm
genes = isochat.db_table("homo_sapiens", "genes", cfg=cfg).set_index("cellchat_gene")
print(genes[["roles", "ref_choice", "mode", "soluble_origin", "soluble_forms", "mode_source", "needs_literature"]].to_string())
assert genes.loc["IL6R", "mode"] == "membrane" and genes.loc["IL6R", "soluble_origin"] == "splicing"
assert genes.loc["IL6R", "soluble_forms"] == "splicing:Isoform 2 [222]" and genes.loc["IL6R", "mode_source"] == "uniprot"
assert genes.loc["IL6", "mode"] == "secreted" and genes.loc["IL6", "mode_source"] == "prediction"
assert genes.loc["IL6ST", "mode"] == "membrane_and_soluble" and genes.loc["IL6ST", "mode_source"] == "curated"
assert genes.loc["IL6ST", "soluble_function"] == "decoy" and genes.loc["IL6ST", "curated_pmids"] == "123"
prot = isochat.db_table("homo_sapiens", "proteins", cfg=cfg)
assert len(prot) == 7 and prot.protein_md5.is_unique
assert genes.loc["CCL21", "gene_names"] == "CCL21A"
iso = isochat.release_view("Human_GRCh38_e116", cfg)
cols = ["tx_name", "roles", "evidence", "sp", "n_tm", "is_reference", "sp_lost", "tm_lost", "dom_cov_min", "domains_lost",
        "uniprot", "uniprot_isoform", "mode"]
print(iso[cols].to_string(index=False))
r = iso.set_index("tx_name")
T = (True, "True")
assert r.loc["IL6R-202", "tm_lost"] in T and r.loc["IL6R-202", "sp"] in T
assert r.loc["IL6R-203", "sp_lost"] in T
assert r.loc["IL6-201", "evidence"] == "interproscan" and r.loc["IL6R-201", "evidence"] == "matches_api"
assert r.loc["IL6R-205", "protein_md5"] == "" and pd.isna(r.loc["IL6R-205", "evidence"])            # non-coding: no protein
assert r.loc["IL6R-201", "uniprot"] == "P08887" and r.loc["IL6R-202", "uniprot"] == "P08887-2"
assert r.loc["IL6R-202", "uniprot_isoform"] == "2" and r.loc["IL6R-201", "uniprot_isoform"] == "1"
assert r.loc["IL6R-201", "roles"] == "receptor" and r.loc["IL6-201", "roles"] == "ligand"
assert str(r.loc["IL6-201", "n_tm"]) in ("0", "0.0") and r.loc["IL6-201", "sp"] in T   # Phobius (no TMbed in jobs)

# detection reads the same transcripts table
t115 = pd.read_csv(TMP / "refprep" / "Human_GRCh38_e115" / "tx_table.tsv.gz", sep="\t", dtype=str)
t116 = pd.read_csv(TMP / "refprep" / "Human_GRCh38_e116" / "tx_table.tsv.gz", sep="\t", dtype=str)
d1 = isochat.detect_reference(list(t116.tx_id), cfg)
d2 = isochat.detect_reference(list(t115.tx_id), cfg)
d3 = isochat.detect_reference(list(t115.tx_name) + ["BambuTx12", "IL6-undef"], cfg)
print(d1[["ref", "kind", "recall", "jaccard"]].to_string(index=False))
print(d3[["ref", "kind", "recall", "jaccard"]].to_string(index=False))
assert d1.ref[0] == "Human_GRCh38_e116" and d2.ref[0] == "Human_GRCh38_e115" and d3.ref[0] == "Human_GRCh38_e115"
assert d1.recall[0] == 1 and d2.recall[0] == 1
print(isochat.release_diff("Human_GRCh38_e115", "Human_GRCh38_e116", cfg))
# phase 2: job resume - status endpoint down after submission -> stop; next run collects the same job
shutil.rmtree(TMP / "annotation")
STATE.update(jd_submits=0, jd_status_calls={}, seen_md5=[], matches_calls=1, status_down=True)
st = isochat.annotate_proteins("homo_sapiens", cfg=cfg)
assert st["state"].startswith("stopped") and STATE["jd_submits"] == 2, st
STATE["status_down"] = False
st = isochat.annotate_proteins("homo_sapiens", cfg=cfg)
assert st["state"] == "complete" and STATE["jd_submits"] == 2, (st, STATE["jd_submits"])
# phase 2b: UniProt down -> InterPro still runs, state 'incomplete', next run completes UniProt
shutil.rmtree(TMP / "annotation")
STATE.update(matches_calls=1, uni_down=True)
st = isochat.annotate_proteins("homo_sapiens", cfg=cfg)
assert st["state"].startswith("incomplete: UniProt") and st["evidence_missing"] == 0, st
STATE["uni_down"] = False
st = isochat.annotate_proteins("homo_sapiens", cfg=cfg)
assert st["state"] == "complete", st
# phase 3: no email -> InterProScan skipped, UniProt still done, state 'incomplete'
shutil.rmtree(TMP / "annotation")
STATE["matches_calls"] = 1
cfg2 = copy.deepcopy(cfg)
cfg2["annotation"]["email"] = ""
st = isochat.annotate_proteins("homo_sapiens", cfg=cfg2)
assert st["state"].startswith("incomplete") and st["uniprot"]["queried"] == 4, st
print("ALL TESTS PASSED")
srv.shutdown()
shutil.rmtree(TMP, ignore_errors=True)
