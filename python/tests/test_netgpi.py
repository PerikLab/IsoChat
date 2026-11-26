"""NetGPI 1.1 client (mock DTU web server on 127.0.0.1, no network) and rule C10 (isoform_gpi: an isoform's own
GPI signal is its membrane anchor).

    python IsoChat/tests/test_netgpi.py
"""
import gzip, json, re, sys, tempfile, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd  # noqa: E402
import isochat.annotate as A  # noqa: E402
from isochat import matrices as M  # noqa: E402

A.BACKOFF = 0.01
OUTPUT = """# NetGPI-1.1\tOrganism: Eukarya\tTimestamp: 20261113000000
# ID\tLength\tPred. GPI-Anchored\tOmega-site pos.\tLikelihood
A1B2C3\t250\tGPI-Anchored\t228\t0.861
d4e5f6\t300\tNot GPI-Anchored\t-\t0.988
"""
GPI_TAIL = "NGTSSAPGLLLLLLAVLGLLL"          # mock server: sequences ending like this are 'GPI-Anchored'


def test_parse_output():
    r = A.parse_netgpi(OUTPUT)
    assert r == {"A1B2C3": {"gpi": True, "omega": 228, "likelihood": 0.861},
                 "D4E5F6": {"gpi": False, "omega": None, "likelihood": 0.988}}
    assert A.parse_netgpi(OUTPUT.replace("\t", "   "))["D4E5F6"]["gpi"] is False     # space-separated too
    assert A.netgpi_sequence("MKTAYIAKQRQISFVK*") == ("MKTAYIAKQRQISFVK", "")
    assert A.netgpi_sequence("MKTAYIAXQRQISFVK")[1].startswith("not predicted: non-standard")
    assert A.netgpi_sequence("MKT*AYIAKQRQISFVK")[1].startswith("not predicted")      # internal stop


# ---------------------------------------------------------------- mock DTU server
def serve():
    st = {"posts": [], "jobs": {}, "polls": {}, "hold": set(), "illegal": False, "n": 0}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, headers=()):
            self.send_response(code)
            for k, v in headers:
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"]))
            boundary = self.headers["Content-Type"].split("boundary=")[1].encode()
            fields = {}
            for part in body.split(b"--" + boundary)[1:-1]:
                head, _, content = part.partition(b"\r\n\r\n")
                fields[re.search(rb'name="([^"]+)"', head).group(1).decode()] = content[:-2].decode()
            assert fields["configfile"] == "/var/www/html/services/NetGPI-1.1/webface.cf" and fields["format"] == "short"
            seqs = dict(re.findall(r">(\S+)\n([A-Z\n]+)", fields["uploadfile"]))
            seqs = {k: v.replace("\n", "") for k, v in seqs.items()}
            assert all(set(s) <= A.STANDARD_AA for s in seqs.values())
            st["posts"].append(list(seqs))
            if st["illegal"]:
                return self.send(200, b"<html><p>Illegal character in sequence 3: 'B'</p></html>")
            st["n"] += 1
            job = f"JOB{st['n']:04d}"
            st["jobs"][job] = seqs
            self.send(302, b"", [("Location", f"{BASE}/cgi-bin/webface2.fcgi?jobid={job}&wait=20")])

        def do_GET(self):
            u = urllib.parse.urlparse(self.path)
            if u.path == "/cgi-bin/webface2.fcgi":
                job = urllib.parse.parse_qs(u.query)["jobid"][0]
                if job not in st["jobs"]:
                    return self.send(404, b"no such job")
                st["polls"][job] = st["polls"].get(job, 0) + 1
                done = st["polls"][job] > 1 and job not in st["hold"]
                return self.send(200, b"<h2>Prediction summary</h2>" if done else b"Job status: queued")
            m = re.fullmatch(r"/services/NetGPI-1\.1/tmp/(\w+)/output_protein_type\.txt", u.path)
            if m and m.group(1) in st["jobs"]:
                lines = ["# NetGPI-1.1", "# ID\tLength\tPred. GPI-Anchored\tOmega-site pos.\tLikelihood"]
                for k, s in st["jobs"][m.group(1)].items():
                    lines.append(f"{k}\t{len(s)}\tGPI-Anchored\t{len(s) - 20}\t0.9" if s.endswith(GPI_TAIL)
                                 else f"{k}\t{len(s)}\tNot GPI-Anchored\t-\t0.95")
                return self.send(200, ("\n".join(lines) + "\n").encode())
            self.send(404, b"")

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{srv.server_address[1]}", st, srv


