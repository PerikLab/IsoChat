"""Pure rule tests (no network, no DB): location evidence on top of the structural rules, and the rules' location."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from isochat import matrices as M  # noqa: E402


def row(mode="membrane", **kw):
    r = {"mode": mode, "n_tm_ref": "1", "n_tm_kept": "1"}
    for c in M.CATEGORIES:
        r[f"{c}_ref"], r[f"{c}_ok"] = "0", ""
    for c, (ref, ok) in kw.items():
        r[f"{c}_ref"], r[f"{c}_ok"] = str(ref), str(ok)
    return r


SURF = {"surface"}
# type I receptor isoform: SP, anchor, binding, signalling all kept by the rules
rec = row(signal_peptide=(1, 1), membrane_anchor=(1, 1), binding=(1, 1), signalling=(1, 1))
assert M.protein_class(rec, "receptor")[0] == "competent"
assert M.located_class(rec, "receptor", "", "", "secreted", SURF)[0] == "decoy_soluble"         # soluble splice form
assert M.located_class(rec, "receptor", "", "", "intracellular", SURF)[0] == "no_signal"        # retained in the ER
assert M.located_class(rec, "receptor", "", "", "surface", SURF)[0] == "competent"
# intracellular receptor (nuclear receptor): an intracellular isoform is where the gene normally is -> rules stand
nr = row(mode="unknown", binding=(1, 1))
nr["n_tm_ref"] = nr["n_tm_kept"] = "0"
assert M.located_class(nr, "receptor", "", "", "intracellular", {"intracellular"}) is None
assert M.predicted_location(nr) == "intracellular"                    # no signal peptide, no TM: not exported
# rules lost the anchor, UniProt places the isoform at the surface like the canonical -> anchored; signalling decides
lost = row(signal_peptide=(1, 1), membrane_anchor=(1, 0), binding=(1, 1), signalling=(1, 0))
assert M.protein_class(lost, "receptor")[0] == "decoy_soluble"
assert M.located_class(lost, "receptor", "", "", "surface", SURF)[0] == "decoy_membrane"
# structural loss is never rescued by a location
nob = row(signal_peptide=(1, 1), membrane_anchor=(1, 1), binding=(1, 0))
assert M.located_class(nob, "receptor", "", "", "secreted", SURF) is None
# secreted ligand whose signal peptide the predictors missed, UniProt: secreted like the canonical -> competent
lig = row(mode="secreted", signal_peptide=(1, 0), ligand_core=(1, 1))
lig["n_tm_ref"] = lig["n_tm_kept"] = "0"
assert M.protein_class(lig, "ligand")[0] == "trap_intracellular"
assert M.located_class(lig, "ligand", "", "", "secreted", {"secreted"})[0] == "competent"
assert M.located_class(row(mode="secreted", signal_peptide=(1, 1), ligand_core=(1, 1)), "ligand", "", "",
                       "intracellular", {"secreted"})[0] == "trap_intracellular"
# membrane ligand, soluble form curated as decoy
ml = row(mode="membrane_and_soluble", signal_peptide=(1, 1), membrane_anchor=(1, 1), ligand_core=(1, 1))
assert M.located_class(ml, "ligand", "", "decoy", "secreted", SURF)[0] == "decoy_soluble"
assert M.located_class(ml, "ligand", "", "", "secreted", SURF)[0] == "competent"
# multi-pass receptor: intracellular isoform -> no_signal; a surface statement restores the helices
gp = row(signal_peptide=(0, ""), membrane_anchor=(1, 0), binding=(1, 1), signalling=(1, 1), core=(1, 1))
gp["n_tm_ref"], gp["n_tm_kept"] = "7", "5"
assert M.protein_class(gp, "receptor")[0] == "no_signal"
assert M.located_class(gp, "receptor", "", "", "surface", SURF)[0] == "competent"
assert M.located_class(gp, "receptor", "", "", "intracellular", SURF)[0] == "no_signal"
assert M.located_class(gp, "receptor", "", "", "secreted", SURF) is None
# enzymes of small-molecule ligands: location decides nothing
assert M.evidence_class(row(mode="small_molecule", catalytic=(1, 1)), "ligand", location="intracellular") is None
print("RULE TESTS PASSED")

# signal peptide: SignalP silent (ran, no match) + TMbed predicts one -> signal peptide (Fgf7, Pcdhb9, Nps)
from isochat.db import summarize_protein  # noqa: E402
tb = [{"src": "TMbed", "lib": "TMbed", "acc": "Signal_peptide", "model": "Signal_peptide", "loc": [[1, 34, None]]}]
assert summarize_protein(tb, None, {"signalp", "tmbed", "phobius"})["sp"] is True
assert summarize_protein([], None, {"signalp", "tmbed", "phobius"})["sp"] is False
ph = [{"src": "Phobius", "lib": "Phobius", "acc": "SIGNAL_PEPTIDE", "model": "SIGNAL_PEPTIDE", "loc": [[1, 23, None]]}]
assert summarize_protein(ph, None, {"signalp", "tmbed", "phobius"})["sp"] is False      # Phobius alone, SignalP + TMbed silent
assert summarize_protein(ph, None, {"phobius"})["sp"] is True                           # neither ran: Phobius decides
# M3: the reference signal peptide kept as the protein's own N-terminus counts as kept, wherever the prediction failed
import pandas as pd  # noqa: E402
m2 = pd.DataFrame({"element_type": "signal_peptide", "category": "signal_peptide", "predicted": ["False", "False", "True"],
                   "coverage": ["1.0", "1.0", "0.0"], "iso_start": ["1", "21", ""], "hmm_ratio": "", "sites_total": "",
                   "sites_kept": ""})
assert M.element_ok(m2).tolist() == [True, False, True]       # identical N-terminus / internal (N-terminal extension) / own SP
print("SIGNAL PEPTIDE TESTS PASSED")

# UniProt canonical sequences without an identical Ensembl protein: fetched once, MD5-checked, cached
import tempfile  # noqa: E402
from isochat import annotate as A  # noqa: E402
tmp = Path(tempfile.mkdtemp())
seq_a, seq_b = "MKTAYIAKQRQISFVKSHFSRQ", "MSSSEEVSWISWFCGLRGNEF"
saved = (M.uniprot_reference_features, M.protein_sequences, M.annotation_dir, A._uniprot_search)
M.uniprot_reference_features = lambda sp, cfg: {"G1": {"md5": A.md5_of(seq_a), "acc": "P00001"},
                                                "G2": {"md5": A.md5_of(seq_b), "acc": "P00002"},
                                                "G3": {"md5": "AAAA", "acc": "P00003"}}
M.protein_sequences = lambda sp, cfg, write=False: {A.md5_of(seq_b): seq_b}          # G2 has an Ensembl twin
M.annotation_dir = lambda cfg, sp: tmp
calls = []
A._uniprot_search = lambda base, q, fields, **k: calls.append(q) or [{"sequence": {"value": seq_a}},
                                                                  {"sequence": {"value": "MXXXX"}}]   # MD5 mismatch
try:
    got = M.uniprot_canonical_sequences("homo_sapiens", {"annotation": {}})
    assert got == {A.md5_of(seq_a): seq_a} and calls == ["accession:P00001 OR accession:P00003"], (got, calls)
    again = M.uniprot_canonical_sequences("homo_sapiens", {"annotation": {}})        # P00003 retried, P00001 cached
    assert again == got and calls[-1] == "accession:P00003", calls
    assert M.uniprot_canonical_sequences("homo_sapiens", {"annotation": {}}, fetch=False) == got
finally:
    M.uniprot_reference_features, M.protein_sequences, M.annotation_dir, A._uniprot_search = saved
# curated binding residues: parser
assert M.parse_positions("P296,G297,P327") == [(296, "P"), (297, "G"), (327, "P")]
assert len(M.parse_positions("109-149")) == 41 and M.parse_positions("5-6, A9") == [(5, ""), (6, ""), (9, "A")]
# topology: TMbed oriented helix (type I: N-terminus out) beats a Phobius topology inverted by a signal peptide
mt = [{"src": "Phobius", "acc": "TRANSMEMBRANE", "loc": [[20, 40, None], [394, 416, None]]},
      {"src": "Phobius", "acc": "CYTOPLASMIC_DOMAIN", "loc": [[41, 393, None]]},
      {"src": "TMbed", "acc": "Signal_peptide", "loc": [[1, 40, None]]},
      {"src": "TMbed", "acc": "TMhelix_out-to-in", "loc": [[396, 418, None]]}]
side, src = M.topology(mt, None, 500, tmbed_ran=True)
assert src == "tmbed" and side[100] == "out" and side[400] == "tm" and side[450] == "in", (src, side[100], side[450])
side, src = M.topology([mt[0], mt[1]], None, 500, tmbed_ran=True)    # TMbed ran, no helix: Phobius is not used
assert src == "" and side[100] == ""
print("CANONICAL SEQUENCES / CURATED SITES / TOPOLOGY TESTS PASSED")


def test_gene_entries_prefers_primary_name():
    from isochat.annotate import gene_entries
    nell2 = {"acc": "Q99435", "gene": "NELL2", "synonyms": ["NRP2"]}
    nrp2 = {"acc": "O60462", "gene": "NRP2", "synonyms": ["VEGF165R2"]}
    assert gene_entries({"gene": "NRP2", "entries": [nell2, nrp2]}) == [nrp2]
    assert gene_entries({"gene": "Nrp2", "entries": [nell2, nrp2]}) == [nrp2]          # case-insensitive (mouse)
    only_syn = {"gene": "OLDNAME", "entries": [nell2]}
    assert gene_entries(only_syn) == [nell2]                                             # synonym hit as fallback
    assert gene_entries({"gene": "X", "entries": []}) == [] and gene_entries({}) == []


def test_validation_candidate_parsing():
    from isochat.candidates import compact_function, _isoform_names, class_hint
    e = {"primaryAccession": "P17948", "genes": [{"geneName": {"value": "FLT1"}}], "comments": [
        {"commentType": "FUNCTION", "molecule": "Isoform 2", "texts": [{"value": "May function as decoy receptor for VEGFA",
         "evidences": [{"evidenceCode": "ECO:0000269", "source": "PubMed", "id": "21752276"}]}]},
        {"commentType": "ALTERNATIVE PRODUCTS", "isoforms": [
            {"name": {"value": "1"}, "isoformIds": ["P17948-1"], "isoformSequenceStatus": "Displayed"},
            {"name": {"value": "2"}, "synonyms": [{"value": "sFlt1"}], "isoformIds": ["P17948-2"],
             "isoformSequenceStatus": "Described"}]}]}
    c = compact_function(e)
    assert c["gene"] == "FLT1" and c["functions"][0]["molecule"] == "Isoform 2"
    assert c["functions"][0]["ev"] == ["ECO:0000269|PubMed:21752276"]
    assert [i["status"] for i in c["isoforms"]] == ["Displayed", "Described"]
    assert _isoform_names("Isoform 2") == ["2"] and _isoform_names("Isoforms 2 and 3") == ["2", "3"]
    assert _isoform_names("Soluble interleukin-6 receptor subunit alpha") == []
    assert class_hint("May function as decoy receptor for VEGFA") == "decoy_soluble"
    assert class_hint("Unable to mediate canonical IL-1 signaling") == "no_signal"
    assert class_hint("Acts as a dominant-negative regulator of the long form") == "decoy_membrane"
    assert class_hint("Is not secreted and accumulates in the nucleus") == "trap_intracellular"
    assert class_hint("Binds IL6 and activates STAT3") == "competent"


# =========================================================================== rule changes of 2026-11-12 (C1-C9)
# toy inputs only; every rule is also checked switched off (= the rules of the 2026-11-05 build)
OFF = {k: False for k in M.RULES}
CFG = {"matrices": {}}                                  # non-empty: build_m3 / gene_interfaces never load config.yaml


def m2row(element, category, gene="G1", md5="P1", mode="membrane", **kw):
    r = {"gene_id_base": gene, "cellchat_gene": gene, "mode": mode, "protein_md5": md5, "is_reference": "False",
         "element": element, "element_type": element.split(":")[0], "category": category, "side": "", "name": "",
         "ref_start": "1", "ref_end": "10", "iso_start": "1", "coverage": "1.0", "predicted": "", "hmm_ratio": "",
         "sites_total": "", "sites_kept": "", "iso_window": "", "alt_homology": ""}
    r.update({k: str(v) for k, v in kw.items()})
    return r


def run_m3(rows, roles, th=None):
    """build_m3 on a toy M2, with the genes table (roles) patched in."""
    saved = M.db_table
    M.db_table = lambda species, table="isoforms", cfg=None, usecols=None, release=None: pd.DataFrame(
        [{"gene_id_base": g, "roles": r} for g, r in roles.items()])
    try:
        return M.build_m3("homo_sapiens", CFG, m2=pd.DataFrame(rows), th=th, write=False).set_index("protein_md5")
    finally:
        M.db_table = saved


def test_c1_partial_interface_on_intact_module():
    # PRLR deltaS1-like receptor: S1 module deleted, S2 module intact, 11/27 interface residues kept
    base = [m2row("signal_peptide:1", "signal_peptide", predicted="True"),
            m2row("transmembrane:1", "membrane_anchor", predicted="True"),
            m2row("domain:S1#1", "binding", ref_start=25, ref_end=120, coverage=0.0, hmm_ratio=0.0),
            m2row("domain:S2#1", "binding", ref_start=127, ref_end=229, coverage=1.0, hmm_ratio=1.0)]
    rows = base + [m2row("interface:partner", "binding", ref_start=41, ref_end=212, sites_total=27, sites_kept=11,
                         name="27 residues; PDB")]
    m3 = run_m3(rows, {"G1": "receptor"})
    assert m3.loc["P1", "binding_ok"] == 1 and m3.loc["P1", "binding_basis"] == "interface"
    assert M.protein_class(m3.loc["P1"].to_dict(), "receptor")[0] == "competent"
    assert run_m3(rows, {"G1": "receptor"}, {"partial_interface": False}).loc["P1", "binding_ok"] == 0
    assert run_m3(rows, {"G1": "receptor"}, {"interface_module": 0.5}).loc["P1", "binding_ok"] == 0     # 0.41 < 0.5
    # the overlapping module itself damaged (residues lost inside it): no rescue
    broken = [dict(r) for r in rows]
    broken[3].update(coverage="0.6")
    assert run_m3(broken, {"G1": "receptor"}).loc["P1", "binding_ok"] == 0
    # element name: "(reduced affinity)" dropped (B12; IL3RA SP2 binds with high affinity)
    import inspect
    src = inspect.getsource(M.build_m3)
    assert "partial interface on an intact binding module" in src and "reduced affinity" not in src


def test_c2_tm_window():
    # CRH-R1d-like: 13/23 TM7 residues kept, a predicted (shortened) helix overlaps them
    m2 = pd.DataFrame([m2row("transmembrane:7", "core", ref_start=343, ref_end=365, coverage=0.565, predicted="True",
                             iso_window=w) for w in (13, 23, "")])
    assert M.element_ok(m2).tolist() == [False, True, True]     # in-frame deletion / replacement / old M2 (no column)
    assert M.element_ok(m2, OFF).tolist() == [True, True, True]
    # preserve() measures the window: residues between the shared residues flanking the helix
    fl, fr = "MKTAYIAKQRQISFVKSHFSRQ", "PEESGGGLVQPGGSKRDSCAAS"
    ref = fl + "L" * 23 + fr
    el = {"element_type": "transmembrane", "ref_start": 23, "ref_end": 45}
    for iso, want in ((fl + "L" * 13 + fr, 13), (fl + "I" * 23 + fr, 23), (fl + fr, 0)):
        assert M.preserve(el, ref, iso, M.PairMap(ref, iso, []), {}, [])["iso_window"] == want, iso


def test_c3_homologous_alternative_exon():
    fl, fr = "MKTAYIAKQRQISFVKSHFSRQ", "PEESGGGLVQPGGSKRDSCAAS"
    ref = fl + "W" * 20 + fr
    el = {"element_type": "domain", "ref_start": 23, "ref_end": 42, "_hmm": None, "_members": [], "_sites": []}
    hom = M.preserve(el, ref, fl + "F" * 20 + fr, M.PairMap(ref, fl + "F" * 20 + fr, []), {}, [])
    unrel = M.preserve(el, ref, fl + "G" * 20 + fr, M.PairMap(ref, fl + "G" * 20 + fr, []), {}, [])
    dele = M.preserve(el, ref, fl + fr, M.PairMap(ref, fl + fr, []), {}, [])
    assert hom["alt_homology"] == 1.0 and unrel["alt_homology"] == 0.0 and "alt_homology" not in dele
    # element_ok, alternative-exon branch (coverage < 0.9, full HMM, binding-like)
    m2 = pd.DataFrame([m2row("domain:D#1", "ligand_core", coverage=0.714, hmm_ratio=1.0, alt_homology=h)
                       for h in (0.28, 0.94, "")])
    assert M.element_ok(m2).tolist() == [False, True, True]
    assert M.element_ok(m2, OFF).tolist() == [True, True, True]
    # build_m3 interface rescue "same domain models (alternative exon)" (CLEC2D isoform 2 with curated residues)
    rows = [m2row("domain:CTLD#1", "ligand_core", ref_start=75, ref_end=186, coverage=0.714, hmm_ratio=1.0,
                  alt_homology=0.28),
            m2row("interface:partner", "ligand_core", ref_start=165, ref_end=181, sites_total=6, sites_kept=0)]
    assert run_m3(rows, {"G1": "ligand"}).loc["P1", "ligand_core_ok"] == 0
    assert run_m3(rows, {"G1": "ligand"}, {"homologous_exon": False}).loc["P1", "ligand_core_ok"] == 1


def test_c4_enzyme_cofactor_catalytic_core():
    seq = "M" + "A" * 199
    dom = {"src": "Pfam", "acc": "PF00001", "ipr": "IPR000001", "ipr_name": "MBOAT-like",
           "loc": [[10, 150, None, {"hmm": [1, 140, 140], "sites": []}]]}
    uni = {"features": [{"type": "Active site", "start": 120, "end": 120, "desc": ""}]}
    iface = {"partner": [160, 161, 162], "source": "PDB"}

    def cats(roles, enz):
        els = M.reference_elements("G", roles, "membrane", seq, [dom], {"sp": False, "n_tm": 0}, uni, {}, iface,
                                   enzyme_cofactor=enz)
        return {e["element"]: e["category"] for e in els}

    c = cats("agonist", True)
    assert c["domain:IPR000001#1"] == "catalytic" and c["active:120-120"] == "catalytic"
    assert c["interface:partner"] == "other"                                     # C4 takes precedence over C5
    assert cats("agonist", False)["domain:IPR000001#1"] == "ligand_core"
    assert cats("co_A_receptor", True)["domain:IPR000001#1"] == "binding"         # co-receptors: not enzyme cofactors
    # M3: agonist / antagonist gene with a catalytic element -> binding_basis "catalytic core"
    rows = [m2row("domain:IPR000001#1", "catalytic", gene=g, ref_start=10, ref_end=150, coverage=cov, hmm_ratio=1.0)
            for g, cov in (("ENZ", 0.5), ("COR", 0.5))]
    rows += [m2row("interface:partner", "other", gene="ENZ", sites_total=3, sites_kept=0),
             m2row("domain:B#1", "binding", gene="COR", coverage=1.0, hmm_ratio=1.0)]
    for r in rows:
        r["protein_md5"] = r["gene_id_base"]
    m3 = run_m3(rows, {"ENZ": "agonist", "COR": "co_A_receptor"})
    assert m3.loc["ENZ", "binding_basis"] == "catalytic core" and m3.loc["COR", "binding_basis"] == "domains"
    assert M.protein_class(m3.loc["ENZ"].to_dict(), "agonist") == ("no_signal", "catalytic core lost")
    assert run_m3(rows, {"ENZ": "agonist"}, {"enzyme_cofactors": False}).loc["ENZ", "binding_basis"] == ""
    ok = row(catalytic=(1, 1), ligand_core=(1, 0))
    ok["binding_basis"] = "catalytic core"
    assert M.protein_class(ok, "agonist")[0] == "competent"                      # the lost ligand_core does not decide


def fake_cellchatdb():
    ix = pd.DataFrame([{"ligand": "TGFB1", "receptor": "TGFbR1_R2", "agonist": "", "antagonist": "TGFb antagonist",
                        "co_A_receptor": "", "co_I_receptor": ""},
                       {"ligand": "WNT3A", "receptor": "FZD1", "agonist": "WNT agonist", "antagonist": "",
                        "co_A_receptor": "", "co_I_receptor": ""}])
    cx = pd.DataFrame({"subunit_1": ["TGFBR1"], "subunit_2": ["TGFBR2"]}, index=["TGFbR1_R2"])
    cf = pd.DataFrame({"cofactor1": ["LTBP1", "PORCN"], "cofactor2": ["FZD1", ""]},
                      index=["TGFb antagonist", "WNT agonist"])
    return {"interaction": ix, "complex": cx, "cofactor": cf}


def test_c5_cofactor_partners():
    from isochat import annotate as A
    saved = A.load_cellchatdb
    A.load_cellchatdb = lambda species, cfg=None: fake_cellchatdb()
    try:
        p = M.cellchat_partners("homo_sapiens", CFG)
        # ligand + receptor subunits of the interaction (the structures decide which side a cofactor binds)
        assert p["LTBP1"]["partner"] == {"TGFB1", "TGFBR1", "TGFBR2"} and p["PORCN"]["partner"] == {"WNT3A", "FZD1"}
        assert p["FZD1"]["partner"] == {"WNT3A"}                 # a receptor that is also a cofactor keeps its own
        assert p["TGFBR2"]["partner"] == {"TGFB1"}
        off = M.cellchat_partners("homo_sapiens", {"matrices": {"cofactor_partners": False}})
        assert "LTBP1" not in off and "PORCN" not in off
        only = M.cellchat_partners("homo_sapiens", {"matrices": {"cofactor_partners": ["agonist"]}})
        assert "LTBP1" not in only and only["PORCN"]["partner"] == {"WNT3A", "FZD1"}
    finally:
        A.load_cellchatdb = saved


def run_interfaces(species, partners, uref, own, seqs, fam, ref_md5, cfg=CFG):
    """gene_interfaces on toy inputs (both species share the toy tables)."""
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    (tmp / "proteins.tsv.gz").touch()
    (tmp / "genes.tsv.gz").touch()
    names = ("_acc_symbols", "cellchat_partners", "uniprot_reference_features", "_own_interfaces", "protein_sequences",
             "uniprot_canonical_sequences", "species_dir", "_panther_families", "curated_binding_sites", "db_table")
    saved = {n: getattr(M, n) for n in names}
    M._acc_symbols = lambda cfg: {}
    M.cellchat_partners = lambda sp, cfg: partners if sp == species else {}
    M.uniprot_reference_features = lambda sp, cfg: uref if sp == species else {}
    M._own_interfaces = lambda sp, cfg, sym_of: own if sp == species else {}
    M.protein_sequences = lambda sp, cfg, write=False: seqs if sp == species else {}
    M.uniprot_canonical_sequences = lambda sp, cfg=None, fetch=False: {}
    M.species_dir = lambda cfg, sp: tmp
    M._panther_families = lambda sp, cfg: fam if sp == species else {}
    M.curated_binding_sites = lambda sp, cfg, seqs=None: {}
    M.db_table = lambda sp, table="isoforms", cfg=None, usecols=None, release=None: pd.DataFrame(
        {"cellchat_gene": list(ref_md5), "ref_md5": list(ref_md5.values())})
    try:
        return M.gene_interfaces(species, cfg)
    finally:
        for n, f in saved.items():
            setattr(M, n, f)


MHC = "GSHSLRYFYTAVSRPGLGEPRYMEVGYVDDTEFVRFDSDAENPRYEPRARWMEQEGPEYWERETQKAKGNEQSFRVDLRTLLGYYNQSKGGSHTIQVISGCEVGSDGRLLRGYQQYAYDGCDYIALNEDLKTWTAADMAALITKHKWEQAGEAERLRAYLEGTCVEWLRRYLKNGNATLLRTDSPKAHVTHHSRPEDKVTLRCWALGFYPADITLTWQLNGEELIQDMELVETRPAGDGTFQKWASVVVPLGKEQNYTCRVYHEGLPEPLTLRW"


def test_c6_reference_fallback_without_uniprot():
    # H2-Bl-like gene: no reviewed UniProt entry; paralog H2-K1 has a PDB interface with CD8A (same PANTHER family)
    bl = MHC[:200] + "Q" + MHC[201:]
    args = dict(partners={"H2-Bl": {"partner": {"Cd8a"}, "complex": set()}},
                uref={"H2-K1": {"acc": "P01901", "md5": "K1"}},
                own={"P01901": {"CD8A": set(range(220, 232))}},
                seqs={"K1": MHC, "BL": bl}, fam={"H2-Bl": "PTHR16675", "H2-K1": "PTHR16675"}, ref_md5={"H2-Bl": "BL"})
    out = run_interfaces("mus_musculus", **args)
    assert out["H2-Bl"]["partner"] == list(range(220, 232)) and out["H2-Bl"]["numbering"] == "reference"
    assert "paralog H2-K1" in out["H2-Bl"]["source"]
    assert "H2-Bl" not in run_interfaces("mus_musculus", **args, cfg={"matrices": {"reference_fallback": False}})


def test_c7_integrin_paralog_transfer():
    # ITGA7 without a structure of its own takes the alpha6beta1-laminin-511 interface of ITGA6 when PDBe-KB has it
    a6 = MHC + "KLMNPQRSTV"
    a7 = MHC[:150] + "E" + MHC[151:] + "KLMNPQRSTV"
    args = dict(partners={"ITGA7": {"partner": {"LAMA5", "LAMB1", "LAMC1"}, "complex": {"ITGB1"}}},
                uref={"ITGA7": {"acc": "Q13683", "md5": "A7"}, "ITGA6": {"acc": "P23229", "md5": "A6"}},
                own={"P23229": {"LAMA5": {30, 31, 32}, "ITGB1": {100, 101}}},
                seqs={"A6": a6, "A7": a7}, fam={"ITGA6": "PTHR23220", "ITGA7": "PTHR23220"}, ref_md5={})
    out = run_interfaces("homo_sapiens", **args)
    assert out["ITGA7"]["partner"] == [30, 31, 32] and out["ITGA7"]["complex"] == [100, 101]
    assert "paralog ITGA6" in out["ITGA7"]["source"] and "numbering" not in out["ITGA7"]
    args["own"] = {}                                       # the cache today: PDBe-KB 404 for P23229 -> nothing invented
    assert "ITGA7" not in run_interfaces("homo_sapiens", **args)


def test_c8_first_stop():
    seqs = {"LOF": "MKTAYIAKQRQ*SFVKSHFSRQ*LE", "OK": "MKTAYIAKQRQISFVKSHFSRQ"}
    cut = M.first_stop(seqs)
    assert cut == {"LOF": "MKTAYIAKQRQ", "OK": seqs["OK"]}
    # interface residues after the first stop are not kept by the read-through translation any more
    ref = "MKTAYIAKQRQISFVKSHFSRQLE"
    el = {"element_type": "interface", "ref_start": 13, "ref_end": 22, "_checks": tuple((p, ref[p - 1]) for p in range(13, 23))}
    iso = "MKTAYIAKQRQ*SFVKSHFSRQLE"
    assert M.preserve(el, ref, iso, M.PairMap(ref, iso, []), {}, [])["sites_kept"] == 10
    assert M.preserve(el, ref, cut["LOF"], M.PairMap(ref, cut["LOF"], []), {}, [])["sites_kept"] == 0


def test_c9_receptor_trap():
    # type I receptor, signal peptide lost, anchor + binding + signalling kept -> not exported, intact: trap
    sp_lost = row(signal_peptide=(1, 0), membrane_anchor=(1, 1), binding=(1, 1), signalling=(1, 1))
    assert M.protein_class(sp_lost, "receptor")[0] == "trap_intracellular"
    assert M.protein_class(sp_lost, "receptor", rules=OFF)[0] == "no_signal"
    # also the signalling module (or the anchor) lost -> loss of function
    assert M.protein_class(row(signal_peptide=(1, 0), membrane_anchor=(1, 1), binding=(1, 1), signalling=(1, 0)),
                           "receptor")[0] == "no_signal"
    assert M.protein_class(row(signal_peptide=(1, 0), membrane_anchor=(1, 0), binding=(1, 1), signalling=(1, 1)),
                           "receptor")[0] == "no_signal"
    assert M.protein_class(row(signal_peptide=(1, 0), membrane_anchor=(1, 1), binding=(1, 0), signalling=(1, 1)),
                           "receptor")[0] == "no_signal"
    # type II receptor (no signal peptide): the TM helix is the signal anchor
    t2 = row(membrane_anchor=(1, 0), binding=(1, 1), signalling=(1, 1))
    assert M.protein_class(t2, "receptor")[0] == "trap_intracellular"
    assert M.protein_class(t2, "receptor", rules=OFF)[0] == "decoy_soluble"
    assert M.protein_class(row(membrane_anchor=(1, 0), binding=(1, 1), signalling=(1, 0)), "receptor")[0] == "no_signal"
    # type I receptor keeping its signal peptide and losing the TM stays a soluble decoy (RANK-c, FGFR3-deltaTM)
    assert M.protein_class(row(signal_peptide=(1, 1), membrane_anchor=(1, 0), binding=(1, 1), signalling=(1, 1)),
                           "receptor")[0] == "decoy_soluble"
    # gold: a receptor row labelled trap_intracellular is scored as trap_intracellular
    gold = pd.DataFrame([{"gene": "R1", "isoform_name": "R1-tr", "uniprot_acc": "Q1-2", "class": "trap_intracellular",
                          "expected": M.GOLD_EXPECTED["trap_intracellular"], "structure_can_tell": True,
                          "protein_md5": "P1", "pmids": ""}])
    m3 = pd.DataFrame([{**sp_lost, "cellchat_gene": "R1", "protein_md5": "P1", "gene_id_base": "R1"}])
    genes = pd.DataFrame([{"cellchat_gene": "R1", "roles": "receptor", "active_forms": "", "soluble_function": ""}])
    assert M.predict_gold(gold, m3, genes)["agree"].all()
    assert not M.predict_gold(gold, m3, genes, OFF)["agree"].any()


def test_c11_n_terminal_extension():
    # L-VEGF-like model: the reference signal peptide (with its initiator Met) sits at residue 181 after an in-frame
    # N-terminal extension annotated from an upstream (CUG) start -> the same mRNA makes the secreted AUG protein
    sp = "MNFLLSWVHWSLALLLYLHHAKWSQA"
    rows = [m2row("signal_peptide:1", "signal_peptide", mode="secreted", ref_start=1, ref_end=26, iso_start=181,
                  coverage=1.0, predicted="False", ref_seq=sp, iso_seq=sp),
            m2row("domain:VEGF#1", "ligand_core", mode="secreted", ref_start=40, ref_end=130, coverage=1.0, hmm_ratio=1.0)]
    m3 = run_m3(rows, {"G1": "ligand"})
    assert m3.loc["P1", "signal_peptide_ok"] == 1
    assert M.protein_class(m3.loc["P1"].to_dict(), "ligand")[0] == "competent"
    assert run_m3(rows, {"G1": "ligand"}, {"n_terminal_extension": False}).loc["P1", "signal_peptide_ok"] == 0
    # the initiator Met not kept (the extension runs through it): no rescue
    no_met = [dict(r) for r in rows]
    no_met[0].update(iso_seq="LNFLLSWVHWSLALLLYLHHAKWSQA")
    assert run_m3(no_met, {"G1": "ligand"}).loc["P1", "signal_peptide_ok"] == 0


def test_c12_multipass_receptor_ecd_is_binding():
    # 2-TM receptor: extracellular domain (res 30-120) + GPS motif (130-170) outside, helices 200-220 / 240-260
    seq = "M" + "A" * 299
    uni = {"features": [{"type": "Topological domain", "start": 1, "end": 199, "desc": "Extracellular"},
                        {"type": "Transmembrane", "start": 200, "end": 220},
                        {"type": "Topological domain", "start": 221, "end": 239, "desc": "Cytoplasmic"},
                        {"type": "Transmembrane", "start": 240, "end": 260},
                        {"type": "Topological domain", "start": 261, "end": 300, "desc": "Extracellular"}]}
    ecd = {"src": "Pfam", "acc": "PF00008", "ipr": "IPR000742", "ipr_name": "EGF-like",
           "loc": [[30, 120, None, {"hmm": [1, 90, 90], "sites": []}]]}
    gps = {"src": "Pfam", "acc": "PF01825", "ipr": "IPR000203", "ipr_name": "GPS",
           "loc": [[130, 170, None, {"hmm": [1, 40, 40], "sites": []}]]}

    def cats(on):
        els = M.reference_elements("G", "receptor", "membrane", seq, [ecd, gps], {"sp": True, "n_tm": 2}, uni, {},
                                   {"partner": [50, 51, 52], "source": "PDB"}, ecd_binding=on)
        return {e["element"]: e["category"] for e in els}

    c = cats(True)
    assert c["domain:IPR000742#1"] == "binding" and c["domain:IPR000203#1"] == "core"
    assert c["transmembrane:1"] == "core" and c["interface:partner"] == "binding"
    assert cats(False)["domain:IPR000742#1"] == "core"
    # ligands are not touched
    els = M.reference_elements("G", "ligand", "membrane", seq, [ecd], {"sp": True, "n_tm": 2}, uni, {}, None,
                               ecd_binding=True)
    assert {e["element"]: e["category"] for e in els}["domain:IPR000742#1"] == "core"
    # M3: the interface decides binding; a lost EGF repeat no longer breaks the 7TM core (CD97 EGF(1,2,5))
    rows = [m2row("transmembrane:1", "core", coverage=1.0), m2row("transmembrane:2", "core", coverage=1.0),
            m2row("domain:IPR000203#1", "core", coverage=1.0, hmm_ratio=1.0),
            m2row("domain:IPR000742#1", "binding", coverage=0.0, hmm_ratio=0.0),
            m2row("interface:partner", "binding", sites_total=3, sites_kept=3)]
    m3 = run_m3(rows, {"G1": "receptor"})
    assert m3.loc["P1", "binding_ok"] == 1 and m3.loc["P1", "core_ok"] == 1


def test_noncoding_peptide_genes_setting():
    assert "MT-RNR2" in M.RULES["noncoding_peptide_genes"]
    assert M.settings({"matrices": {"noncoding_peptide_genes": []}})["noncoding_peptide_genes"] == []


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("RULE CHANGE TESTS (C1-C12) PASSED")


def test_curated_isoform_locations(tmp_path=None):
    import tempfile, pathlib
    d = pathlib.Path(tempfile.mkdtemp())
    (d / M.ISOFORM_LOCATIONS).write_text("species\tgene\ttx_id_base\tlocation\tclass\tpmids\tnote\n"
                                         "mus_musculus\tH2-Bl\tENSMUST1;ENSMUST2\tintracellular\tno_signal\t1\tx\n")
    cur = M.curated_isoform_classes("mus_musculus", str(d))
    assert set(cur) == {"ENSMUST1", "ENSMUST2"} and cur["ENSMUST1"]["class"] == "no_signal"
    assert M.curated_isoform_classes("homo_sapiens", str(d)) == {}
    (d / M.ISOFORM_LOCATIONS).write_text("species\tgene\ttx_id_base\tlocation\tclass\tpmids\tnote\n"
                                         "mus_musculus\tX\tENSMUST3\tsomewhere\tnot_a_class\t1\tx\n")
    try:
        M.curated_isoform_classes("mus_musculus", str(d)); assert False
    except ValueError:
        pass


def test_split_for_is_deterministic():
    from isochat.candidates import split_for
    g = {"il6r"}
    assert split_for("homo_sapiens", "IL6R", ["competent"], g) == "dev"                 # gold gene -> dev
    assert split_for("homo_sapiens", "ABC", ["competent"], g) == "heldout"              # no dev share for competent
    a = [split_for("homo_sapiens", f"G{i}", ["trap_intracellular"], g) for i in range(400)]
    assert a == [split_for("homo_sapiens", f"G{i}", ["trap_intracellular"], g) for i in range(400)]
    assert 0.4 < a.count("dev") / 400 < 0.6                                             # p = 1/2 for trap


def test_versions_class_transitions():
    from isochat.versions import class_transitions
    old = pd.DataFrame({"tx_id": ["a", "b", "c"], "releases": ["1", "1", "1"], "gene_name": ["G", "G", "H"],
                        "tx_name": ["G-1", "G-2", "H-1"], "class": ["competent", "no_signal", "competent"],
                        "reason": ["", "x", ""]})
    new = old.copy(); new.loc[1, "class"] = "competent"; new = new[new.tx_id != "c"]
    t = class_transitions(old, new)
    assert len(t["changed"]) == 1 and t["changed"].iloc[0]["class_new"] == "competent"
    assert t["only_old"] == 1 and t["only_new"] == 0 and t["by_gene"]["G"] == 1


def test_pubmed_harvest_parsing():
    from isochat.candidates import _parse_pubmed_xml, isoform_sentences, pubmed_query
    xml = ("<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>123</PMID><Article><Journal><JournalIssue>"
           "<PubDate><Year>2010</Year></PubDate></JournalIssue></Journal><ArticleTitle>A soluble FLT1 isoform</ArticleTitle>"
           "<Abstract><AbstractText>We cloned a splice variant of FLT1. The soluble isoform binds VEGF and inhibits "
           "signalling. Expression was high.</AbstractText></Abstract></Article></MedlineCitation></PubmedArticle>"
           "</PubmedArticleSet>")
    p = _parse_pubmed_xml(xml)
    assert p[0]["pmid"] == "123" and p[0]["year"] == "2010" and "splice variant" in p[0]["abstract"]
    s = isoform_sentences("FLT1", p[0]["title"] + ". " + p[0]["abstract"])
    assert any("binds VEGF" in x for x in s) and not any(x.startswith("Expression") for x in s)
    assert '"FLT1"[tiab]' in pubmed_query("FLT1", "homo_sapiens") and "humans[mh]" in pubmed_query("FLT1", "homo_sapiens")