BASE = ""
ECD = "MLAVGCALLAALLAAPGAAQEVARGVLTSLPGDSVTLTCPGVEPEDNATVHWVLRKPAAGSHPSRWAGMGRR"


def test_run_netgpi_mock_server():
    global BASE
    BASE, st, srv = serve()
    kw = dict(server=f"{BASE}/cgi-bin/webface2.fcgi", results=f"{BASE}/services/NetGPI-1.1/tmp", pause=0, poll=0)
    try:
        tmp = Path(tempfile.mkdtemp(prefix="isochat_netgpi_"))
        seqs = {"AA01": ECD + GPI_TAIL + "*", "aa02": ECD + "RRKKQ", "AA03": ECD + "X" + GPI_TAIL,
                "AA04": ECD + "SS" + GPI_TAIL, "AA05": ECD + "GQ"}
        store = A.JsonlStore(tmp / "netgpi.jsonl", "md5")
        res = A.run_netgpi(seqs, store, batch=2, **kw)
        assert res == {"jobs": 2, "predicted": 4, "not_predicted": 1}, res
        assert [len(p) for p in st["posts"]] == [2, 2] and "AA03" not in sum(st["posts"], [])
        rec = {r["md5"]: r for r in store.records()}
        assert rec["AA01"]["gpi"] is True and rec["AA01"]["omega"] == len(ECD + GPI_TAIL) - 20
        assert rec["AA02"]["gpi"] is False and rec["AA02"]["likelihood"] == 0.95 and rec["AA02"]["omega"] is None
        assert rec["AA03"]["gpi"] is None and "non-standard" in rec["AA03"]["note"]
        assert set(rec["AA01"]) >= {"md5", "gpi", "omega", "likelihood", "date"}
        # resume: everything cached -> no request at all
        n_posts = len(st["posts"])
        assert A.run_netgpi(seqs, A.JsonlStore(tmp / "netgpi.jsonl", "md5"), **kw)["jobs"] == 0
        assert len(st["posts"]) == n_posts
        # a stop while the server works (here: wait limit) keeps the job; the next run collects it, no new upload
        seqs2 = {"BB01": ECD + GPI_TAIL, "BB02": ECD + "KK"}
        st["hold"].add(f"JOB{st['n'] + 1:04d}")
        try:
            A.run_netgpi(seqs2, store, **{**kw, "max_wait": 0})
            assert False, "expected Stop"
        except A.Stop as e:
            assert "not finished" in str(e)
        assert "BB01" not in store
        st["hold"].clear()
        n_posts = len(st["posts"])
        r = A.run_netgpi(seqs2, A.JsonlStore(tmp / "netgpi.jsonl", "md5"), **kw)
        assert r["jobs"] == 0 and r["predicted"] == 2 and len(st["posts"]) == n_posts
        # a job the server no longer knows is submitted again
        with open(tmp / "netgpi_jobs.jsonl", "a") as fh:
            fh.write(json.dumps({"job": "GONE", "state": "submitted", "t": __import__("time").time(),
                                 "md5s": ["CC01"]}) + "\n")
        r = A.run_netgpi({"CC01": ECD + "SS"}, store, **kw)
        assert r["jobs"] == 1 and "CC01" in store
        # 'Illegal' answer: clean stop with the server's message, nothing recorded
        st["illegal"] = True
        try:
            A.run_netgpi({"DD01": ECD}, store, **kw)
            assert False, "expected Stop"
        except A.Stop as e:
            assert isinstance(e, A.NetGpiRejected) and "Illegal character in sequence 3" in str(e)
        assert "DD01" not in store
        # time budget used up: clean stop before any upload
        st["illegal"] = False
        n_posts = len(st["posts"])
        try:
            A.run_netgpi({"EE01": ECD}, store, budget=A.Budget(-1), **kw)
            assert False, "expected Stop"
        except A.Stop as e:
            assert "budget" in str(e)
        assert len(st["posts"]) == n_posts
    finally:
        srv.shutdown()


def test_netgpi_for_species_selection():
    """Proteins of membrane-anchored / membrane-mode genes only, from sequences.fa.gz; cache read by build_m3."""
    global BASE
    import isochat.db as D
    BASE, st, srv = serve()
    tmp = Path(tempfile.mkdtemp(prefix="isochat_netgpi_"))
    cfg = {"project": {"resources_dir": str(tmp)}, "matrices": {},
           "annotation": {"netgpi_server": f"{BASE}/cgi-bin/webface2.fcgi",
                          "netgpi_results": f"{BASE}/services/NetGPI-1.1/tmp", "netgpi_pause": 0}}
    sp = "mus_musculus"
    d = tmp / "isochat_db" / sp
    d.mkdir(parents=True)
    with gzip.open(d / "sequences.fa.gz", "wt") as fh:
        for m, s in (("M1", ECD + GPI_TAIL), ("M2", ECD + "RR"), ("M3", ECD + "KK"), ("M4", ECD + "QQ")):
            fh.write(f">{m}\n{s}\n")
    tables = {"genes": pd.DataFrame({"gene_id_base": ["G1", "G2", "G3"], "mode": ["secreted", "membrane", "secreted"],
                                     "n_tm": ["1", "0", "0"], "gpi": ["False", "False", "False"]}),
              "proteins": pd.DataFrame({"gene_id_base": ["G1", "G1", "G2", "G3"], "protein_md5": ["M1", "M2", "M3", "M4"]})}
    saved = D.db_table
    D.db_table = lambda species, table="isoforms", release=None, cfg=None, usecols=None: tables[table]
    try:
        assert set(A.netgpi_targets(sp, cfg)) == {"M1", "M2", "M3"}                 # G3: secreted, no anchor
        s = A.netgpi_for_species(sp, cfg, fetch=False)
        assert s["to_do"] == 3 and s["state"].startswith("incomplete") and not st["posts"]
        s = A.netgpi_for_species(sp, cfg)
        assert s["state"] == "complete" and s["gpi_anchored"] == 1 and s["with_prediction"] == 3, s
        assert A.netgpi_calls(sp, cfg)["M1"]["gpi"] is True
        assert M.netgpi_or_cache(sp, cfg)["M1"]["gpi"] is True
        assert M.netgpi_or_cache(sp, {"matrices": {}}) == {}                          # toy config: no cache
    finally:
        D.db_table = saved
        srv.shutdown()


# ---------------------------------------------------------------- rule C10 on toy M2 rows
def m2row(element, category, md5, gene="N2", mode="membrane", coverage=1.0):
    return {"gene_id_base": gene, "cellchat_gene": gene, "mode": mode, "protein_md5": md5,
            "is_reference": str(md5.endswith("0")), "element": element, "element_type": element.split(":")[0],
            "category": category, "side": "", "name": "", "ref_start": "1", "ref_end": "10", "iso_start": "1",
            "coverage": str(coverage), "predicted": "", "hmm_ratio": "", "sites_total": "", "sites_kept": "",
            "iso_window": "", "alt_homology": ""}


def toy_m2(gene="N2", sp=True):
    """Reference P0: SP, one TM helix (membrane anchor), extracellular binding domain, cytoplasmic tail (signalling).
    P1-P3: SP and binding domain kept, TM helix + tail replaced by another C-terminus (Ncam2 isoform 2)."""
    rows = []
    for md5, kept in (("P0", 1.0), ("P1", 0.0), ("P2", 0.0), ("P3", 0.0)):
        md5 = f"{gene}{md5}"
        if sp:
            rows.append(m2row("signal_peptide:1", "signal_peptide", md5, gene))
        rows += [m2row("domain:IPR1#1", "binding", md5, gene), m2row("transmembrane:1", "membrane_anchor", md5, gene, coverage=kept),
                 m2row("cytoplasmic_tail:1", "signalling", md5, gene, coverage=kept)]
    return rows


def run_m3(rows, roles, netgpi, th=None):
    saved = M.db_table
    M.db_table = lambda species, table="isoforms", cfg=None, usecols=None, release=None: pd.DataFrame(
        [{"gene_id_base": g, "roles": r} for g, r in roles.items()])
    try:
        return M.build_m3("mus_musculus", {"matrices": {}}, m2=pd.DataFrame(rows), th=th, write=False,
                          netgpi=netgpi).set_index("protein_md5")
    finally:
        M.db_table = saved


GPI = {"gpi": True, "omega": 680, "likelihood": 0.9}
NOT = {"gpi": False, "omega": None, "likelihood": 0.97}
CALLS = {"N2P0": NOT, "N2P1": GPI, "N2P3": NOT, "T2P1": GPI}       # N2P2: no NetGPI data


def test_c10_isoform_gpi():
    on = run_m3(toy_m2(), {"N2": "receptor"}, CALLS)
    off = run_m3(toy_m2(), {"N2": "receptor"}, CALLS, th={"isoform_gpi": False})
    rows = lambda t: {m: r for m, r in t.reset_index().to_dict("index").items()}
    on_r = {r["protein_md5"]: r for r in rows(on).values()}
    off_r = {r["protein_md5"]: r for r in rows(off).values()}
    # own GPI signal: anchor kept, at the surface; signalling module lost -> decoy_membrane (not soluble)
    r = on_r["N2P1"]
    assert r["membrane_anchor_ok"] == 1 and r["own_gpi_anchor"] == 1 and r["netgpi"] == 1 and r["netgpi_omega"] == 680
    assert M.protein_class(r, "receptor")[0] == "decoy_membrane" and M.predicted_location(r) == "surface"
    assert M.protein_class(r, "ligand")[0] == "competent" and M.protein_class(r, "ligand")[1] == ""
    # switched off: the old result (soluble decoy / secreted soluble ligand)
    r = off_r["N2P1"]
    assert r["membrane_anchor_ok"] == 0 and r["own_gpi_anchor"] == 0 and r["netgpi"] == 1
    assert M.protein_class(r, "receptor")[0] == "decoy_soluble" and M.predicted_location(r) == "secreted"
    assert M.protein_class(r, "ligand")[1] == "membrane anchor lost: secreted soluble form of the ligand"
    # no NetGPI data / predicted not GPI-anchored: as before; reference unchanged
    for m in ("N2P2", "N2P3", "N2P0"):
        a, b = on_r[m], off_r[m]
        assert M.protein_class(a, "receptor") == M.protein_class(b, "receptor")
        assert M.predicted_location(a) == M.predicted_location(b) and a["membrane_anchor_ok"] == b["membrane_anchor_ok"]
    assert on_r["N2P2"]["netgpi"] == "" and on_r["N2P3"]["netgpi"] == 0 and on_r["N2P3"]["own_gpi_anchor"] == 0
    # likelihood threshold above the call's likelihood -> no rescue
    t = run_m3(toy_m2(), {"N2": "receptor"}, CALLS, th={"netgpi_min_likelihood": 0.95}).loc["N2P1"]
    assert t["membrane_anchor_ok"] == 0 and t["own_gpi_anchor"] == 0
    # type II protein (no signal peptide: the TM helix is the signal anchor) -> no ER entry, no rescue
    t2 = run_m3(toy_m2("T2", sp=False), {"T2": "receptor"}, CALLS).reset_index().set_index("protein_md5")
    r = {**t2.loc["T2P1"].to_dict(), "protein_md5": "T2P1"}
    assert r["own_gpi_anchor"] == 0 and r["membrane_anchor_ok"] == 0
    assert M.protein_class(r, "receptor")[0] == "no_signal" and M.predicted_location(r) == "intracellular"
    # M3 files without the new columns (built before C10): predicted_location as before
    old = {k: v for k, v in off_r["N2P1"].items() if not k.startswith(("netgpi", "own_gpi"))}
    assert M.predicted_location(old) == "secreted"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("NETGPI TESTS PASSED")
