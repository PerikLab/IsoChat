# Gold-standard misses — case review

Log of disagreements between the deterministic rules (`isochat/matrices.py`, CONCEPT.md §6) and
`curation/gold_standard_*.tsv`. One section per review round. Every case states a verdict:

- **(a)** the gold label, or its translation into `expected` (`GOLD_EXPECTED`), is wrong or too strong;
- **(b)** the rule is wrong in a general way (a general rule change is proposed, never a special case);
- **(c)** the DB lacks evidence (interface / domain / topology data do not describe this protein well);
- **(d)** a legitimate curated exception (curated secretion mode or curated binding residues).

**AI-assisted curation.** The literature retrieval, the quotes and the proposed rows/rule changes below were
produced with AI assistance. Nothing here has been applied to the DB. Every PMID, number and proposed change
must be checked by the authors before it enters the repository or the manuscript (disclosed in Methods).

---

## 2026-11-11: IL15-SSP, PRLR intermediate, PRLR deltaS1

State scored at the time of review (`resources/isochat_db/homo_sapiens/validation_gold_standard.tsv`,
rows with `mapped = in DB` and `structure_can_tell = True`): human **n = 76, class 0.803, weight 0.908**;
mouse **n = 11, class 1.00, weight 1.00**.

**PMID check (all gold PMIDs cited in the three rows were fetched and read):** 9405632, 8977197 (IL15 row and
its notes), 10585417 (PRLR intermediate), 12351696 (PRLR deltaS1), plus the sibling rows used for the
side-effect analysis: 11518703, 12580759 (PRLR SF1a/SF1b, delta7/11), 1324524 (EPOR-T), 19109256 (IL3RA SP2).
**No wrong or mis-attributed PMID was found.** Two PMIDs are proposed as *additions* (19696432 for IL15,
33772010 for PRLR intermediate).

---

### 1. IL15 — "IL15-SSP (short signal peptide, IL15-S21AA)", P40933-2

| | |
|---|---|
| gold | `class = trap_intracellular`, `expected = trap_intracellular`, confidence high, pmids 9405632 |
| rules | `competent` (no failed elements; signal peptide predicted, ligand core and interface intact) |
| verdict | **(a) partly + known blind spot**; no rule change recommended. Optionally **(d)** for the DB only, which would need one new column in the secretion-mode spec. |

**What the rules see.** The reference protein is the UniProt canonical P40933 (162 aa, 48-aa LSP; the SP element
is 1–46, source UniProt/TMbed). P40933-2 (135 aa) replaces residues 1–37 with `MVLGTIDLCS`; its own N-terminus
is called a signal peptide by TMbed (`sp_tmbed = True`, `sp_phobius = False`, `sp_signalp = False`; SignalP 6
also returns no SP for the canonical LSP protein). `element_ok` therefore passes `signal_peptide:1` through the
`predicted` branch, the IL-15 ligand core (IPR003443, hmm_ratio 0.984) and the 36-residue PDB interface are
fully kept (36/36), and `protein_class` returns `competent` for a `secreted` ligand.

**Literature.**
- Tagaya et al. 1997, PNAS 94:14444 (PMID **9405632**, PMC25016, doi 10.1073/pnas.94.26.14444): the 21-aa short
  signal peptide "regulates the fate of the mature protein by controlling the intracellular trafficking to
  nonendoplasmic reticulum sites", so SSP IL-15 "is not secreted, but rather is stored intracellularly,
  appearing in the nucleus and cytoplasmic components". The same behaviour was shown with SSP–GFP and SSP–IL-2
  chimeras, i.e. **the leader, not the cargo, decides** — a trafficking property that no SP predictor encodes.
- Onu et al. 1997, J Immunol 158:255 (PMID **8977197**): both natural isoforms are transcribed and translated
  but "not efficiently secreted"; replacing the IL-15 leader with a foreign one increases secretion. So the LSP
  form is also inefficient — the gold row's own note is correct.
- Bergamaschi et al. 2009, J Immunol 183:3064 (PMID **19696432**, PMC7250482, doi 10.4049/jimmunol.0900693):
  co-expression of IL-15Rα stabilises SSP IL-15, moves it to the plasma membrane and leads to secretion of
  ~70% of the produced SSP IL-15; the secreted SSP IL-15/IL-15Rα heterodimer is **bioactive in vivo** (NK and
  CD8+CD44+CD62L− expansion after hydrodynamic delivery). The SSP complex is shorter-lived than the LSP
  complex, so SSP IL-15 acts as a competitive inhibitor of LSP IL-15 for IL-15Rα in the same cell.

**Why `expected` is too strong in IsoChat's context.** CellChatDB models IL15 only as
`IL15 → (IL15RA + IL2RB/IL2RG)` — exactly the IL-15Rα-chaperoned setting in which PMID 19696432 shows the SSP
form *is* exported and active (at a lower level and with a shorter half-life). Alone it is retained
(PMID 9405632). A binary `trap_intracellular` with confidence `high` overstates this.

**Rule options considered and rejected.**
1. *Require SignalP 6 support when an isoform replaces the reference N-terminus* (i.e. drop the TMbed/Phobius-only
   SP for replaced leaders). It would fix IL15, but it is not mechanistically motivated — SignalP 6 also fails on
   the canonical LSP protein of the same gene, so the fix is luck, not signal — and it touches **207 human
   isoform × gene SP calls** whose own N-terminus replaces or truncates the reference SP without SignalP 6
   support (144 of them TMbed-only), of which 93 are currently `competent` and 2 `decoy_soluble`. Nothing in the
   literature supports flipping those. **Not recommended.**
2. *A curated exception in the two allowed tables.* Not possible as the tables stand:
   `secretion_modes_curated_*.tsv` is strictly **gene-level** (`modes.py`, `curated.get(g.upper())` updates
   `mode`, `soluble_origin`, `soluble_function`, `active_forms` only); the `splice_isoform` column is
   documentation and is never read by `modes.py` or `matrices.py`. `binding_sites_curated.tsv` only carries
   binding residues.

**Recommended action (two parts).**

*(i) Gold-standard edit (keeps the miss, states it honestly).* In `gold_standard_ligands.tsv`, keep
`class = trap_intracellular`, change `confidence` from `high` to `medium`, add the IL-15Rα result:

```
pmids       9405632;19696432
confidence  medium
notes       Evidence includes SSP-GFP/IL-2 chimeras and SSP-IL-15 itself; evidence_type here = localisation/secretion assay. Onu et al. 1997 (8977197) found both natural isoforms poorly secreted, so the LSP form is also inefficient but secretable. Alone the SSP form is retained (9405632), but co-expression of IL-15RA chaperones it to the membrane and ~70% is secreted as a bioactive IL-15/IL-15RA heterodimer (19696432) - the CellChatDB interaction is IL15 -> IL15RA+IL2RB, i.e. exactly that context; the label is therefore context-dependent.
```

*(ii) Report it as a blind spot of the rules* (Methods / Limitations): *a leader peptide that is a bona fide
hydrophobic signal sequence but routes its cargo to non-ER sites is invisible to signal-peptide predictors;
IL-15-SSP is the documented example.* No rule change.

*(iii) Optional, DB-only, needs a spec change (not applied).* If the authors want the DB (not the rules) to
carry the literature, the cleanest route inside the existing architecture is one extra, isoform-level column in
`SECRETION_MODES_SPEC.md` — `isoform_location` (`<isoform acc>=surface|secreted|intracellular`, paired with
`splice_isoform`) — fed into `build_m4` through `located_class` / `evidence_class` exactly like the UniProt
experimental isoform statements, with `evidence = curated_literature`. Note that UniProt already states
"[Isoform IL15-S21AA]: Cytoplasm. Nucleus." but **without an evidence code**, which is why
`uniprot_isoform_statements(experimental_only=True)` skips it. Proposed row for
`secretion_modes_curated_ligands.tsv` (spec column order, new column appended last):

```
IL15		ligand	secreted	soluble	none		P40933-2 (IL15-S21AA, 21-aa short signal peptide, alternative upstream exon; P40933-1 = LSP, 48-aa leader; identical mature chain)	na	9405632;8977197;19696432	The short leader of IL15-S21AA routes the identical mature IL-15 to non-ER sites, so the isoform is stored in cytoplasm and nucleus instead of being secreted (shown with SSP-GFP and SSP-IL-2 chimeras); the long-leader form is secreted, though inefficiently; co-expressed IL-15RA chaperones either form to the membrane and the secreted IL-15/IL-15RA heterodimer is bioactive, the SSP complex being less stable and acting as a competitive inhibitor of the LSP form	medium	P40933-2=intracellular
```

**Effect on other gold rows.** None — no rule change. Even with (iii), `validate_gold` and `validate_uniprot`
score `rule_class`, so the reported agreements do not move; only the M4 `class` of the two IL15-S21AA
transcript records (IL15-203/204/207) would change to `trap_intracellular`.

**Confidence.** High on the mechanism and the PMIDs; medium on which curation action to take (editorial).

---

### 2. PRLR — "intermediate PRLR", P16471-5

| | |
|---|---|
| gold | `class = competent`, `expected = competent`, confidence high, pmids 10585417 |
| rules | `decoy_membrane`, "signalling module lost, anchor and binding kept", failed `cytoplasmic_tail:1` |
| verdict | **(a)** the gold label is too strong and inconsistent with its sibling rows. **(b) is rejected: no general rule change separates this isoform from the short PRLR forms.** |

**Where Box1 sits.** UniProt P16471: SIGNAL 1–24, TOPO_DOM 25–234 extracellular, TRANSMEM 235–258, cytoplasmic
259–622, **MOTIF 267–275 = Box 1**. Box1 therefore sits 9–17 residues after the TM helix and is retained by
*every* C-terminally truncated PRLR isoform except delta7/11 (which loses the TM). In M2 the intermediate keeps
`motif:267-275` 9/9 and `transmembrane:1` fully; the reference `cytoplasmic_tail:1` (259–622, 364 aa) is kept to
isoform position 336 = **78 aa, coverage 0.214** < `tail_coverage` 0.8 → signalling module lost.

**The decisive numbers (why a Box1 / tail rule cannot work).** Rule family for type I cytokine receptors
(CONCEPT.md §6: "signalling chain needs Box1"); M3 uses cytoplasmic domains when present, else motifs/sites
*together with* the tail:

| isoform (gold class) | Box1 kept | tail kept | tail coverage |
|---|---|---|---|
| PRLR intermediate P16471-5 (**competent**) | yes 9/9 | 78 aa | 0.214 |
| PRLR SF1a P16471-4 (**decoy_membrane**) | yes 9/9 | 79 aa | 0.217 |
| PRLR SF1b P16471-6 (**decoy_membrane**) | yes 9/9 | 27 aa | 0.074 |
| CSF3R class IV D7 Q99062-4 (**decoy_membrane**) | yes 9/9 | 101 aa | 0.537 |
| EPOR-T P19235-3 (**competent**) | yes 9/9 | 32 aa | 0.136 |

- "Box1 kept ⇒ competent" would fix PRLR-I and EPOR-T (+2) and break PRLR SF1a, SF1b and CSF3R class IV (−3).
- Any tail-length / coverage threshold fails too: the intermediate (78 aa) and SF1a (79 aa) are one residue
  apart with opposite gold labels; e.g. "≥ 40 aa" gives PRLR-I right, SF1b right, SF1a wrong, EPOR-T wrong,
  CSF3R D7 wrong — a net loss.

So the rules apply one consistent criterion (the distal tail), and the inconsistency is in the gold labels.

**Literature.**
- Kline, Roehrs & Clevenger 1999, JBC 274:35461 (PMID **10585417**, doi 10.1074/jbc.274.50.35461): 573-bp
  deletion at a consensus splice site → frameshift and truncated intracytoplasmic domain; Scatchard affinity
  "comparable with the long PRLr"; Ba/F3 transfectants showed only "modest incorporation of [3H]thymidine"
  while apoptosis inhibition was equivalent to the long form; "Jak2 and Fyn were activated" by the long form,
  whereas the intermediate showed "equivalent levels of Jak2 activation but only minimal activation of Fyn".
- Grible et al. 2021, npj Breast Cancer 7:37 (PMID **33772010**, PMC7997966, doi 10.1038/s41523-021-00243-7):
  the splice event "removes 79% of the hPRLr intracellular C-terminal domain"; the lost residues include the
  phosphodegron S349 and tyrosines Y509 and Y587 "both of which have been implicated in PRL-driven canonical
  Stat5a activation", while "the subdomain necessary for Jak2 interaction, namely the conserved Box 1 region,
  however, is retained". Functionally: hPRLrI homodimers phosphorylate Jak2 but are "notably incapable of
  tyrosine-phosphorylating Stat5a" and "failed to activate" Mek1/2 and Erk1/2; hPRLrL+I heterodimers are more
  stable, still cannot induce pY-Stat5a, and transform MCF10AT cells (primary tumours plus 100% lung
  micrometastatic burden).

So the intermediate PRLR runs the proximal step only (Jak2, survival), does not run the canonical
PRL → Jak2 → Stat5 program that the CellChatDB PRL pathway stands for, and acts as a dominant modifier of the
long form. In IsoChat's class system that is `decoy_membrane` behaviour (membrane, binds, no canonical
signalling, dominant-negative on Stat5), not `competent`.

**Proposed change — edit the gold row, not the rules.** Two options; the authors choose.

*(i) Preferred (minimal, keeps the class vocabulary).* In `gold_standard_receptors.tsv`, row "intermediate PRLR":

```
class       decoy_membrane
mechanism   binds PRL with long-form affinity and activates Jak2, but the truncated tail lacks S349, Y509 and Y587: no Stat5a tyrosine phosphorylation and no Mek/Erk activation on its own, weak proliferation; heterodimers with the long form are stabilised, still fail to phosphorylate Stat5a and transform mammary epithelium
pmids       10585417;33772010
confidence  high
notes       partially competent (Jak2 and survival yes, canonical Stat5 no); relabelled from competent after 33772010 - dominant modifier of the long form rather than an independent signalling receptor
```

*(ii) Alternative (more honest about the biology, costs a spec change).* Add a `partial_signalling` class to
`GOLD_STANDARD_SPEC.md` and to `GOLD_EXPECTED` in `matrices.py`, scored like `ligand_antagonist`
(`structure_can_tell = False`, i.e. excluded from the exact-class score) or on weight only, and apply it
consistently to **PRLR intermediate** and **EPOR-T** (Nakamura et al. 1992, PMID **1324524**: EPOR-T "can
transduce a mitogenic signal" but fails to prevent programmed cell death — genuinely partial, so (i) would be
wrong for EPOR-T).

**Effect on other gold rows.**
- Option (i): PRLR intermediate becomes a hit; PRLR SF1a, SF1b, delta7/11 unchanged (already correct);
  EPOR-T stays a miss. Human **class 0.803 → 0.816 (61→62 / 76), weight 0.908 → 0.921**.
- Option (ii) applied to PRLR-I and EPOR-T: both leave the scored set, **n 76 → 74, class 61/74 = 0.824,
  weight 0.919**.
- No rule change in either case, so mouse and the UniProt validation are untouched.

**Related row to revisit (not reviewed here).** CSF3R "class IV G-CSFR (D7)" is labelled `decoy_membrane` while
truncated G-CSFR forms are usually described as proliferation-competent/maturation-defective. The gold standard
currently treats partial-signalling truncations inconsistently (EPOR-T, PRLR-I = competent; PRLR SF1a/SF1b,
CSF3R D7 = decoy_membrane); whichever option is chosen above should be applied across this family.

**Confidence.** High that the rules should not change (the 78 vs 79 aa argument is decisive);
medium-high on relabelling PRLR-I; the (i)/(ii) choice is editorial.

---

### 3. PRLR — "deltaS1 PRLR", P16471-2

| | |
|---|---|
| gold | `class = competent`, `expected = competent`, confidence high, pmids 12351696 |
| rules | `no_signal`, "binding lost (interface)", failed `interface:partner` |
| verdict | **(c) + (b)**: the interface evidence is right about what is lost, but the rule turns a graded affinity loss into a binary one. A general rule change is proposed. |

**What the rules see.** P16471-2 deletes aa 24–124 (UniProt VSP_001720) = the S1 (D1) fibronectin-III module of
the ECD. The gene's binding rests on a PDB-derived partner interface (`binding_basis = interface`): 27 residues
spanning 41–212. The isoform keeps **11/27 = 0.407** < `interface_kept` 0.9 → binding lost → `no_signal`
(for a receptor, binding is checked before the signal peptide and the anchor). The S2 module
(IPR003961, 127–229) is **intact** (coverage 1.0, hmm_ratio 1.0); S1 (IPR015152, 25–120) is gone. The existing
rescue in `build_m3` ("interface kept also when the residues differ but the domain carrying it is the same
model, fully matched", `if len(d) and d["hmm_ok"].all()`) does not fire, because it requires *all* overlapping
binding domains to be intact and S1 is not.

**Literature — the paper itself does the same structural count.** Kline, Rycyzyn & Clevenger 2002,
Mol Endocrinol 16:2310 (PMID **12351696**, doi 10.1210/me.2001-0033):
- the deletion is bp 71–373, "which code for the S1 motif of the extracellular domain";
- the isoform is "expressed at the protein level on the cell surface with a molecular mass of approximately
  70 kDa" and binds 125I-hPRL;
- affinity: SPR Kd site I **1265 nM** vs 13.4 nM for the long ECD (94-fold), site II 5000 nM vs 157.6 nM
  (30-fold); Scatchard on transfected CHO cells **Kd 8.02 nM vs 1.4 nM** (~6-fold) — "capable of binding
  ligand, but at a lower affinity than the long PRLr";
- signalling: "The ΔS1 PRLr was capable of activating Jak2 … with maximal activation occurring about 15 min"
  (vs 7.5 min for the long form); also responds to bPRL, hGH and hPL; no self-antagonism at high ligand;
- **and, mapping onto the hGH–hPRLr structure**: with S1 gone "only the L5 and L6 loops would be available …
  This is effectively nine of 24 residues (38%) present in the long PRLr, as well as three of eight of 8 (38%)
  of the hydrogen bonds", concluding "it is therefore possible that enough contact points may exist to generate
  the interaction of hPRL with the ΔS1 PRLr that occurs with reduced affinity."

That independent count (38%) matches IsoChat's 11/27 = 41% almost exactly. The DB is not wrong about the
interface; the **binary threshold** is what misreads a ~6-fold (cell-based) affinity loss as "no binding".

*Caveats to record:* only Jak2 was assayed (no STAT5 / β-casein readout), and Kd ≈ 8 nM is above resting serum
PRL, so "competent" is best read as "competent at elevated ligand" — the paper says as much
("may contribute to effects observed with PRL during states of higher serum concentration").

**Proposed general rule change** (`isochat/matrices.py`, `build_m3`, the interface-rescue block, currently
lines ~1045–1052; plus one new entry in `THRESHOLDS`). **Modular-ectodomain rule:** a PDB contact map is the sum
of contributions of several structural modules; deleting a whole module lowers affinity, whereas losing
residues *inside* a module means the fold itself is broken. Therefore:

> An `interface` element that fails the `interface_kept` test is nevertheless counted as kept when
> (1) at least one reference `binding` / `ligand_core` **domain overlapping it is intact in this protein**
> (`coverage >= domain_coverage` **and** `hmm_ratio >= hmm_ratio`), and
> (2) the protein retains at least `interface_module` of the interface residues (**proposed 0.25**).
> Reason / element name: `"<n> residues; PDB; partial interface on an intact binding module (reduced affinity)"`.

Sketch (keeping the existing "alternative exon" branch untouched):

```python
THRESHOLDS = {..., "interface_module": 0.25}
...
dom = dom.assign(..., hmm_ok=..., cov_ok=(num("coverage")[dom.index] >= th["domain_coverage"]))
for idx in m2.index[(m2["element_type"] == "interface") & ~m2["ok"]]:
    ...
    if len(d) and d["hmm_ok"].all():                       # unchanged: same models, alternative exon
        ...
    elif (d["hmm_ok"] & d["cov_ok"]).any() and kept >= th["interface_module"] * total:
        m2.loc[idx, "ok"] = True
        m2.loc[idx, "name"] = f"{r['name']}; partial interface on an intact binding module (reduced affinity)"
```

**Effect on the gold rows** (checked row by row against M2; human scored set n = 76):

| gold row | interface kept | overlapping binding domains | new call | gold | change |
|---|---|---|---|---|---|
| PRLR deltaS1 | 11/27 (0.41) | IPR015152 lost, **IPR003961 1.0/1.0** | competent | competent | **fixed** |
| IL3RA SP2 (PMID 19109256) | 17/28 (0.61) | IPR040907 lost, **IPR015321 1.0/1.0** | competent | competent | **fixed** |
| FGFR3-deltaTM | 36/48 (0.75) | **IPR013098 1.0/1.0**, PF13927 0.55 | decoy_soluble | decoy_soluble | **fixed** |
| TSLP sfTSLP | 16/34 (0.47) | only IPR029189, 0.456 (not intact) | no_signal | no_signal | unchanged (still correct) |
| GH1 17.5K-hGH | 41/57 (0.72) | IPR001400 0.807/0.779 (not intact) | no_signal | trap_intracellular | unchanged (still a miss, different cause) |
| GHSR GHS-R1b | 21/38 (0.55) | none overlapping; multipass core lost | no_signal | decoy_membrane | unchanged (still a miss) |
| HGF/NK1 | 22/65 (0.34) | **IPR003609 1.0/1.0, IPR000001#1 1.0/1.0** | competent | `ligand_antagonist` → not structurally decidable, unscored | consistent with NK1 being a partial MET agonist |

Human: **class 0.803 → 0.842 (61→64 / 76), weight 0.908 → 0.934 (69→71 / 76)**. Mouse gold set has **no**
interface-failed rows → unchanged (n = 11, 1.00 / 1.00). The independent UniProt-location validation is
unaffected, because `predicted_location` does not use the binding category.

**DB-wide side effects (must be re-measured after a rebuild of M3/M4).** Counting proteins that satisfy the new
condition in the current matrices: human **443** gene × protein rows, of which **161 are currently
`rule_class = no_signal`** across **67 genes** (LRP8 23, IL17RB 9, GAS6 7, IL3RA 6, EGFR 6, PLAUR 5, HGF 5,
HLA-A 4, FGFR2 4, RET/IL7R/IL6ST/CSF3R/IL1RL1/IL1R1/CD74/NRP1/CSF2RA 3 each, …) = **5.1% of the 3,138 human
no_signal gene × protein rows**; mouse **146** rows, of which **37 no_signal** across **27 genes**. Those
proteins would move to `competent` / `decoy_soluble` / `decoy_membrane` depending on their topology, i.e. the
headline Δ_bio would shrink slightly and Δ_decoy grow. This is the one change here that materially touches the
DB and needs the authors' sign-off.

**Simpler alternative considered and rejected.** Lowering `interface_kept` from 0.9 to ~0.4 fixes the same three
gold rows, but it is a pure threshold fit on a development set, has no structural rationale, and costs TSLP
sfTSLP at class level (0.471 kept → `trap_intracellular` instead of `no_signal`; weight unchanged). The existing
`threshold_sensitivity` grid already spans `interface_kept` 0.5–0.9 and found the fixed value as good as any,
which is an argument for changing the *rule*, not the *number*.

**Confidence.** High that the rule should change (the primary paper's own structural count, 38%, agrees with
IsoChat's 41%, and the same pattern explains IL3RA SP2, FGFR3-deltaTM and HGF/NK1); medium on the exact form —
the `interface_module` value (0.25) and the "at least one intact module" criterion need the authors' review and
a full rebuild with both validations rerun.

---

**Summary of this round**

| case | verdict | proposed change | gold effect (human) |
|---|---|---|---|
| IL15-SSP | (a) + blind spot | gold row: confidence high → medium, add PMID 19696432; report as a limitation; optional isoform-level secretion-mode column (DB only) | none (0.803 / 0.908 unchanged) |
| PRLR intermediate | (a) | gold row: `competent` → `decoy_membrane` (+ PMID 33772010), or a new `partial_signalling` class applied to PRLR-I and EPOR-T | 0.816 / 0.921 (option i) or 0.824 / 0.919 on n = 74 (option ii) |
| PRLR deltaS1 | (c) + (b) | `build_m3`: interface kept when an overlapping binding domain is intact and ≥ `interface_module` (0.25) of the residues remain | 0.842 / 0.934; also fixes IL3RA SP2 and FGFR3-deltaTM |

Combining the PRLR-intermediate edit (option i) with the interface rule change would give **class 0.855,
weight 0.947** on the human set of 76 — to be confirmed by a rebuild, not by this arithmetic.

---

## 2026-11-11 (round 2): EPOR-T, RANK-e5a, CRH-R1d

State scored: unchanged since round 1 (no rebuild in between): human **n = 76, class 61/76 = 0.803, weight
69/76 = 0.908**; mouse **n = 11, 1.00 / 1.00**. The baseline was reproduced in memory from the current
`m2_elements.tsv.gz` (`build_m3(..., write=False)` + `protein_class`; identical `failed_elements` for all 13,536 human
M3 rows). Rule variants below were evaluated the same way, **nothing was written to the DB**. DB-wide counts are
gene × protein rows of the *coding universe*: (gene, protein) pairs carried by complete-CDS coding transcripts in
`m4_classes.tsv.gz` (rule class not `non_coding` / `unresolved`): human **9,458** rows (competent 5,300, no_signal
3,222, decoy_membrane 427, decoy_soluble 416, trap_intracellular 93), mouse **6,106**. (Round 1 quoted 3,138 human
no_signal rows; the denominator here is stated explicitly instead.)

**PMID check.** Gold PMIDs: 1324524 (EPOR-T; abstract read, full text not accessible), 23664977 (RANK-e5a; abstract
read, full text paywalled / TDM-blocked), 10598591 (CRH-R1d; full text read, OUP). All three describe the stated
isoform and the stated experiment. **No wrong or mis-attributed PMID** — but the functional claim of 1324524 appears
to be superseded by the same group (see EPOR-T). Additional primary papers fetched and used: 8160019 (Science 1994
letter; metadata only, text not retrievable), 8573132, 18772229, 19006179, 20083850, 20702571, 15860547, 15947423
(abstracts). UniProt flat files P19235, Q9Y6Q6 (entry versions of 2026-11-04) were read for isoform sequences and
curator statements.

---

### 4. EPOR — "EPOR-T (truncated)", P19235-3 (EPOR-208, ENST00000592375)

| | |
|---|---|
| gold | `class = competent`, `expected = competent`, confidence medium, pmids 1324524 |
| rules | `decoy_membrane`, "signalling module lost, anchor and binding kept"; failed `pirsr_site` Y368, Y426, Y454, Y456, Y485, `motif:452-457` (ITIM), `cytoplasmic_tail:1` |
| verdict | **(a)**: the gold label rests on the 1992 abstract, whose mitogenic claim the same authors appear to have revised; the rules' `decoy_membrane` matches the later description. **(b) rejected** (no general rule separates EPOR-T from the decoy_membrane truncations, round 1). Must be confirmed from the full texts before the edit. |

**What the rules see.** P19235-3 = residues 1–305 of P19235 + 23 novel residues (`VGGLVVPSVPGLPCFLQPNCRPL`,
UniProt VSP_009510/VSP_009511), 328 aa. Kept: signal peptide, the whole ectodomain (IPR015152 and FN3 IPR003961
1.0 / 1.0, WSXWS 233–237, SITE F117), the PDB interface **26/26**, TM 251–273, **Box 1 282–290 (9/9)**. EPOR has no
cytoplasmic domain, so the signalling module is the motifs / sites plus the tail: the tail 274–508 is kept to 305
(**32/235 = 0.136** < `tail_coverage` 0.8), the ITIM 0/6 and all five PIRSR sites are lost. In fact the protein keeps
**no cytoplasmic tyrosine at all**: the reference has nine (309, 368, 426, 454, 456, 468, 485, 489, 504; UniProt
annotates eight as phosphotyrosines by JAK2), and the 23 novel residues contain none.

**Literature.**
- Nakamura, Komatsu & Nakauchi 1992, Science 257:1138 (PMID **1324524**, doi 10.1126/science.257.5073.1138), abstract:
  EPOR-T, truncated by alternative splicing, is the most prevalent EPOR form in early erythroid progenitors; "EPOR-T
  can transduce a mitogenic signal. However, cells transfected with EPOR-T are more prone to programmed cell death
  than those expressing EPOR-F." This is what the gold row encodes.
- Nakamura & Nakauchi 1994, Science 264:588–589, "A truncated erythropoietin receptor and cell death: a reanalysis"
  (PMID **8160019**, doi 10.1126/science.8160019; Letter, no abstract; text **not** retrieved).
- Nakamura, Tokumoto & Nakauchi 1996, BBRC 218:205 (PMID **8573132**, doi 10.1006/bbrc.1996.0036), abstract: "We
  reported previously that erythroid progenitor cells express both a full-length and a truncated form of EPOR (EPOR-F
  and EPOR-Tph). **EPOR-Tph cannot transmit growth signals and acts as a dominant negative regulator against
  EPOR-F-mediated signals for cell survival and growth.**" Co-expressed in EPOR-F Ba/F3 cells it inhibits survival and
  growth but does not inhibit (rather up-regulates) β-globin induction.
- UniProt P19235, curated function: "[Isoform EPOR-T]: Acts as a dominant-negative receptor of EPOR-mediated
  signaling" (ECO:0000269, PubMed 1324524) — so the UniProt curators, who had the 1992 full text, read it as
  dominant-negative, not as competent.

*Inference to be checked by the authors:* "EPOR-Tph" ("physiological" truncated form) is presumably the progenitor
splice form re-examined in the 1994 reanalysis, i.e. P19235-3; the full texts of 8160019 and 8573132 must confirm
(i) that EPOR-Tph has the P19235-3 sequence and (ii) that the 1992 mitogenic result was revised. If both hold, the
gold label is out of date, not the rule.

**Proposed change — gold row only** (`gold_standard_receptors.tsv`, row "EPOR-T (truncated)"), conditional on that check:

```
class          decoy_membrane
mechanism      binds EPO (ectodomain, TM and Box1 kept) but the cytoplasmic region ends at aa 305 + 23 novel aa and carries none of the JAK2-phosphorylated tyrosines; the progenitor-expressed truncated form does not transmit growth signals and is dominant-negative on EPOR-F-mediated survival and growth, while it does not inhibit beta-globin induction
evidence_type  signalling_assay
pmids          1324524;8160019;8573132
confidence     medium
notes          1324524 (1992) reported a mitogenic signal; the same group's reanalysis (8160019) and 8573132 describe the truncated form (EPOR-Tph) as non-mitogenic and dominant-negative; UniProt annotates isoform EPOR-T as dominant-negative. Relabelled from competent after checking that EPOR-Tph = P19235-3.
```

If the check fails (EPOR-T is genuinely mitogenic), the row stays `competent` and EPOR-T remains the case for the
pending `partial_signalling` class.

**Bearing on the pending proposals.** Round 1 argued that option (i) (relabel to `decoy_membrane`) "would be wrong
for EPOR-T". If the later papers are confirmed, that argument disappears: option (i) can then be applied uniformly to
the whole Box1-retaining truncation family (PRLR-I, PRLR SF1a, SF1b, CSF3R class IV D7, EPOR-T), and
`partial_signalling` would be needed, if at all, for PRLR-I alone. The round-1 tail table still stands: any tail
criterion that calls EPOR-T (32 aa) competent must also call PRLR-I (78 aa), SF1a (79 aa) and CSF3R D7 (101 aa)
competent.

**Effect.** Gold only: EPOR-T becomes a hit, human class 61 → 62 / 76, weight 69 → 70 / 76. No rule change: mouse,
UniProt validation and DB counts untouched.

**Confidence.** Medium. High that no rule should change; medium on the relabel, because it rests on the 1996
abstract and a UniProt statement while the 1994 letter could not be read.

---

### 5. TNFRSF11A — "RANK-e5a", Q9Y6Q6-6 (TNFRSF11A-206, ENST00000903842)

| | |
|---|---|
| gold | `class = loss_of_function` → `expected = no_signal`, confidence medium, pmids 23664977; the row's own note: "partial loss (reduced, not abolished)" |
| rules | `competent` (no failed element) |
| verdict | **(a)**: `loss_of_function` ("cannot bind partner / no activity", GOLD_STANDARD_SPEC) contradicts the paper and the row's own note. **(b) rejected**: the rules that would yield `no_signal` (domain-integrity on top of the interface, or a general in-frame-indel rule) would be right only by accident here and are contradicted elsewhere. |

**What differs.** UniProt VSP_054179: residues **143–157 `LQLNKDTVCKPCLAG` → `C`** (616 → 602 aa; net −14; the paper
counts 13 aa because the 42-nt deletion is not codon-aligned and creates a junction codon). UniProt repeats: TNFR-Cys 3
= 114–151, TNFR-Cys 4 = 154–194, so the deletion takes the C-terminal end of CRD3 and the start of CRD4 and removes
the cysteines of disulfides **133–151** and **154–169** (one Cys is restored at the junction). UniProt also states,
with experimental evidence from 23664977, that isoform RANK-e5a is at the **cell membrane** (single-pass type I).

**What the rules check.** Binding rests on the PDB interface (mouse-ortholog structure, 70% identity): 25 residues
between 49 and 129, all kept (25/25); the deletion starts 14 residues C-terminal of the last contact. Signal
peptide, TM (isoform 198–220), cytoplasmic tail (382/382) and the IVVY motif are intact → `competent`. In M2 the
RANK_CRD_2 domain (IPR041648, 33–195) keeps 148/163 = **0.908** (hmm_ratio 1.0, 17/17 sites) and the PIRSR disulfide
set keeps **10/12** (C151, C154 lost) — the latter fails, but binding-category elements other than the interface are
not used when an interface is known (`build_m3`, "interface decides").

**Literature.** Sirinian et al. 2013, Gene 525:124 (PMID **23664977**, doi 10.1016/j.gene.2013.04.075), abstract:
the variant is detected at the protein level (western blot, immunofluorescence); an ELISA shows "a reduced affinity
of RANK-e5a to bind RANKL"; on RANKL stimulation "its capability to activate NF-κB is reduced compared to the wild
type". UniProt (ECO:0000305): "Reduced ability to bind RANKL and to activate NF-kappaB". The magnitudes could not be
checked (no full-text access).

**Why `loss_of_function` is wrong here.** The spec's `competent` explicitly covers isoforms that "may differ in
affinity", and the gold set already labels **PRLR deltaS1** (6- to 94-fold lower affinity) `competent`. A membrane
receptor that binds RANKL with reduced affinity and activates NF-κB, less well, is `competent` by the same standard.

**Rules considered and rejected.**
1. *Binding-domain integrity on top of the interface* (an overlapping binding domain / PIRSR set that fails makes
   binding fail even when the interface is kept). It turns RANK-e5a into `no_signal`, i.e. the opposite of what the
   ELISA shows. It touches **204 coding rows in 92 genes** (132 currently competent) and runs against the round-1
   modular-ectodomain proposal, which rescues interface losses when the binding module is intact.
2. *General in-frame-indel rule* (see case 6, variants D1–D10): it does not even reach RANK-e5a, because the CRD
   domain is a binding element and the interface decides.

**Proposed change — gold row** (`gold_standard_receptors.tsv`, row "RANK-e5a"):

```
exon_structure  shorter exon 5 (exon 5a, 42-nt in-frame deletion): aa 143-157 LQLNKDTVCKPCLAG -> C (net -14 aa) at the CRD3/CRD4 junction
class           competent
mechanism       membrane RANK variant that still binds RANKL, with reduced affinity (ELISA), and activates NF-kB on RANKL stimulation, less than RANK-1
pmids           23664977
confidence      medium
notes           reduced, not abolished: does not meet loss_of_function (cannot bind / no activity); same standard as PRLR deltaS1 (reduced affinity, competent). Magnitudes of the binding and NF-kB reductions not checked (full text not accessed) - if NF-kB activation is near background, revisit (partial_signalling, pending)
```

**Effect.** Human class 61 → 62 / 76, weight 69 → 70 / 76 (gold only; no rule, DB, mouse or UniProt-validation effect).

**Bearing on the pending proposals.** It is a graded-affinity case like PRLR deltaS1, but here the interface is
fully kept, so the interface-module rule does not touch it. It is *not* a pathway-selective loss, so it is not a
natural `partial_signalling` member unless the full text shows near-background NF-κB activation.

**Confidence.** High that `loss_of_function` → `no_signal` is too strong; medium on `competent` vs a partial label
(magnitudes unknown).

---

### 6. CRHR1 — "CRH-R1d", P34998-4 (UniProt name CRF-R4; CRHR1-207/208, ENST00000577353)

| | |
|---|---|
| gold | `class = loss_of_function` → `expected = no_signal`, confidence medium, pmids 10598591 |
| rules | `competent` (no failed element) |
| verdict | **(b)**: the TM-helix test accepts a helix shortened by an in-frame deletion because a predictor still calls a (15-residue) helix there. A general, threshold-free change is proposed. Gold label correct; PMIDs to add. |

**What differs.** The DB reference is the UniProt canonical (displayed isoform CRF-R2 = CRH-R1α, 415 aa). P34998-4
(401 aa) lacks **G356–E369** (`GFFVSVFYCFLNSE`; exon 12 in 10598591, exon 13 in 18772229), exactly as in the
paper. UniProt TM7 = 343–365, so the deletion removes the **C-terminal 10 of the 23 TM7 residues** plus 4
juxtamembrane residues; the paper: "a seventh TMD shorter by two thirds".

**Does the rule see 7TM intact? Yes, by three independent checks:**
1. `transmembrane:7` keeps 13/23 residues (coverage **0.565** < `tm_coverage` 0.9) but passes through the
   `predicted` branch of `element_ok`: TMbed calls a helix at isoform 342–356 (**15 residues**; Phobius 343–360, 18)
   that overlaps the kept residues. The branch only asks for an overlapping predicted helix, never for its length; so all 7 helices count as
   kept (`n_tm_kept` 7/7) and the `core` category holds.
2. The GPCR_2-like 7TM domain (IPR017981, 116–380) keeps 251/265 = **0.947** ≥ `domain_coverage` (hmm_ratio 0.984,
   27/27 sites): a 14-aa deletion is < 10% of a 265-residue model.
3. The PDB interface (51 residues, 50–352) ends 3 residues before the deletion: 51/51 kept.

**Literature.**
- Grammatopoulos et al. 1999, Mol Endocrinol 13:2189 (PMID **10598591**, doi 10.1210/mend.13.12.0391), full text: in
  stable HEK293 lines CRH binding is unchanged (Kd 1.6–2.15 vs 0.9–1.45 nM; EC50 10 nM for both); maximal cAMP 6–19-fold
  over basal vs 80–120-fold for R1α, ED50 27–38 vs 3.7–5 nM; **no IP3** response; Gαs and Gαo only weakly activated,
  no Gαq / Gαi; co-expression did not reduce R1α cAMP or IP3 responses (not dominant-negative in HEK293). The
  authors propose that the deletion pulls the proximal C-tail into the bilayer or leaves TM7 unable to anchor.
- Markovic et al. 2008, Mol Endocrinol 22:2505 (PMID **18772229**, doi 10.1210/me.2008-0177): R1d is "primarily
  retained in the cytoplasm"; in the membrane-expressed fraction the **C terminus is extracellular**, i.e. the
  residual TM7 no longer spans the bilayer; deleting G356–F358 alone mislocalises R1α.
- Zmijewski & Slominski 2009, J Cell Physiol 218:593 (PMID **19006179**, doi 10.1002/jcp.21632): CRF1d intracellular,
  no CRE activation; co-expression retains CRF1α intracellularly. Same in AtT-20 cells (PMID **20083850**, J Physiol
  Pharmacol 60 Suppl 4:39).
- The same mechanism in the same receptor family: rabbit CTRΔe13 lacks the 14 TM7 residues encoded by exon 13; "the
  residual seventh TMD … fails to partition into the lipid bilayer, resulting in an extracellular C terminus", poor
  surface expression, no Ca²⁺ / Erk signalling (Seck et al. 2005, PMID **15860547**, doi 10.1210/me.2004-0472).
- The CRH-R1β/d hybrid (R1β + the same deletion; Karteris et al. 2010, PMID **20702571**): mainly intracellular, binds
  CRH, does not stimulate adenylyl cyclase. It is in the DB as CRHR1-201 (430 aa, rules: `competent`).

So the gold label `no_signal` is right, and the rule misses it because **a shortened helix still gets a helix call**.

**Proposed general change — TM-helix rule (in-frame deletion inside a helix)** (`isochat/matrices.py`).
A partially kept TM helix may be rescued by a predicted helix only when the protein has a segment of about the
helix's length in its place (a *replacement*, e.g. an alternative TM exon), not when the helix is *shortened* by an
in-frame deletion:

```python
# preserve(), transmembrane branch: protein residues between the shared residues that flank the reference helix
lo, hi = pm.window(a, b)
out["iso_window"] = hi - lo - 1                    # + "iso_window" in M2_COLS -> needs the M2 rebuild
# element_ok(): the predicted-helix rescue requires a same-length segment
n_ref = pd.to_numeric(m2["ref_end"], errors="coerce") - pd.to_numeric(m2["ref_start"], errors="coerce") + 1
win = pd.to_numeric(m2["iso_window"], errors="coerce")
(et == "transmembrane", (cov >= th["tm_coverage"]) | (pred & (win >= th["tm_coverage"] * n_ref))),
```

No new number: it reuses `tm_coverage`. Whether that value is right for the window is for the authors to decide.
It uses sequence lengths only, so it does not depend on which predictor called the helix.

**Effect on the gold rows.** Only CRH-R1d changes (→ `no_signal`, "core / binding / membrane helices lost"): human
**class 61 → 62 / 76 (0.816), weight 69 → 70 / 76 (0.921)**. Mouse unchanged (11/11). The UniProt-location
validation does not change: the only affected protein with an experimental UniProt location is NPSR1 isoform 5
(Q6W5P4-5, "intracellular", PMID 15947423). It moves to `no_signal` (consistent with its retention), but
`predicted_location` still says "surface" because any kept helix anchors a multi-pass protein.

**DB-wide side effects (in-memory estimate; re-measure after the rebuild).** Human **33** coding gene × protein rows in
**21** genes (0.35% of 9,458); no reference protein changes:
- competent → no_signal **20** (multi-pass): PTH1R 4 (two lacking the 14-aa TM7 segment `GFFVAIIYCFCNGE`, two a
  16-aa TM5 segment), CD47 4 (12-aa deletion 262–273 across the TM4–TM5 loop and the start of TM5; TMbed then
  predicts one 46-residue "helix"), VIPR1 3 (one lacking the 14-aa TM7 segment `GFVVAILYCFLNGE`, one TM5, one TM2),
  CRHR1 2 (R1d and the R1β/d hybrid), HRH3 Q9Y5N1-4, NPSR1 Q6W5P4-5, VIPR2, GCGR, CCKBR, NMUR2, PORCN;
- competent → decoy_soluble **8** (single-pass, partial TM with a short predicted helix): CDH1, CDH3 ×2, FGFR1, LIFR,
  ACVR1C, IGSF11, CTLA4 (7/25 residues kept, 6-residue predicted "helix");
- competent → trap_intracellular **1** (TENM2, type II); decoy_membrane → decoy_soluble **4** (IL20RA, AMHR2 ×3 with
  1/24 residues kept and a 5-residue predicted "helix").

The mouse figure is **16** rows in 16 genes (Vipr2, Sctr, Adgrg6, Grik2, Ptch2, Fgfr4, Itgb1, Cdh2, Ifnar1, Sdc1, Tie1,
…). Borderline cases near the reused value: CD47 ×4 (window 18/22 = 0.82), TENM2 (21/25 = 0.84), NMUR2 (18/23 = 0.78).
Five class-B1 hits (PTH1R ×2, VIPR1, CRHR1 ×2) lack the homologous 14-aa TM7 segment (`GF[FV]V…YCF.N[GS]E`), i.e.
the conserved TM7 exon deletion that 10598591 and 15860547 describe for CRHR1 and CALCR. The current rule also accepts 5–6-residue "helices" (AMHR2, CTLA4), which no
membrane-spanning segment can be.

**Alternatives considered.**
- *Drop the predicted-helix rescue entirely* (coverage only): 40 human rows. The 7 extra rows are decoy_membrane →
  decoy_soluble in FAS, EDA2R, CDH11, LRP8 ×3 and IL10RB, i.e. alternative sequences that *replace* the helix — exactly
  what the rescue exists for. Not recommended.
- *General "in-frame indel inside a required element" rule* (any TM helix or required-category domain with a net
  in-frame deletion / insertion ≥ k residues fails): human **970 / 677 / 524** coding rows (341 / 280 / 243 genes) for
  k = 1 / 5 / 10, mouse **718 / 429 / 313**. It fixes CRH-R1d too, but **breaks mouse Drd2 D2S** (gold `competent` →
  `no_signal`; mouse class and weight 1.00 → 0.909) at every k. The reason: the 29-aa ICL3 deletion lies inside the single
  7TM Pfam/InterPro model (IPR000276, 35–442, coverage 0.929). A domain model spans loops and helices, so it cannot
  place an indel in a structural unit; the TM helix is the unit where a short in-frame deletion is decisive (it must
  span the bilayer). It also never reaches RANK-e5a (interface decides). **Rejected.**

**Gold row edit (class unchanged, evidence added)** — `gold_standard_receptors.tsv`, row "CRH-R1d":

```
exon_structure  in-frame skip of the 42-nt exon (exon 12 in 10598591, exon 13 in 18772229): G356-E369 missing, removing the C-terminal 10 residues of TM7 and 4 juxtamembrane residues
mechanism       binds CRH with normal affinity, but cAMP potency ~10-fold lower with ~10% of the maximal response, no IP3, only weak Gs/Go activation; mostly retained intracellularly and the membrane-expressed fraction has an extracellular C terminus (TM7 no longer spans the bilayer)
pmids           10598591;18772229;19006179;20083850
confidence      high
notes           not dominant-negative for R1alpha cAMP/IP3 in HEK293 (10598591), but co-expression retains CRF1alpha intracellularly in keratinocytes (19006179) and AtT-20 cells (20083850); same TM7 exon deletion as rabbit CTRdelta-e13, a six-TM receptor (15860547)
```

(`confidence` high: the isoform itself was expressed and tested functionally by three groups.)

**Bearing on the pending proposals.** Independent of both: CRH-R1d keeps its whole interface, so the interface-module
rule does not touch it. It is not `partial_signalling` either: its signalling is mostly lost and it is retained
intracellularly. The TM-helix rule acts on `transmembrane` elements only and does not interact with the interface
rule.

**Confidence.** High that the rule should change (two receptors, three groups, the same topology defect); medium on
the exact form (whether to reuse `tm_coverage` for the window) — authors' decision, and the counts must be
re-measured after the M2 rebuild.

---

**Summary of this round**

| case | verdict | proposed change | gold effect (human, alone) | DB effect |
|---|---|---|---|---|
| EPOR-T | (a), conditional | gold row: `competent` → `decoy_membrane`, add PMIDs 8160019, 8573132, after confirming from the full texts that the 1992 mitogenic result was revised for P19235-3; otherwise keep + `partial_signalling` | 0.816 / 0.921 | none |
| RANK-e5a | (a) | gold row: `loss_of_function` → `competent` (reduced affinity, as PRLR deltaS1); exon_structure made exact | 0.816 / 0.921 | none |
| CRH-R1d | (b) | `element_ok`: the predicted-helix rescue of a partial TM helix requires a same-length segment between the flanking shared residues (new M2 column `iso_window`, reuses `tm_coverage`); gold row: add PMIDs 18772229, 19006179, 20083850, confidence → high | 0.816 / 0.921 | human 33 rows / 21 genes, mouse 16 / 16; no gold row broken |

All three together: human **class 64/76 = 0.842, weight 72/76 = 0.947**. With the round-1 proposals (interface-module
rule; PRLR-I option i): **class 68/76 = 0.895, weight 75/76 = 0.987** (only IL15-SSP stays a weight miss); without the
EPOR-T relabel 67/76 = 0.882 and 74/76 = 0.974. Mouse stays 1.00 / 1.00. This is arithmetic on disjoint rows and must be
confirmed by the final rebuild.

**Running list of the 15 human class disagreements** (`validation_gold_standard.tsv`, current build)

| status | isoforms |
|---|---|
| reviewed (6) | IL15-SSP, PRLR intermediate, PRLR deltaS1 (round 1); EPOR-T, RANK-e5a, CRH-R1d (round 2) |
| not reviewed, but explained by a pending proposal (2) | FGFR3-deltaTM, IL3RA SP2: interface-module rule (round 1). Still to be read individually. |
| not reviewed, not explained (7) | GH1 17.5K-hGH, CLEC2D isoform 2, CLEC2D isoform 4, NRP2 s9NRP2, FAS FasDel2, RANK-c (delta7,8,9), GHSR1b |

**Unreviewed: 9 of 15** (7 without any pending explanation). None of the rule variants evaluated in this round
changes any of those 9 rows.

*AI-assisted curation:* the literature retrieval, quotes, sequence comparisons, counts and proposed edits in this round
were produced with AI assistance and have not been applied. The authors must check every PMID, quote and number
before anything enters the repository or the manuscript. This applies especially to the EPOR-T relabel, which depends
on two texts that could not be read here (8160019, and the full text of 8573132).

---

## 2026-11-11 (round 3): GH1 17.5K, CLEC2D isoforms 2 and 4

State scored: unchanged (no rebuild since round 1): human **n = 76, class 61/76 = 0.803, weight 69/76 = 0.908**; mouse
**n = 11, 1.00 / 1.00**. The baseline was again reproduced in memory from `m2_elements.tsv.gz` (`build_m3(..., write=False)`:
identical `failed_elements` for all 13,536 human M3 rows; `protein_class` identical to the M4 `rule_class` for all 9,458
human coding-universe rows, as defined in round 2; mouse 6,106). All variants below were evaluated that way. **Nothing was
written to the DB.**

All three rows already agree **at the weight level** (`agree_weight = True`): `trap_intracellular` and `no_signal` both
weigh 0. They are class-level disagreements only.

**PMID check.** Gold PMIDs: 10698162 (GH1; abstract read, not in PMC), 12720086 (GH1; abstract read), 20843815 (CLEC2D;
full text read, PMC2975243). All three describe the stated isoforms and support the stated claims. **No wrong or
mis-attributed PMID.** One gap: neither GH1 abstract says outright that 17.5K is not secreted; the secretion and
retention data are in 10372722, 11707520 and 16491012, which are proposed as additions. Other primary papers fetched
and used: 10372722, 11707520, 12538635, 16491012 and 17038549 (abstracts); 21572041 (full text, PMC3129164); 36028489
(full text, PMC9418145). UniProt data for P01241 and Q9UHP7 are taken from the repo cache (`uniprot.jsonl`).

---

### 7. GH1 — "17.5K-hGH (del32-71, exon 3 skipped)", P01241-5 (GH1-203)

| | |
|---|---|
| gold | `class = trap_intracellular`, `expected = trap_intracellular`, confidence high, pmids 10698162;12720086 |
| rules | `no_signal`, "ligand core lost (interface)", failed `interface:partner` |
| verdict | **(a), definitional.** The facts in the gold row are right. But the gold class records *where the protein ends up*, while the rule class records *why it cannot signal*, and the rules' call is the more accurate structural one. **(b) rejected**: no ordering of the checks, and no general retention rule, separates this case without large side effects. |

**What the rules see.** P01241-5 (177 aa) is P01241 without precursor residues 58–97 (mature 32–71; UniProt VSP 58–97).
- Signal peptide 1–26: kept (predicted).
- PDB interface: 57 contact residues with the CellChatDB partners GHR and PRLR, 27–217. The isoform keeps **41/57 = 0.719**
  (< `interface_kept` 0.9); all 16 lost contacts are in 67–94.
- Somatotropin domain IPR001400: coverage 0.807, hmm_ratio 0.779, 23/34 sites, so it is not intact either. Neither the
  existing alternative-exon rescue nor the round-1 interface-module rule applies.

So the ligand core is lost under every variant tested. And because the signal peptide is intact, **no ordering of the
checks can give `trap_intracellular`**. In the rules, that class needs a topogenic loss: a lost signal peptide, or a lost
signal anchor for a type II ligand.

**Literature (17.5K itself, all primary).**
- Lee et al. 2000, Endocrinology 141:883 (PMID **10698162**, doi 10.1210/endo.141.3.7380): del32-71-GH is "a protein that
  cannot fold normally". In GH4C1 and AtT20 cells it lowers wild-type GH accumulation post-translationally, by
  "decreased stability, rather than decreased synthesis", without suppressing PRL. It "did not accumulate in the
  neuroendocrine cell lines", i.e. it is degraded there. It accumulates in COS and CHO cells, but there it does not
  suppress wild-type GH.
- Hayashi et al. 1999, J Clin Endocrinol Metab 84:2134 (PMID **10372722**, doi 10.1210/jcem.84.6.5736), exon-3-skipping
  intron 3 mutants: in COS-1 cells the mutant GH is "retained in the cells for at least 6 h", while wild-type GH is
  rapidly secreted. It inhibits wild-type GH secretion in MtT/S and AtT-20 cells, but not in COS-1 or HepG2 cells.
- Graves et al. 2001, J Cell Sci 114:3685 (PMID **11707520**, doi 10.1242/jcs.114.20.3685), COS7 cells: "Delta 32-71 growth
  hormone was retained in the endoplasmic reticulum". It fragments the Golgi and disrupts the trafficking of PRL, SEAP and
  the TRH receptor, while it "only weakly elicited the unfolded protein response".
- McGuinness et al. 2003, Endocrinology 144:720 (PMID **12538635**, doi 10.1210/en.2002-220847): in GC cells, few secretory
  vesicles and "amorphous cytoplasmic aggregates"; it abolishes vesicular targeting of co-expressed GH-eGFP. Transgenic
  mice show IGHD II, with pituitary hypoplasia in high-copy lines.
- Salemi et al. 2006, Horm Res 65:132 (PMID **16491012**, doi 10.1159/000091607), stable AtT-20 lines: "still present at the
  secretory vesicles' level, albeit in reduced quantity … but, importantly, was secretion-deficient".
- Ryther et al. 2003, Hum Genet 113:140 (PMID **12720086**, doi 10.1007/s00439-003-0949-x): overexpression "destroys the
  majority of somatotrophs, leading to anterior pituitary hypoplasia in transgenic mice".
- Salemi et al. 2006, Endocrinology 148:45 (PMID **17038549**, doi 10.1210/en.2006-0772): in transfected AtT-20 cells
  "only around 1% wt-GH-1 transcripts were the 17.5-kDa isoform", against 29–78% from IGHD II alleles.

**Answers to the three questions.**
1. *Is the gold class right?* As a description, yes: 17.5K is not secreted. It is retained in the early secretory
   pathway (COS cells) or degraded (neuroendocrine cells), and the small amount that reaches secretory vesicles is not
   released. But it is not a "trap" in IsoChat's sense, i.e. an intact ligand held inside the cell. Nor is it a plain
   loss of function: its one activity is to **lower the output of 22K GH from the same cell**, and 10698162, 10372722 and
   11707520 disagree on how specific that effect is. IsoChat has no class for a dominant negative that acts on
   secretion; such a protein is weight 0 in every class.
2. *Does `trap_intracellular` vs `no_signal` matter?* **Not for the weight** (both 0; `agree_weight` is already True). The
   difference shows up only in:
   - the class-level validation;
   - the Δ_bio decomposition, where `trap_intracellular` is reported as its own slice;
   - the `<GENE>.trap_intracellular` pseudo-gene counts. `AdjustSignalling()` uses these only for ligands the DB calls
     `secreted_unconventional` (leaderless). GH1 is `secreted` and CLEC2D is `membrane`, so there is **no numerical
     effect** for any of the three rows.
3. *Is "core lost → `no_signal`" before the secretion check the right precedence?* **Yes.** It is the same
   function-first order as the receptor branch (binding → SP → anchor → signalling). It also matches `evidence_class`,
   which never lets an experimental location override a structural loss. And it matches what `trap_intracellular`
   means downstream: a sequestered ligand with an intact core. The two alternatives were measured:
   - **V1, topology first** (for ligands, a lost SP or signal anchor gives `trap_intracellular` even when the core is
     lost): 87 human coding rows in 64 genes move from `no_signal` to `trap_intracellular`. It does not touch 17.5K (SP
     intact). It breaks TSLP sfTSLP (gold `loss_of_function`), so human class goes 61 → 60. **Rejected.**
   - **V2, misfolding implies retention** (core lost but export kept gives `trap_intracellular`): fixes GH1 and both
     CLEC2D rows (class 61 → 64, weight unchanged). But it moves **872 human rows in 252 genes (9.2% of the coding
     universe)** and 457 mouse rows in 184 genes, all from `no_signal` to `trap_intracellular`. Examples: F2 31, PSAP 24,
     LTBP1 21, COL6A2 19, PLG 18, and 7 HGF proteins including NK1 (P14210-6, which the gold set itself describes as a
     soluble MET partial agonist). Nothing supports retention as a general consequence of a broken core. **Rejected**: it
     would be a fit to these three rows.

**Proposed change: gold side only, through a written criterion** (not applied).

*(i) `GOLD_STANDARD_SPEC.md`, class table.* Narrow `trap_intracellular` so that it means the same thing as the rule class:

> `trap_intracellular`: ligand/receptor isoform retained intracellularly that does not reach the cell surface or medium,
> **whose binding / core is intact or untested and whose retention has a topogenic cause** (signal peptide or signal anchor
> lost or replaced, retention or nuclear targeting). An isoform that is retained **but misfolded, or shown not to bind its
> partner**, is `loss_of_function`, with the retention recorded in `notes`.

Applied to every current gold `trap_intracellular` row, this criterion relabels exactly GH1 17.5K and the two CLEC2D
isoforms. It keeps IL15-SSP, icIL-1Ra types 1–3, FGF2 HMW, LIF-T and LIGHT ΔTM (all with intact cores and topogenic
causes). RANK-c (gold `trap_intracellular`, rules `decoy_soluble`, binding kept) must be checked against it when it is
reviewed.

*(ii) Gold row* (`gold_standard_ligands.tsv`, "17.5K-hGH (del32-71, exon 3 skipped)"):

```
class          loss_of_function
mechanism      exon 3 skip removes mature residues 32-71 (16 of the 57 PDB contacts with GHR/PRLR); the protein cannot fold and is not secreted - retained in the ER (COS cells), degraded or secretion-deficient in neuroendocrine cells - and lowers the stability and secretion of co-expressed wild-type GH, disrupting secretory vesicles and destroying somatotrophs in transgenic mice (IGHD II)
evidence_type  signalling_assay,in_vivo
pmids          10698162;12720086;10372722;11707520;12538635;16491012
confidence     high
notes          retained or degraded because misfolded, not through a topogenic change (signal peptide intact): loss_of_function under the trap_intracellular criterion of 2026-11-11 (round 3). Dominant negative on wild-type GH secretion (neuroendocrine-cell specific in 10698162 / 10372722, general in COS7 in 11707520) - not modelled by IsoChat. About 1% of GH1 transcripts from a wild-type allele in AtT-20 cells (17038549); abundant only with IGHD II splice mutations.
```

*Alternative.* Keep `trap_intracellular` and report the three rows as definitional class disagreements. The label
change is made after seeing the miss, so it must be disclosed either way. What justifies it is that the criterion is
written in terms of mechanism and applied to all rows, not only to these three.

**Not proposed (limitation to report).** The sender-side effect of 17.5K on 22K GH is outside both allowed DB routes. Curated
secretion modes are gene-level, and curated binding residues carry only residues. The factor of `AdjustSignalling()`,
Kh/(Kh + trap), has the right form, but it is restricted to leaderless ligands. Using it here would need an
isoform-level curated flag, the same spec gap as round-1 IL15 option (iii). Because the isoform is a minor transcript
of normal GH1 (17038549), the omission matters only for carriers of IGHD II mutations.

**Effect.** Gold edit alone: human class 61 → 62 / 76, weight 69 / 76 unchanged. No DB, mouse or UniProt-validation effect.

**Confidence.** High that no rule should change (core loss holds under every variant; V1 and V2 are refuted by gold rows
or by scale). Medium-high on the relabel; the choice is editorial.

---

### 8. CLEC2D — "CLEC2D isoform 2" (Q9UHP7-3, CLEC2D-202) and "CLEC2D isoform 4" (Q9UHP7-5, CLEC2D-214)

| | isoform 2 | isoform 4 |
|---|---|---|
| gold | `trap_intracellular`, confidence high, pmids 20843815 | same |
| rules | `no_signal`, "ligand core lost (domains)", failed `pirsr_site:METAL:162` | `no_signal`, failed `domain:IPR001304#1; pirsr_site:METAL:162` |
| verdict | **(a) definitional, as GH1**, plus **(c)**: the call is right, but for isoform 2 it rests only on a mislabelled PIRSR site, and the obvious data fix would break it | **(a) definitional**; the call is robust (domain lost) |

**What the rules see.** CLEC2D is a type II membrane ligand (`mode = membrane`). The reference has no signal peptide; TM
35–57 is the signal anchor. Binding rests on domains (`binding_basis = domains`): the PDBe-KB cache has `status 404` for
Q9UHP7 (2026-11-05), and the KLRB1 (Q12918) answer lists only the KLRB1 homodimer interface. Ligand-core elements:
- the C-type lectin-like domain IPR001304#1 (75–186; Pfam PF00059, SMART SM00034, CDD cd03593, PROSITE PS50041),
  carrying 5 CDD "ligand binding surface" sites (D130, P156, G170, S172, S173);
- PIRSR METAL:162.

- *Isoform 2* (194 aa; 155–191 replaced by a 40-aa sequence): TM kept.
  - The domain has coverage **0.714** but hmm_ratio **1.0**, so it passes the **alternative-exon branch** of
    `element_ok` (coverage < 0.9, hmm_ratio ≥ 0.9, binding-like; sites are not checked there, and 1/5 CDD sites are
    kept).
  - The 1.0 comes from SMART SM00034, which matches its full model (1–141) in both proteins. Pfam PF00059 falls from
    106/107 to 64/107 of its model (ratio 0.60). Because `preserve()` takes the best ratio over the domain's
    signatures, the permissive SMART model carries the domain.
  - The **only failed element is METAL:162**.
- *Isoform 4* (132 aa; 120–191 replaced by 13 aa): domain coverage 0.402, hmm_ratio 0.471, 0/5 sites, so it fails; METAL:162
  fails too.
- *M4.* UniProt states "[Isoform 2]" and "[Isoform 4]: Endoplasmic reticulum" (ECO:0000269, PubMed 20843815). M4 reads
  this as `uniprot_location = intracellular`, but `evidence_class` returns None because the core is lost, so `class`
  stays `no_signal`. The same two proteins are also disagreements in the "independent" `validation_uniprot.tsv`
  (predicted `surface`, because the TM anchor is kept). *Side note for Methods:* 37 alternative-isoform rows of
  `validation_uniprot.tsv` share their protein with a gold row, so the two validations are not fully independent.

**Literature.**
- Germain et al. 2010, J Biol Chem 285:36207 (PMID **20843815**, PMC2975243, doi 10.1074/jbc.M110.179622), full text:
  - *Splice structure.* Variants 1 and 2 "differ in their use of splice donor and acceptor sites within exon 4 leading to
    an additional sequence called 4b in variant 2. This modifies the reading frame in exon 5". Variant 4 "is composed of
    exons 1, 2, 3, and 5".
  - *Domains.* "LLT1 and CLEC2D isoform 2 possess C-type lectin-like domains between amino acids 75 and 185 and between
    amino acids 75–192, respectively, whereas CLEC2D isoform 4 has lost this domain". The modelled isoforms are 194 aa and
    132 aa, which confirms the gold mapping to Q9UHP7-3 and -5.
  - *Location.* No surface staining in 293T or 293T-LLT1 cells. Both isoforms were "entirely Endo H-sensitive", i.e. ER,
    forming homodimers and heterodimers with the ER form of LLT1. "Their presence did not seem to modulate LLT1 cell
    surface expression", so they are **not** dominant negative on LLT1.
  - *Binding.* Fc-fusion multimers of the ectodomains of isoforms 2 (aa 60–194) and 4 (aa 60–132) "failed to bind" 293T-CD161
    cells, while the LLT1 multimer bound. This **binding test does not depend on location**.
  - *Mechanism.* Why the isoforms are retained was not tested. Both lose C184 of the C103–C184 disulfide; that this
    triggers ER quality control is an inference, not data.
- Kamishikiryo et al. 2011, J Biol Chem 286:23823 (PMID **21572041**, PMC3129164, doi 10.1074/jbc.M110.214254), full text:
  - LLT1 binds CD161 with Kd ≈ 48–53 µM, measured by SPR in HBS-EP buffer, **which contains 3 mM EDTA**.
  - Mutagenesis: "K169E, R175E, R180E, and K181E mutations completely disrupted the CD161 binding"; Y165A and N167A lowered
    affinity 4–5-fold.
- Bláha et al. 2022, Nat Commun 13:5022 (PMID **36028489**, PMC9418145, doi 10.1038/s41467-022-32577-6), crystal structure
  of the NKR-P1:LLT1 complex:
  - "unlike C-type lectins, CTLRs neither bind calcium ions nor engage carbohydrate ligands".
  - Primary mode: "the four strongest bonds occur between the NKR-P1 residues Arg181, Tyr201, Lys148, and Ser199 and the
    LLT1 residues Glu179, **Glu162**, Ser129, and Tyr177, respectively", plus Tyr201–Arg175 stacking.
  - Secondary mode: LLT1 Arg153, Lys169, Asn120 and Pro156.
  - Isoform 2 keeps S129, R153 and N120 but loses E162, R175, Y177, E179, P156 and K169. Isoform 4 loses all of them.

**Answers to the questions.**
- *Intracellular because part of the CTLD is missing?* Retention is shown and the binding face is shown to be gone. The
  cause of retention is plausible but untested.
- *Is the rules' `no_signal` equally defensible?* **More directly supported than `trap_intracellular`.** The Fc-multimer
  assay shows no CD161 binding, which is the spec's own definition of `loss_of_function`. Under the criterion of case 7,
  both rows become `loss_of_function` → `expected = no_signal`.
- *Is METAL:162 a sensible required element?*
  - **As a calcium site, no.** NKC-encoded C-type lectin-like ligands do not bind Ca²⁺ (36028489), and LLT1–CD161 binding
    was measured in 3 mM EDTA (21572041).
  - The PIRSR rule behaves as a selectin-family template (an inference from the DB, since the PIRSF entry could not be
    fetched). Its HMM covers the full model only in SELL (1.00), SELE (0.76) and SELP (0.84), which carry 5 METAL
    residues each, as do CD209 and SFTPD from the same rule.
  - In CLEC2D it matches **82 of 372 model positions (0.22; score 23.8, E = 4.6e-6)** and transfers **1 of the 5** METAL
    positions.
  - **As a residue, by coincidence, yes**: E162 is one of LLT1's four strongest NKR-P1 contacts (36028489). The element is
    right for the wrong reason.

**The call for isoform 2 is fragile (measured in memory).**
1. *Remove low-coverage PIRSR rules* (Q1: PIRSR elements whose rule HMM covers < 0.3 or < 0.5 of its model in the
   reference are no longer required). This drops 702 / 1,019 of the 2,078 reference PIRSR elements (180 / 273 genes) and
   changes only 6 / 12 coding rows. But **CLEC2D isoform 2 and CLEC2D-219 become `competent`**, so human weight goes
   69 → 68. Not recommended on its own.
2. *Give CLEC2D its binding face*, the fix the DB design intends. It comes either from a PDBe-KB re-query, now that the
   complex is published (not possible here: web fetch rate-limited, no network in the shell), or from curated binding
   residues `Y165,N167,K169,R175,R180,K181` (partner KLRB1, PMID 21572041). CLEC2D is already in
   `binding_candidates_homo_sapiens.tsv`, but it is outside the "optional domain" scope stated in `BINDING_SITES.md`.
   - With that interface, isoform 2 keeps 0/6 residues, yet the `build_m3` rescue ("same domain models (alternative
     exon)", `d["hmm_ok"].all()`) fires because IPR001304 has hmm_ratio 1.0. **Isoform 2 and CLEC2D-219 become
     `competent`**, a weight miss.
   - So **any future refresh that adds a CLEC2D interface** (including the PDBe-KB refresh of the final build) would
     silently create this error.

**Proposed general change H — "homologous alternative exon"** (`isochat/matrices.py`; not applied). Two places assume
that a domain matched in full in an isoform whose reference residues were replaced is an *alternative exon encoding the
same domain* (FGFR IIIb/IIIc, NRG1 α/β): the alternative-exon branch of `element_ok` and the interface rescue in
`build_m3`. In both, H requires that the replacing segment be **homologous to the residues it replaces**. Pure deletions
(no replacing residues) are treated as now:

```python
# preserve(), domain branch (new M2 column -> needs the M2 rebuild)
lo, hi = pm.window(a, b)
rs = "".join(ref_seq[p - 1] for p in range(a, b + 1) if p not in pm.pos)                # replaced reference residues
shared = set(pm.pos.values())
iseg = "".join(iso_seq[q - 1] for q in range(lo + 1, hi) if q not in shared)            # replacing isoform residues
pairs, _ = align_positions(rs, iseg) if rs and iseg else ({}, 0.0)                     # existing BLOSUM62 aligner
out["alt_homology"] = round(len(pairs) / min(len(rs), len(iseg)), 3) if rs and iseg else None   # None = deletion
# element_ok(): alternative-exon branch, and build_m3: hmm_ok of the "same domain models" rescue
hom_ok = pd.to_numeric(m2["alt_homology"], errors="coerce").pipe(lambda h: h.isna() | (h >= th["alt_exon_homology"]))
```

The proposed `alt_exon_homology` is 0.5, a new number for the authors to set. Measured values:
- pass: FGFR2 IIIb/IIIc 33 aligned of 35/33 residues; FGFR1 39/41; NRG1 9/10;
- fail: CLEC2D isoform 2, 9 of 32/39. Its replacing segment is exon 5 read in another frame, not a homologous exon.

**Effect of H (human in-memory estimate; re-measure after the rebuild).**
- 156 of the 1,404 alternative-exon domain rows fail the test (97 genes).
- Class changes: **34 coding rows in 30 genes** (0.36% of 9,458), all to `no_signal`: competent 30, decoy_soluble 4.
  Examples: TGFB1 ×2, TGFB3 ×2, EDA2R ×2, BCR ×2, KLRB1, CLEC2A, VEGFB, PGF, IL6, FGF1/10/16/22, TNFRSF11A, ULBP2; mostly
  unvalidated Ensembl models in which one permissive signature still fits a non-homologous segment.
- Mouse: **19 rows in 17 genes**.
- **No gold row changes** in either species (human 61 / 69, mouse 11 / 11). The UniProt validation is unaffected.
- *With H plus the CLEC2D curated residues*, all 9 coding CLEC2D rows keep their current class, now decided by the
  interface. Without H, **do not add the curated row**.

Alternatives considered:
- *S1*: require the domain's annotated sites in the alternative-exon branch. 40 rows in 24 genes, no gold change.
- *S2*: require them also in the interface rescue. It breaks FGFR2-IIIb (its CDD sites lie in the IIIb/IIIc exon): human
  class 61 → 60, weight 69 → 68; 92 coding rows in 59 genes. **Rejected.**
- H is preferred because it tests the assumption the rescue makes. Basing hmm_ratio on the lead (Pfam) signature
  instead of the best one was not evaluated.

**Proposed gold rows** (`gold_standard_ligands.tsv`, same criterion as case 7; not applied):

```
CLEC2D isoform 2 (Q9UHP7-3)
exon_structure  alternative splice donor/acceptor within exon 4 adds segment 4b and shifts the reading frame of exon 5: aa 155-191 replaced by a 40-aa unrelated sequence (194 aa)
class           loss_of_function
mechanism       C-type lectin-like domain still predicted, but its membrane-distal binding face is replaced (mutagenesis hot spot Y165-K181; E162, R175, Y177, E179 primary NKR-P1 contacts); the ectodomain Fc multimer does not bind CD161 cells; Endo H-sensitive, ER-retained as homodimers and LLT1 heterodimers, no surface expression, LLT1 surface level unchanged
pmids           20843815
confidence      high
notes           retained and shown not to bind its partner: loss_of_function under the trap_intracellular criterion of 2026-11-11 (round 3); not dominant-negative on LLT1. Binding-face residues from 21572041 (mutagenesis) and 36028489 (complex structure), which did not test the isoform. Ensembl transcript names changed since 2010: the paper's "CLEC2D-202" is variant 4; in the current DB CLEC2D-202 = isoform 2 and CLEC2D-214 = isoform 4.

CLEC2D isoform 4 (Q9UHP7-5)
exon_structure  exon 4 skipped (exons 1, 2, 3, 5): aa 120-191 replaced by 13 aa (132 aa)
class           loss_of_function
mechanism       most of the C-type lectin-like domain and the whole CD161-binding face lost; the ectodomain Fc multimer does not bind CD161 cells; Endo H-sensitive, ER-retained as homodimers and LLT1 heterodimers, no surface expression, LLT1 surface level unchanged
pmids           20843815
confidence      high
notes           as isoform 2
```

The current isoform-2 `exon_structure` ("exon skipping") is inaccurate: it is alternative splice-site use within exon 4
plus a frameshift.

**Not recommended.** An M4-only variant in which an experimental intracellular UniProt location overrides a core loss
(→ `trap_intracellular`, `evidence = uniprot_experimental`) would change CLEC2D-202 and -214 only. It contradicts the
function-first semantics of case 7, and the validations score `rule_class`, so it would not move them.

**Effect.** Gold edits (both rows): human class 61 → 63 / 76, weight unchanged. H: DB as above, no gold effect. Curated
residues: only together with H, no class change.

**Confidence.**
- High that both isoforms are retained and do not bind CD161 (one paper, direct assays).
- High that METAL:162 is not a calcium site.
- Medium on H: the 0.5 cut-off is new, and it needs the M2 rebuild and both validations rerun.
- Medium-high on the relabel (editorial).

---

**Summary of this round**

| case | verdict | proposed change | gold effect (human, alone) | DB effect |
|---|---|---|---|---|
| GH1 17.5K | (a) definitional | spec: `trap_intracellular` only for retained isoforms with intact or untested core and a topogenic cause; row → `loss_of_function`, add PMIDs 10372722, 11707520, 12538635, 16491012; report the dominant-negative effect on secretion as a limitation | 62/76 = 0.816 / 0.908 | none |
| CLEC2D isoforms 2, 4 | (a) definitional; (c) for isoform 2 (call rests on a mislabelled PIRSR site) | rows → `loss_of_function` (same criterion), isoform-2 `exon_structure` corrected; optional: rule H + curated CLEC2D binding residues (21572041), never the residues alone | 63/76 = 0.829 / 0.908 | H: human 34 rows / 30 genes, mouse 19 / 17; no gold row |
| rejected | — | V1 topology first (87 rows, gold −1); V2 misfolding implies retention (872 rows, +3 by fit); Q1 PIRSR coverage filter (weight −1); S2 sites in the interface rescue (FGFR2-IIIb broken) | — | — |

The three relabels together: human **class 64/76 = 0.842, weight 69/76 = 0.908** (weight unchanged; these rows already
agree on weight). With all pending proposals of rounds 1–2 (interface-module rule; PRLR-I option i; EPOR-T, RANK-e5a and
CRH-R1d edits; TM-helix rule): **class 71/76 = 0.934, weight 75/76 = 0.987** (only IL15-SSP stays a weight miss). Without
the EPOR-T relabel: 70/76 = 0.921 and 74/76 = 0.974. Mouse stays 1.00 / 1.00. Rule H changes no gold row. This is
arithmetic on disjoint rows and must be confirmed by the final rebuild.

**Running list of the 15 human class disagreements** (`validation_gold_standard.tsv`, current build)

| status | isoforms |
|---|---|
| reviewed (9) | IL15-SSP, PRLR intermediate, PRLR deltaS1 (round 1); EPOR-T, RANK-e5a, CRH-R1d (round 2); GH1 17.5K-hGH, CLEC2D isoform 2, CLEC2D isoform 4 (round 3) |
| not reviewed, but explained by a pending proposal (2) | FGFR3-deltaTM, IL3RA SP2: interface-module rule (round 1). Still to be read individually. |
| not reviewed, not explained (4) | NRP2 s9NRP2, FAS FasDel2, RANK-c (delta7,8,9), GHSR1b |

**Unreviewed: 6 of 15** (4 without any pending explanation). None of the variants evaluated in this round (V1, V2, Q1,
S1, S2, H) changes any of those 6 rows. RANK-c, the only remaining gold `trap_intracellular` row, should be checked against
the proposed `trap_intracellular` criterion.

*AI-assisted curation:* the literature retrieval, quotes, sequence comparisons, counts and proposed edits in this round
were produced with AI assistance and have not been applied. The authors must check every PMID, quote and number
before anything enters the repository or the manuscript. In particular, the full texts of 10698162 and 12720086 were
not accessible, and whether PDBe-KB now returns a CLEC2D–KLRB1 interface could not be checked.

---

## 2026-11-11 (round 4b): RANK-c, GHSR1b; check of FGFR3-deltaTM and IL3RA SP2

State scored: unchanged (no rebuild since round 1): human **n = 76, class 61/76 = 0.803, weight 69/76 = 0.908**; mouse
**n = 11, 1.00 / 1.00**. Counts below are taken from the stored matrices (`m2_elements`, `m3_binary`, `m4_classes`) over
the coding universe defined in round 2 (human 9,458 gene × protein rows, mouse 6,106). Re-running `protein_class` on the
four M3 rows reproduces the stored predictions. Rule variants were evaluated in memory. **Nothing was written to the DB.**
RANK-c and GHS-R1b already agree **at the weight level** (all classes involved weigh 0), and so does FGFR3-deltaTM.
IL3RA SP2 does not. Case numbers 9–10 are left to round 4a (NRP2 s9NRP2, FAS FasDel2), which runs in parallel.

**PMID check.** All gold PMIDs were fetched:
- 22824341 (RANK-c): Papanastasiou, Sirinian & Kalofonos 2012, Breast Cancer Res 14:R112, doi 10.1186/bcr3234, PMC3680950;
  full text read.
- 17229547 (GHS-R1b): Leung et al. 2007, Cell Signal 19:1011, doi 10.1016/j.cellsig.2006.11.011; abstract, not in PMC.
- 11703096 (FGFR3-deltaTM): Terada et al. 2001, Mol Cell Biol Res Commun 4:365, doi 10.1006/mcbr.2001.0306; abstract.
- 19109256 (IL3RA SP2): Chen et al. 2009, J Biol Chem 284:5763, doi 10.1074/jbc.M808197200; abstract.

All four describe the stated isoform and experiment. **No wrong or mis-attributed PMID.** Two gold `mechanism` texts
overstate their source: RANK-c "associates with" and GHS-R1b "nuclear relocation" (see below). Other primary papers used
(abstracts): 21903149, 27129257 (PMC returned no full text) and 34876469. 8688086 is cited only as the paper that cloned
GHS-R1b; its abstract does not mention 1b.

---

### 11. TNFRSF11A — "RANK-c (delta7,8,9)", Q9Y6Q6-2

| | |
|---|---|
| gold | `class = trap_intracellular`, `expected = trap_intracellular`, confidence medium, pmids 22824341 |
| rules | `decoy_soluble`, "membrane anchor lost, signal peptide and binding kept"; failed `transmembrane:1`, `cytoplasmic_tail:1` |
| verdict | **(a)**: under the round-3 criterion RANK-c is not a trap. It reaches the medium, its signal peptide is intact and no retention signal is known. The closest gold class is `decoy_soluble` (low confidence). Also **(a), translation**: `trap_intracellular` is a ligand-only rule class, so no receptor row labelled trap can ever agree. **(b) rejected.** |

**What the rules see.** Q9Y6Q6-2 (299 aa) is RANK residues 1–205 followed by the last 94 residues (523–616). Residues
206–522 are missing, including the TM helix 212–234.
- Signal peptide 1–27: called by all three predictors (SignalP 6, TMbed, Phobius).
- Ectodomain complete: RANK_CRD_2 (IPR041648, 33–195) coverage 1.0, hmm_ratio 1.0, 17/17 sites; disulfide set 12/12; PDB
  interface (mouse ortholog, 70% identity) 25/25.
- Cytoplasmic tail 0.246 (< `tail_coverage` 0.8).

For a single-pass receptor the chain is: binding kept → SP kept → anchor lost → `decoy_soluble`. No pending proposal
touches this row. The interface-module rule has nothing to rescue (binding is already kept), and neither the TM-window
rule nor rule H applies to a pure deletion.

**Literature (22824341, full text).**
- *Secretion.* "Western blot analysis of the cell pellets and cell culture supernatants was performed". Additional file 3:
  "Western blot of supernatants from 293T cells transfected with RANK-c or GFP-RANK-c ... RANK-c appears as a double
  band". The Discussion builds its biomarker proposal on "the identification of this isoform in supernatants of
  transfected 293T cells". The Results say that without a TM segment the isoform "is either in the cytoplasm or it is
  secreted".
- *Localisation.* GFP-RANK-c alone shows "only cytoplasmic localization" by IF. No ER or Golgi marker was used, so the
  stain cannot tell cytosol from secretory pathway. The endogenous 40–45 kDa band (MCF-7, MDA-MB-231) was looked for only
  in lysates and cytoplasmic fractions, and "definite identification of a native RANK-c protein needs further
  experimental confirmation". The band runs above the predicted 29 kDa, which the authors put down to "post-translational
  modifications, such as glycosylation". This was not tested; if true, it implies ER entry.
- *Inhibition.* In co-transfected 293T cells RANK-c lowers wt-RANK-driven NF-κB luciferase (p < 0.001), untreated and
  with RANKL. Overexpressed wt RANK is "highly active even in the absence of RANKL". The effect is specific:
  - RANK-c "could not inhibit the RANK-b induced NF-kB activation, to the same extent as for wt RANK". RANK-b (Δ8,9) has
    the same ectodomain plus a TM.
  - RANK-b does not inhibit wt RANK.
  - With GFP-RANK-c, HA-RANK co-localises with it in the cytoplasm and loses surface staining (IF on non-permeabilised
    cells; flow cytometry). RANK-c does not block RANK-b's delivery to the surface.
- *Not done.* No co-immunoprecipitation or other RANK-c–RANK binding assay. No RANKL-binding assay. No transfer of
  conditioned medium to other cells. The authors "speculate a possible interaction between isoforms".

**Answer: secreted or retained, and how does it inhibit?**
- *Location.* In transfected cells RANK-c is found both inside the cell and in the medium, and the paper calls it
  possibly secreted.
- *Mechanism.* The inhibition shown is **cell-intrinsic and ligand-independent**: wt RANK is kept off the surface of the
  same cell. A secreted decoy cannot do this. A RANKL sink cannot lower constitutive, ligand-independent signalling, and
  it would not spare RANK-b, whose ectodomain is identical.
- *What is not shown.* Heterodimerisation is inferred from co-localisation, so the gold phrase "associates with
  wild-type RANK" overstates the paper. Whether secreted RANK-c also binds RANKL, as OPG does, was neither tested nor
  excluded.
- *An open problem.* The specificity is topologically unexplained. The segment that wt RANK has and RANK-b lacks
  (encoded by exons 8–9) faces the cytosol, whereas a RANK-c that uses its signal peptide is luminal. The plasmid
  description (pEGFP, HindIII/BamHI) does not say which end the GFP is on, and an N-terminal GFP would mask the signal
  peptide.

**Round-3 criterion applied.** `trap_intracellular` needs (1) no arrival at the surface or in the medium and (2) a
topogenic cause: SP or signal anchor lost or replaced, or a retention or nuclear signal.
- (1) fails: the protein is in the supernatant, which the gold row's own `notes` record.
- (2) fails: the SP is intact (3/3 predictors) and no retention motif is known. In a type I protein, losing the TM while
  keeping the SP is the classic route to secretion, not retention. Two gold rows show this: FasTMDel and FGFR3-deltaTM,
  both secreted.

So RANK-c is not a trap.

**Translation problem (general, small).** In the rules, `trap_intracellular` is a ligand class (CONCEPT §6: "Ligand
retained inside"). For a receptor, `protein_class` returns `no_signal` when the SP is lost, and `evidence_class` returns
`no_signal` for a receptor shown experimentally to be intracellular. A receptor gold row labelled `trap_intracellular` can
therefore never agree, because `GOLD_EXPECTED` maps the label to `trap_intracellular` whatever the role. Among scored rows
this affects RANK-c only. Mouse Mpl-tr is also a receptor trap row, but it is unscored (its UniProt isoform is not among
the Ensembl proteins).

**Rule option considered and rejected.** *R1: "TM lost but part of the cytoplasmic tail kept → retained" (`no_signal`).*
- Scale: **110 human coding rows in 60 genes** (of 384 receptor `decoy_soluble` rows in 156 genes; FGFR4 10, RYK 8,
  IGFLR1 4, PVR 4, …); mouse 29 rows in 23 genes.
- Gold: it breaks FasTMDel (gold `decoy_soluble`, secreted, tail coverage 1.0, currently correct), so human class drops
  61 → 60. Once the interface-module rule is in, it also breaks FGFR3-deltaTM (tail 0.939, shown secreted). And it still
  does not produce `trap_intracellular`.
- **Rejected.** The paper gives no basis for a structural retention rule. No curated route fits either: secretion modes
  are gene-level, and binding residues are not the issue here.

**Proposed change: gold side only (not applied).**

*(i) Gold row* (`gold_standard_receptors.tsv`, "RANK-c (delta7,8,9)"):

```
class          decoy_soluble
mechanism      ectodomain (CRD1-4, aa 1-205) joined to the C-terminal 94 aa (523-616), no TM: detected in lysates and in supernatants of transfected 293T cells; RANKL binding not tested (all CRDs and PDB contacts kept); co-expressed with wt RANK it lowers wt-RANK NF-kB activity (ligand-independent and RANKL-stimulated) and wt-RANK surface expression, co-localising with it intracellularly; no effect on RANK-b; reduces survival after doxorubicin and migration of MDA-MB-231 cells
evidence_type  signalling_assay
pmids          22824341
confidence     low
notes          not trap_intracellular under the criterion of 2026-11-11 (round 3): reaches the medium and the signal peptide is intact (TM loss of a type I receptor). decoy_soluble by elimination: secreted and inhibitory, but the inhibition shown is cell-intrinsic (wt RANK kept from the surface of the same cell; association inferred from co-localisation, no co-IP), not ligand sequestration; RANKL binding of secreted RANK-c untested. Endogenous protein shown only in lysates / cytoplasmic fractions. IsoChat-decoy models it as a RANKL antagonist (structural inference).
```

*Alternative:* keep `trap_intracellular`. The row then stays a class miss whatever the rules do, and (ii) becomes
necessary.

*(ii) Spec line, optional.* Add to the `trap_intracellular` entry of `GOLD_STANDARD_SPEC.md`: *"Retained receptor
isoforms are labelled `loss_of_function` in `gold_standard_receptors.tsv`, with the retention in `notes`. IsoChat has no
receptor trap class: a receptor that is not exported does not signal."* Under this line mouse Mpl-tr would become
`loss_of_function`; it is unscored, so nothing moves. A role-aware `GOLD_EXPECTED` (receptor file: trap → `no_signal`)
would do the same in code. The spec route needs no code.

**Effect.** (i): human class 61 → 62 / 76, weight unchanged (69 / 76). No DB, mouse or UniProt-validation effect.
(ii): no scored row changes.

**Limitation to report.** What RANK-c is shown to do, lowering surface wt RANK in the cell that expresses it, happens on
the receiver side. In CellChat terms that is closer to a `co_I_receptor` than to the tissue-wide `antagonist` that
IsoChat-decoy assigns to `decoy_soluble`. IsoChat has no class for a soluble isoform that acts inside its own cell. The
weight is 0 either way.

**Confidence.** High that `trap_intracellular` is wrong under the written criterion: direct supernatant data and an
intact SP. Low to medium on `decoy_soluble`: chosen by elimination, overexpression data only, binding untested.

---

### 12. GHSR — "GHS-R1b (truncated ghrelin receptor)", Q92847-2

| | |
|---|---|
| gold | `class = decoy_membrane`, `expected = decoy_membrane`, confidence high, pmids 17229547 |
| rules | `no_signal`, "core / binding / membrane helices lost"; failed `transmembrane:6`, `transmembrane:7`, `domain:IPR000276#1`, `interface:partner` |
| verdict | **(a)**: `decoy_membrane` requires ligand binding, and the row's own note says GHS-R1b does not bind ghrelin. It also sits mainly in the ER, not at the surface. `loss_of_function` (→ `no_signal`) matches the spec, as for the dominant negatives of round 3. **(b) rejected.** |

**What the rules see.** Q92847-2 (289 aa) is GHS-R1a residues 1–265 (TM1–5 and the first residue of TM6), followed by 24
novel residues from the retained intron 1 and a stop.
- TM6 coverage 0.045, TM7 0.
- GPCR_Rhodpsn (IPR000276): coverage 0.763, hmm_ratio 0.871, 7/13 sites.
- The UniProt octanoyl-binding residue 286 is lost.
- PDB interface with ghrelin: 21/38 kept (0.55). All 17 lost contacts lie in 266–312 (TM6–ECL3–TM7). In the
  ghrelin-bound structures (7F9Y, 7NA7, 7W2Z) this is the side of the pocket that holds the octanoyl chain.
- The topology predictor calls a 6th helix (275–286) inside the novel tail. The round-2 TM-window rule would not rescue
  it, because no shared residue flanks it on the C-terminal side.

`n_tm_ref` = 7, so the multipass branch applies: core and helices lost → `no_signal`. Forcing `binding_ok` = 1 leaves the
call unchanged, because the core is lost as well. No pending proposal changes the row: the interface-module rule needs an
intact overlapping binding domain, and there is none (round 1, table).

**Literature (primary).**
- Leung et al. 2007 (PMID **17229547**, abstract):
  - GHS-R1b is the "non-signalling, naturally occurring, truncated splice variant".
  - BRET and co-IP detect GRLN-R/GHS-R1b heterodimers, "but ghrelin-induced conformational changes were only detected in
    the GRLN-R homodimers".
  - When 1b exceeds 1a, surface GRLN-R and constitutive PI-PLC activity fall, while "there was no change in ghrelin
    affinity, and the efficacy of cell signalling ... was unchanged".
  - GRLN-R is relocated to the nucleus.
- Chow et al. 2012 (epub 2011), Mol Cell Endocrinol 348:247 (PMID **21903149**, doi 10.1016/j.mce.2011.08.034; same
  group; abstract):
  - GHS-R1b is "primarily localized in the endoplasmic reticulum".
  - 1a/1b heterodimers "are concentrated within the endoplasmic reticulum", and GHS-R1b "traps ghrelin receptors within
    the endoplasmic reticulum".
  - However, "the overall distribution profile of ghrelin receptors in isolated subcellular fractions is unaffected", and
    enough homodimers reach the surface "for maximal responses to agonist stimulation".
- Navarro et al. 2016, J Biol Chem 291:13048 (PMID **27129257**, doi 10.1074/jbc.M116.715144; abstract):
  - GHS-R1b is a "dual modulator". At low relative expression it potentiates GHS-R1a by "facilitating GHS-R1a
    trafficking to the plasma membrane". At high expression it inhibits GHS-R1a through a negative allosteric effect.
  - In neurons it is needed for GHS-R1a–D1R oligomers and for the switch to Gs/olf coupling.
- Navarro et al. 2022 (epub 2021), J Neurosci 42:940 (PMID **34876469**, doi 10.1523/JNEUROSCI.1151-21.2021): "does not
  bind ghrelin or signal". This sentence is background in the abstract, not the paper's own data.
- The original binding data are credited to the cloning paper (Howard et al. 1996, PMID 8688086). Its abstract does not
  mention 1b, and the full text was not read. The structural loss described above (TM6/7 and the octanoyl site) agrees
  with non-binding.

**Answer: `decoy_membrane` or `no_signal`?** `no_signal`, i.e. gold `loss_of_function`.
- The spec defines `decoy_membrane` as a "membrane isoform that **binds ligand** but does not signal / acts
  dominant-negative". Both spec examples (TrkB-T1, MPL-K) bind ligand, and so does every other gold `decoy_membrane` row.
- In the rules and in IsoChat-decoy, `decoy_membrane` means "anchored, binding kept, signalling lost". It becomes a
  `co_I_receptor` cofactor *of the ghrelin–GHSR interaction*, a role that presumes ligand binding.
- GHS-R1b cannot bind ghrelin. It acts only through GHS-R1a, mostly in the ER, and the sign of its effect depends on the
  1b:1a ratio.
- `loss_of_function` reads "cannot bind partner / no activity, not shown to act as a decoy". Its first and last clauses
  hold.
- This matches round 3. 17.5K-hGH and the CLEC2D isoforms also hetero-oligomerise with the full-length protein, and they
  became `loss_of_function` with the dominant-negative effect in `notes`.

**Proposed criterion (spec, defined by mechanism; not applied).** In `GOLD_STANDARD_SPEC.md`:

> `decoy_membrane`: membrane isoform that binds the ligand (shown, or untested with the ligand-binding module intact) but
> does not signal; it may in addition act dominant-negatively. An isoform that **cannot bind the ligand** and acts only by
> hetero-oligomerising with the full-length receptor is `loss_of_function`, with the dominant-negative effect in `notes`.

Applied to every gold `decoy_membrane` row, the criterion relabels exactly **GHS-R1b** among scored rows. It keeps:
- human: GHRtr, PRLR SF1a/SF1b, IFNAR2b, AcPb, βIT, class IV G-CSFR, and ALK4 kinase-truncated (forms complexes with
  the activin type II receptors);
- mouse: TrkB-T1, TrkC-T1, Ob-Ra, and EphA7-T1 (kinase-less; binding untested).

Two unscored rows must still be checked against it: DRD3 D3nf ("reduces its ligand binding capacity"; no UniProt
accession) and IL31RA GPL short (not among the Ensembl proteins). The analogous question for `decoy_soluble`, isoforms
that inhibit without the ligand-binding CRDs (FAS FasDel2), is left to round 4a. Herstatin binds a receptor rather than
a ligand, but it is unscored.

**Proposed gold row** (`gold_standard_receptors.tsv`):

```
class          loss_of_function
mechanism      intron-1 retention: TM1-5 then 24 novel aa and stop (TM6-7 and the octanoyl-binding TM6/TM7 side of the pocket missing); does not bind ghrelin or signal; mainly ER-localised, where it hetero-oligomerises with GHS-R1a; at high 1b:1a ratios lowers GHS-R1a surface density and constitutive PLC activity (agonist affinity and maximal response unchanged), at low ratios facilitates GHS-R1a surface trafficking; required for GHS-R1a-D1R complexes in neurons
evidence_type  signalling_assay
pmids          17229547;21903149;27129257
confidence     high
notes          cannot bind its CellChatDB partner (ghrelin) and acts only through GHS-R1a: loss_of_function under the decoy_membrane criterion of 2026-11-11 (round 4b). Ratio-dependent (dual) modulation of GHS-R1a not modelled by IsoChat. Nuclear relocation of GHS-R1a (17229547) not confirmed by the same group (21903149: ER retention, subcellular distribution unchanged). Non-binding of ghrelin from the cloning paper (8688086; full text not checked).
```

**Rule option considered and rejected.** *G1: "multipass receptor that loses only 1–2 TM helices → `decoy_membrane`"*,
i.e. a truncated GPCR is treated as a dominant negative.
- Scale: **155 human coding rows in 75 genes** move from `no_signal` to `decoy_membrane`. That is out of 551
  multipass-receptor `no_signal` rows in 154 genes (CD36 9, ADRA1A 7, NTSR2 6, ENTPD1 6, PTGIR 6, CD47 6, VIPR1 / VIPR2
  5, …). Mouse: 161 rows in 75 genes, including GRIA1/2, GABA-A and nicotinic subunits.
- Gold: no other row changes. CXCR3-B, CRH-R1d and mouse D2S keep all 7 helices.
- It would "fix" GHS-R1b only by calling an isoform that does not bind its ligand a ligand-binding decoy. **Rejected.**

**Effect.** Gold edit: human class 61 → 62 / 76, weight unchanged. No DB, mouse or UniProt-validation effect.

**Confidence.** High that `decoy_membrane` is the wrong class: the row's own note, the ER localisation and the structural
loss all point the same way. High on `loss_of_function`. The ghrelin-binding data of 8688086 were not checked.

---

### 13. Check: FGFR3-deltaTM and IL3RA SP2 (round-1 interface-module rule)

In both rows the only binding element that fails is `interface:partner`. Setting `binding_ok` = 1 on their M3 rows gives
exactly the gold class. Both meet the round-1 conditions: an overlapping binding domain intact (coverage ≥ 0.9 and
hmm_ratio ≥ 0.9), and at least 0.25 of the contacts kept.

**FGFR3-deltaTM (P22607-3; 11703096, Terada et al. 2001, verified).**
- *Structure.* aa 311–422 are missing (the IIIb/IIIc half of Ig III plus the TM), consistent with 806 → 694 aa.
  - Ig II (IPR013098, 151–246) is intact (1.0 / 1.0, 8/8 sites), and so is Ig I. Ig III (PF13927) keeps 0.55.
  - Interface: 36/48 contacts kept; the 12 lost lie in 311–347.
  - The other two failed elements, `transmembrane:1` and `domain:PF21165#1` (FGFR3_TM), are both membrane-anchor
    elements.
- *Under the rule.* Binding kept → SP kept → anchor lost → `decoy_soluble`, the gold class.
- *Paper.* The protein "was secreted, N-glycosylated, and dimerized by an intermolecular disulfide bond", and "FGF1 and
  FGF2 were able to bind" (cross-linking). So binding with Ig II plus half of Ig III is shown, if only qualitatively.
- *Caveat.* The authors read the loss of the IIIb half as a change in specificity ("may confer ... the ability to bind
  FGF2"). The rule's reason text "(reduced affinity)" is an assumption for this row.
- *Gold label.* `decoy_soluble` is correct by the standard applied to the other secreted, ligand-binding rows
  (PDGFRβ-336, CSF1R-306, CSF2RA; blocking not tested). Confidence medium is appropriate. The fix is class-level only,
  since the weight already agrees.

**IL3RA SP2 (P26951-2; 19109256, Chen et al. 2009, verified).**
- *Structure.* aa 22–100 are replaced by a single G.
  - The N-terminal domain (IPR040907) is lost; the cytokine-binding module (IPR015321, 109–205) is intact (1.0 / 1.0).
  - Interface with IL-3: 17/28 contacts kept, and every lost contact is in the N-terminal domain. The βc complex
    interface is 15/15.
  - SP, TM, WSXWS and Box1 are kept.
- *Under the rule.* `competent`, the gold class, which also fixes the weight (0 → 1).
- *Paper.* SP2 "lacks domain 1", "both mouse and human SP2 and SP1 can stimulate IL-3-dependent growth", and it activates
  Jak2/STAT5, Akt and Erk1/2. `competent` is right.
- *Wording points (optional).*
  - The abstract's binding-mode result ("mouse SP2 uses a different high affinity binding mode", from β(IL-3) mutants)
    concerns **mouse** SP2 with the mouse-specific βIL-3. The human row's `mechanism` ("... binding mode with betac")
    should either say so, or the human binding data should be confirmed in the full text (not read here).
  - SP2 binds with *high* affinity, so the round-1 element name "(reduced affinity)" is wrong for it. A neutral name is
    suggested: "partial interface on an intact binding module".
- *The rule's logic.* Neither point affects it. Both rows are cases of a whole module deleted with the remaining module
  intact, not of residues lost inside a module.

---

**Summary of this round**

| case | verdict | proposed change | gold effect (human, alone) | DB effect |
|---|---|---|---|---|
| RANK-c | (a) under the round-3 trap criterion; (a) translation (receptor trap unreachable) | row → `decoy_soluble`, confidence low, mechanism corrected (co-localisation, not association; cell-intrinsic, ligand-independent inhibition); optional spec line: retained receptors → `loss_of_function` (Mpl-tr, unscored) | 62/76 = 0.816 / 0.908 | none |
| GHS-R1b | (a) | spec: `decoy_membrane` requires ligand binding (shown, or untested with the module intact); non-binding dominant negatives → `loss_of_function`; row → `loss_of_function`, add PMIDs 21903149, 27129257 | 62/76 = 0.816 / 0.908 | none |
| FGFR3-deltaTM | (b), explained by the round-1 interface-module rule; gold right | none beyond round 1 | included in round 1 (0.842 / 0.934) | round 1 |
| IL3RA SP2 | (b), same rule; gold right | optional: mouse/human wording in `mechanism`; drop "(reduced affinity)" from the rule's element name | included in round 1 (0.842 / 0.934) | round 1 |
| rejected | — | R1 tail kept → retained (110 human rows / 60 genes; breaks FasTMDel); G1 truncated multipass → `decoy_membrane` (155 rows / 75 genes; contradicts non-binding) | — | — |

The two relabels together: human **class 63/76 = 0.829, weight 69/76 = 0.908**. The weight is unchanged because both rows
already agree on it. With all pending proposals of rounds 1–3 plus these two: **class 73/76 = 0.961, weight 75/76 =
0.987**; without the EPOR-T relabel, 72/76 = 0.947 and 74/76 = 0.974. These figures exclude round 4a. The class misses
left are IL15-SSP, NRP2 s9NRP2 and FAS FasDel2; IL15-SSP is also the only weight miss left. Mouse stays 1.00 / 1.00. This
is arithmetic on disjoint rows and must be confirmed by the final rebuild.

**All 15 human class disagreements** (`validation_gold_standard.tsv`, current build)

| case | round | verdict | proposed change | pending decision |
|---|---|---|---|---|
| IL15-SSP | 1 | (a) partly + blind spot | gold confidence high → medium, add 19696432; limitation in Methods; optional isoform-level `isoform_location` column in the secretion-mode spec (DB only) | whether to add the column; stays a class and weight miss |
| PRLR intermediate | 1 | (a) | row `competent` → `decoy_membrane` (+33772010), or a new `partial_signalling` class | option i vs ii |
| PRLR deltaS1 | 1 | (c) + (b) | interface-module rule in `build_m3` (`interface_module` 0.25, intact overlapping binding domain) | sign-off on rule and value; DB 161 human `no_signal` rows / 67 genes, mouse 37 / 27; rebuild |
| EPOR-T | 2 | (a), conditional | row `competent` → `decoy_membrane` (+8160019, 8573132), else `partial_signalling` | full texts of 8160019 / 8573132 |
| RANK-e5a | 2 | (a) | row `loss_of_function` → `competent` | NF-κB magnitudes (full text) |
| CRH-R1d | 2 | (b) | TM-window rule for partial helices (new M2 column `iso_window`); row PMIDs, confidence → high | sign-off; M2 rebuild; human 33 rows / 21 genes, mouse 16 / 16 |
| GH1 17.5K-hGH | 3 | (a) definitional | narrowed `trap_intracellular` criterion; row → `loss_of_function` (+10372722, 11707520, 12538635, 16491012) | adopt the criterion (editorial) |
| CLEC2D isoform 2 | 3 | (a) definitional; (c) | row → `loss_of_function`, `exon_structure` corrected; optional rule H + curated CLEC2D residues (never the residues alone) | criterion; H (`alt_exon_homology` 0.5; human 34 rows / 30 genes, mouse 19 / 17) |
| CLEC2D isoform 4 | 3 | (a) definitional | row → `loss_of_function` | criterion |
| NRP2 s9NRP2 | 4a | see round 4a | see round 4a | see round 4a |
| FAS FasDel2 | 4a | see round 4a | see round 4a | see round 4a |
| RANK-c | 4b | (a) | row → `decoy_soluble` (confidence low); optional spec line for retained receptors | `decoy_soluble` vs keeping trap (then a permanent miss, and the spec line / translation fix is needed) |
| GHS-R1b | 4b | (a) | `decoy_membrane` binding criterion; row → `loss_of_function` (+21903149, 27129257) | adopt the criterion (editorial); check D3nf and GPL short (unscored) |
| FGFR3-deltaTM | 4b (check) | (b), explained by PRLR deltaS1's rule | none beyond the interface-module rule | as PRLR deltaS1 |
| IL3RA SP2 | 4b (check) | (b), explained by PRLR deltaS1's rule | optional wording (mouse βIL-3; "(reduced affinity)") | as PRLR deltaS1 |

With rounds 4a and 4b, **all 15 misses have been reviewed once**. None of the variants evaluated in this round (R1, G1)
is recommended, so the rule changes still pending are the three of earlier rounds: the interface-module rule, the
TM-window rule and rule H. They can now be decided together and applied in one rebuild, with both validations rerun.

*AI-assisted curation:* the literature retrieval, quotes, sequence comparisons, counts and proposed edits in this round
were produced with AI assistance and have not been applied. The authors must check every PMID, quote and number before
anything enters the repository or the manuscript. In particular: the full texts of 17229547, 21903149, 27129257,
8688086, 11703096 and 19109256 were not read (abstracts only); the GFP tag position in 22824341 could not be determined;
and the human SP2 binding data in 19109256 need confirming.

---

## 2026-11-11 (round 4a): NRP2 s9NRP2, FAS FasDel2

State scored: unchanged (no rebuild since round 1): human **n = 76, class 61/76 = 0.803, weight 69/76 = 0.908**; mouse
**n = 11, 1.00 / 1.00**. The baseline was reproduced in memory as in rounds 2–3 (`build_m3(..., write=False)` +
`protein_class` identical to the M4 `rule_class` for all 9,458 human / 6,106 mouse coding-universe rows). Variants that
change M2 were evaluated with `build_m2(..., genes_subset=...)` in memory, with the relevant functions monkey-patched; an
unpatched full in-memory `build_m2` reproduces the row counts of `m2_elements.tsv.gz` (170,991 human / 109,141 mouse).
**Nothing was written to the DB or the repository.**

Both rows already agree **at the weight level** (`decoy_soluble` and `no_signal` both weigh 0). They are class-level
disagreements only.

**PMID check.** Gold PMIDs: 25752543 (NRP2; full text read, PMC4394031), 11112349 (cited in the NRP2 notes; abstract),
7533181 and 8648105 (FAS; abstracts read, full texts not accessible). All four describe the stated isoforms and the stated
experiments. **No wrong or mis-attributed PMID.** The FAS row's *class*, however, claims more than these papers show (case
10). Other primary papers fetched and used (abstracts): 9856463, 27720589, 20387901 (neuropilins); 9126929 (PMC2196280),
9360957, 10608899, 10875918 (Fas). UniProt data come from the repo cache (`uniprot.jsonl`); CellChatDB partners from
`resources/cellchatdb/CellChatDB.human.interaction.csv`.

---

### 9. NRP2 — "s9NRP2", O60462-6 (NRP2-206 / NRP2-218)

| | |
|---|---|
| gold | `class = decoy_soluble`, `expected = decoy_soluble`, confidence high, pmids 25752543 |
| rules | `no_signal`, "binding lost (domains)"; failed `transmembrane:1`, `domain:IPR000421#2` (b2), `domain:IPR000998#1` (MAM), `domain:IPR022579#1` (Neuropilin_C), `pirsr_site:DISULFID:28,…,592`, `cytoplasmic_tail:1` |
| verdict | **(c), caused by a DB bug.** The DB describes NRP2 with the UniProt entry of another gene (NELL2). So NRP2 has no interface, and its binding falls back to "all extracellular domains". With the correct entry, the existing paralog transfer gives NRP2 a SEMA3 interface, and s9NRP2 becomes `decoy_soluble`. **(b) rejected** for MAM: MAM is indeed not a ligand-binding module of neuropilins, but the domain fallback deliberately has no domain-type knowledge. The fix is the interface, not an exception list. |

**What the rules see.** s9NRP2 = NRP2 residues 1–547 + `VGCSWRPL` (555 aa; intron-9 read-through).
- Intact: signal peptide; a1 and a2 (CUB, IPR000859 #1/#2, coverage 1.0, hmm_ratio 1.0); b1 (FA58C IPR000421#1, 1.0/1.0);
  the CUB PIRSR Ca²⁺ sites.
- Partial: b2 (IPR000421#2, 433–592) has coverage 0.719 and hmm_ratio 0.767; the paper's own count is 114 of 159 residues.
  The PIRSR disulfide set keeps 11/12 (C592, the capping cysteine of b2, is lost).
- Lost: MAM (641–802), Neuropilin_C (852–931), TM and tail.

NRP2 has **no interface element**. Its `binding` category is therefore all six extracellular domains plus the PIRSR sets,
which gives "binding lost (domains)". NRP1's sNRP1 row is a hit only because NRP1 has an interface (14 residues from the
mouse Nrp1–Sema3a structure), and the interface decides.

**Why NRP2 has no interface: a DB bug.** `uniprot.jsonl` holds two reviewed entries under the symbol NRP2:
**Q99435 (NELL2, which lists "NRP2" as a synonym) comes first**, and O60462 (neuropilin-2) second.
`uniprot_reference_features`, `db._uniprot_entries` and `uniprot_isoform_statements` all take `entries[0]`. For NRP2 this
means:
1. The PDBe-KB cache has no record for O60462.
2. The paralog transfer (`gene_interfaces`, step 2) aligns mouse Nrp1 with the NELL2 sequence. Identity is 0.27, below
   `min_identity` 0.3, so the transfer fails.
3. Any curated NRP2 row in `binding_sites_curated.tsv` would be skipped ("canonical is Q99435, not O60462").
4. The UniProt features of NRP2 (Ca²⁺ binding sites) are not mapped.

The origin is `annotate.run_uniprot`. It attaches an entry to a symbol through a synonym hit even when another entry has
that symbol as its primary name, and the order of the search results then decides which entry comes first.

The same bug affects other genes. In these, `entries[0]` is a different gene although the right entry is in the cache:
- human: **CCR4 (→ NOCT), DMP1 (→ DMTF1), GAL (→ GCSAM), GJC1 (→ GJD3), KLK3 (→ KLKB1), NRP2 (→ NELL2), PSAP (→ MTCH1),
  PTH2 (→ PTRH2), SELP (→ SELENOP), SMO (→ SMOX)**;
- mouse: **Ccr4, Fpr2, Gjc1, Klk1, Klk8, Lepr (→ Leprot), Nmb (→ Gpnmb), Osm (→ Ccm2), Selp**;
- mouse Klk6 has only the Klk1 entry, so it needs a re-query.

GPR1 → CMKLR2, NCL, NPY6R and the mouse renames (Fasl → Faslg etc.) are the same protein and are not affected.

Through `db._uniprot_entries`, the wrong entry also sets the **secretion mode** of the uncurated genes (mode_source =
uniprot):
- human: GAL `membrane`, DMP1 `intracellular`, SMO `intracellular`, CCR4 `intracellular`, SELP `secreted_binding`,
  PSAP `membrane`;
- mouse: Ccr4 `intracellular`, Selp `secreted_binding`.

**Literature: which modules bind which ligand.**
- Parker et al. 2015, Structure 23:677 (PMID **25752543**, PMC4394031, doi 10.1016/j.str.2015.01.018), full text:
  - VEGF-C's furin-liberated C-terminal arginine binds the b1 pocket (Y299, T319, D323, S349, E351, T352, Y356). In the
    authors' words, "the b1 domain of Nrp2 is solely responsible for VEGF-C binding".
  - s9NRP2 contains a1, a2 and b1 "but only a portion of the coding sequence for the second coagulation factor domain
    (b2)": 114 of 159 residues, with three of the eight core β-strands missing.
  - The assays used the isoform's b1–b2′ fragment (residues 275–555 of O60462-6, cleaved after E457 in bacteria). It is
    a disulfide-linked dimer: the free C434 links the two chains, and residues 428–453 refold into a dimerising helix.
  - That fragment sequesters VEGF-C (IC50 250 nM, against 1.5 µM for monomeric b1). It does not affect VEGF-C binding to
    VEGFR3, and it reduces prostatosphere formation.
  - The full isoform was shown to be secreted from CHO cells.
  - So the gold class is supported **for VEGF-C**.
- Rossignol et al. 2000, Genomics 70:211 (PMID **11112349**): cloning of s9NRP2. NRP2a and NRP2b have identical
  ectodomains and divergent TM and cytoplasmic domains.
- Giger et al. 1998, Neuron 21:1079 (PMID **9856463**), abstract:
  - the CUB (a) and coagulation-factor (b) domains of NRP2 confer the specificity for Sema IV (= Sema3F);
  - in NRP1, a + b are necessary and sufficient for binding the Sema III sema domain, and b alone suffices for the
    Ig-basic domain and for VEGF;
  - no ligand needs the c (MAM) domain.
- Yelland & Djordjevic 2016, Structure 24:2008 (PMID **27720589**, PMC5104691): the NRP1 MAM domain is monomeric in
  solution and insufficient to drive dimerisation.
- Parker et al. 2010, Biochemistry 49:4068 (PMID **20387901**): the furin-processed Sema3F C-terminus binds the neuropilin
  b1 domain. The abstract does not say which paralog was used.

**Answers to the questions.**
- *Domains kept vs domains needed.* s9NRP2 keeps every module that any NRP2 ligand is known to need:
  - a1/a2, for the sema domain of the SEMA3s;
  - b1, the C-terminal-arginine pocket for VEGF-C/-D and for furin-processed SEMA3 tails.

  It lacks the C-terminal third of b2 and the MAM. VEGF-C does not need b2; whether SEMA3 binding needs it is untested.
- *Is requiring MAM wrong for neuropilins?* For ligand binding, yes (9856463). MAM is not even a dimerisation driver
  (27720589). But the "all extracellular domains" fallback is meant to be conservative when no interface exists, and
  domain-type exceptions would be special cases. The general fix is to give NRP2 its interface.
- *CellChatDB context.* In CellChatDB v2 the only partners of NRP2 are **SEMA3B/C/D/F/G**, through the receptor complexes
  NRP2_PLXNA1–4 and NRP1_NRP2. VEGF-C–NRP2 is not in the DB. The gold paper tests VEGF-C. Whether s9NRP2 binds SEMA3s is
  untested, although both sema-binding modules (a1/a2 and b1) are intact.

**Proposed fix U — choose the UniProt entry by primary gene name** (not applied). It is a bug fix, not a rule or threshold
change. Places: `annotate.run_uniprot` (at the source), or at read time in `matrices.uniprot_reference_features`,
`db._uniprot_entries` and `matrices.uniprot_isoform_statements`.

```python
# prefer the entry whose primary gene name is the symbol; use a synonym hit only when no such entry exists
E = r["entries"]
e = next((x for x in E if str(x.get("gene", "")).upper() == r["gene"].upper()), E[0])
```

At the source, the equivalent is: in `run_uniprot`, attach a synonym-only entry to a symbol only when no entry of the
batch has that symbol as its primary name. After the fix:
- re-query PDBe-KB for the corrected accessions (O60462, P16109, …) and UniProt for mouse Klk6;
- rebuild from `genes` (modes) onward.

**Effect of U, measured in memory.** Only the M2 part was measured (corrected UniProt features and interfaces). The
PDBe-KB cache has no records for the corrected accessions, so their own-structure interfaces are missing from this
estimate.
- NRP2 gets three new elements:
  - an interface "14 residues; PDB of the paralog Nrp1 (50% identity)", positions 39–255 in a1/a2 (the Sema3a contacts
    of the mouse Nrp1 structure; partner family: class-3 semaphorins);
  - a 23-residue complex interface (plexin contacts), which the class does not use;
  - the three Ca²⁺ binding sites of CUB2.
- s9NRP2 keeps 14/14 interface residues and becomes **`decoy_soluble`** ("membrane anchor lost, signal peptide and binding
  kept").
- CCR4 gains a paralog interface (from CCR5). DMP1, KLK3, SELP and SMO gain their UniProt motifs and sites. None of them
  changes class.
- Human coding rows: **3 rows, all NRP2**, all moving from `no_signal` to `decoy_soluble`:
  - s9NRP2 (NRP2-206/218);
  - the two NRP2b proteins: NRP2-201 = O60462-5 "B5" and NRP2-202 = O60462-4 "B0".
- Mouse: **0 rows**.
- Gold: human **class 61 → 62/76 (0.816); weight unchanged at 69/76**. Mouse stays 11/11.
- **The NRP2b side effect is wrong.** NRP2b is a membrane receptor (11112349). It becomes `decoy_soluble` because its own
  TM helix (837–859, TMbed) lies in the NRP2b-specific exon, and `preserve()` credits a predicted helix only when the
  protein shares at least one residue of the reference helix. Today these proteins are `no_signal` for an equally wrong
  reason (Neuropilin_C counted as binding, see N1). Their weight is 0 either way.
- Mode part: not estimated, it needs the rebuild. The 10 human genes carry 82 coding rows and the 10 mouse genes 18; this
  is the upper bound on mode-driven changes. Expected direction: GAL, DMP1 and PSAP → secreted; SELP → membrane; SMO and
  CCR4 → multipass membrane.

**Related general issues found here.** They are recorded for the rebuild review and not proposed in this round.
- *N1 — domains that straddle the TM counted as binding.*
  - The problem: `reference_elements` assigns `binding` (receptors) or `ligand_core` (ligands) to every domain that is not
    on the cytoplasmic side. This includes `mixed`-side domains that contain the TM helix, e.g. Neuropilin_C 852–931 (14
    extracellular, 23 TM and 43 cytoplasmic residues).
  - Reference elements affected: human 32 in 31 genes (Syndecan/Neurexin 6, TM_ErbB1 3, Notch JMTM 3, Neuropilin_C 2,
    IL9R_C 2, CD34/Podocalyxin 2, TNFR16_TM, BCMA, …); mouse 33.
  - Excluding them from `binding` / `ligand_core` changes human **26 rows in 11 genes**: `no_signal` → `decoy_soluble` 15,
    → `competent` 7, → `decoy_membrane` 4 (PODXL 6, HCST 4, TNFRSF12A 3, SDC1 3, NRP2b 2, CD34 2, CD74 2, …). Mouse:
    **17 rows in 4 genes**. **No gold row changes.**
  - It does not rescue s9NRP2: b2, MAM and the disulfide set still fail.
- *T — replaced TM helix.*
  - The change: credit a predicted helix that lies in the window between the shared residues flanking a reference helix
    that has no shared residue, provided the window is ≥ `tm_coverage` × the helix length (the round-2 `iso_window`
    condition).
  - Human: **30 rows in 17 genes**: `decoy_soluble` → `decoy_membrane` 21, → `competent` 8; `no_signal` → `competent` 1
    (FGFR4 6, NECTIN2 5, IL13RA1 3, NECTIN1 2, LTBR 2, …). Mouse: **22 rows in 15 genes**, including Nrp2 ×2. No gold
    row changes.
  - With U + T, NRP2b would become `decoy_membrane`, because its cytoplasmic tail is also replaced (tail coverage 0).
    Whether NRP2b signals classically was not reviewed.
  - The FGFR4 rows must be checked before T is considered.

**Proposed gold-row edits** (`gold_standard_receptors.tsv`, row "s9NRP2"; class unchanged):

```
exon_structure  intron 9 retention: aa 1-547 + 8 intron-encoded aa (VGCSWRPL), stop; a1, a2, b1 intact, b2 truncated (434-547 of 434-592; capping Cys592 lost); no MAM, TM or cytoplasmic region
notes           cloned in PMID 11112349. Binding / inhibition assays used the isoform's b1-b2' fragment (aa 275-555 of O60462-6, cleaved after E457; disulfide-linked dimer via C434); the full isoform was shown to be secreted from CHO cells. Tested ligand: VEGF-C (b1 pocket), which is not a CellChatDB partner of NRP2; binding of the CellChatDB partners SEMA3B/C/D/F/G not tested, but the sema-binding a1/a2 and b1 modules (9856463) are intact.
```

*Optional (d)*, not needed once U is applied: curated NRP2 binding residues. Without U, `curated_binding_sites` would skip
them silently, so **U must come first**.

**Confidence.**
- High on the bug, and on s9NRP2 keeping the ligand-binding modules (direct structural data).
- Medium that the transferred Sema3a-contact residues are the right proxy for SEMA3B–G. This is a paralog transfer at 50%
  identity, as the existing design does for 297 human genes.
- Low to medium on the NRP2b and mode side effects until the rebuild.

---

### 10. FAS — "FasDel2 (soluble Fas variant D)", P25445-2 (FAS-210 / FAS-211)

| | |
|---|---|
| gold | `class = decoy_soluble`, `expected = decoy_soluble`, confidence medium, pmids 7533181;8648105. The row's own note: "inhibitory mechanism does not require the ligand-binding CRD2-3 (likely via the N-terminal pre-ligand assembly region)" |
| rules | `no_signal`, "binding lost (domains)"; failed `transmembrane:1`, `domain:IPR001368#1` (CRDs), `domain:IPR000488#1` (death domain) |
| verdict | **(a)**: `decoy_soluble` means "binds ligand and blocks signalling" (GOLD_STANDARD_SPEC). FasDel2 lacks every known FasL contact and the CRDs that FasL needs; it inhibits by associating with membrane Fas. The rules' "binding lost" is the correct reading of the FASLG–FAS interaction. **(b) rejected**: the round-1 interface-module rule does not apply, and no domain-repeat tolerance reaches this protein without large side effects. |

**What the rules see.** P25445-2 = FAS residues 1–65 + 38 frameshift residues (103 aa). It keeps the signal peptide (1–25)
and mature residues 26–65.
- The three CRDs form **one** domain element: IPR001368#1, 39–167. PF00020, PS50050, SM00208 and the whole-ectodomain
  model cd10579 cluster together.
- FasDel2 keeps 27/129 residues of it (**0.209**), with hmm_ratio **0.0** (no CRD signature matches the isoform) and 7/12
  CDD sites.
- By the UniProt disulfides it keeps **no complete CRD**. The disulfides are CRD1 59–73 and 63–82; CRD2 85–101, 104–119 and
  107–127; CRD3 129–143, 146–157 and 149–165. CRD1 is cut after P65, so C59 and C63 lose their partners C73 and C82.
- FAS has no FASLG interface in the DB. PDBe-KB returns contacts only with FAS itself (death domain), FADD, calmodulin and
  antibodies.

Binding therefore rests on the domain element, which fails, so the call is `no_signal`.

FasDel2 is carried only by **NMD-annotated Ensembl transcripts (FAS-210, FAS-211)**, so its M4 class is `non_coding`
whatever the rules say. The miss affects only the validation score, not IsoChat's DB.

**Literature.**
- Cascino et al. 1995, J Immunol 154:2706 (PMID **7533181**): FasDel2 was cloned together with FasTMDel and FasDel3 and
  expressed in COS cells. Immunocytochemistry and apoptosis-inhibition data "suggest" soluble, functional proteins.
- Papoff et al. 1996, J Immunol 156:4622 (PMID **8648105**):
  - all five soluble variants are secreted and block apoptosis induced by an agonistic antibody or by FasL;
  - the activity "can be assigned to the first 49 amino acids of the mature protein", the only region shared by all of
    them;
  - the paper's numbering assumes a 16-aa signal peptide, so mature 1–49 = precursor 17–65, which is exactly FasDel2's
    shared part;
  - the abstract does not say whether FasDel2 binds FasL, and the full text was not accessible.
- Papoff et al. 1999, J Biol Chem 274:38241 (PMID **10608899**): an oligomerisation domain in the N-terminal extracellular
  region, independent of ligand and of the death domain and "conserved among all soluble CD95 variants". It mediates:
  - homo-oligomerisation of the receptor and of the soluble variants;
  - hetero-oligomerisation of the receptor with the soluble variants.

  The authors offer this as the mechanism of apoptosis inhibition.
- Siegel et al. 2000, Science 288:2354 (PMID **10875918**): Fas preassociates through a specific extracellular region,
  independent of ligand. This preassociation is required for signalling and for dominant interference.
- Orlinick et al. 1997, J Biol Chem 272:28889 (PMID **9360957**): in Fas/TNFR1 chimeras, "each cysteine-rich domain of Fas
  was found to be required for interaction with the Fas ligand". The CRD1 mutation C66R (C82 in UniProt numbering)
  abolishes ligand binding.
- Starling et al. 1997, J Exp Med 185:1487 (PMID **9126929**, PMC2196280), serine-scanning of Fas-Ig:
  - R86S and R87S (CRD2) abolish FasL binding;
  - K84S, L90S, E93S (CRD2) and H126S (CRD3) reduce it;
  - K78S and H95S have no effect.

  The paper's numbering is UniProt − 16, checked against the sequence: K100, R102, R103, L106, E109, H142. FasDel2 keeps
  none of these residues.

**Answers to the questions.**
- *Which CRDs does it keep?* None completely: half of CRD1 (up to P65), and nothing of CRD2–3.
- *Is losing part of a CRD fatal for binding?*
  - For FasL binding, yes, and FasDel2 loses more than part of one: all three CRDs are required (9360957), and all mapped
    contacts are in CRD2–3 (9126929).
  - The "binding" behind the gold label is binding to **Fas itself**, a receptor–receptor association (10608899), not to
    FasL. FasDel2 is a soluble receptor-directed inhibitor, not a ligand decoy.
  - It acts on the receptor, and the isoform's own FASLG–FAS interaction is lost.
  - This is the soluble counterpart of round 4b's non-binding dominant negatives (GHS-R1b).
- *Round-1 interface-module rule?* It does not apply: there is no FASLG interface. Even with the curated FASLG residues
  below, FasDel2 keeps 0/6 residues (< 0.25) and no binding domain is intact, so it stays `no_signal`.
- *Domain-repeat tolerance?*
  - A rule "the CRD element is kept if at least one intact repeat remains" does not reach FasDel2 (no intact CRD,
    hmm_ratio 0).
  - The loosest version that does reach it counts a binding / ligand_core domain as kept at coverage ≥ 0.2, whatever its
    HMM and sites (FasDel2: 0.209).
  - That version changes **531 human coding rows in 220 genes** (5.6% of 9,458), all from `no_signal`: → competent 409,
    → decoy_soluble 78, → trap_intracellular 25, → decoy_membrane 19.
  - Gold: class 61 → 62 (FasDel2 and FGFR3-deltaTM fixed, TSLP sfTSLP broken), and **weight 69 → 68** (GH1 17.5K-hGH →
    `competent`).
  - The other TNFRSF gold rows do not move: EDA-A2, FasTMDel, delta6-TNFR1, DS-TNFR2, RANK-c and RANK-e5a.
  - **Rejected.**

**Proposed change — spec line plus gold row.** This is the `decoy_soluble` analogue of round 4b's `decoy_membrane`
criterion. *`decoy_soluble` requires ligand binding: either shown, or untested with the ligand-binding module intact.
Soluble fragments that inhibit without that module are `loss_of_function` for the ligand–receptor pair, with the
trans-dominant effect recorded in `notes`.*

Applied to every gold `decoy_soluble` row, the criterion relabels **only FasDel2** among scored rows. All others show
ligand binding, or keep the whole ectodomain while tested only in signalling assays (FasTMDel, DS-TNFR2, gp130-RAPS).
Among unscored rows it would also relabel herstatin (ERBB2), which binds HER2, not a ligand.

Row (`gold_standard_receptors.tsv`, "FasDel2"):

```
exon_structure  exon skipping with frameshift: aa 1-65 (signal peptide + first 40 mature aa; CRD1 cut after P65) + 38 novel aa, stop (103 aa); CRD2, CRD3, TM and death domain absent
class           loss_of_function
mechanism       secreted N-terminal Fas fragment without the FasL-binding CRD2-3; blocks FasL- and agonistic-antibody-induced apoptosis through the N-terminal ligand-independent oligomerisation region that associates with membrane Fas, not by sequestering FasL
evidence_type   signalling_assay,binding
pmids           7533181;8648105;10608899
confidence      medium
notes           cannot bind FASLG: all three CRDs are required (9360957) and all mapped FasL contacts (K100, R102, R103, L106, E109, H142, UniProt numbering) lie in CRD2-3 (9126929); FasL binding of FasDel2 itself not reported in the abstracts. Inhibition is receptor-directed (homo/hetero-oligomerisation with membrane Fas, 10608899; preassociation, 10875918), i.e. trans-dominant on the receptor, not a ligand decoy (decoy_soluble criterion of round 4a). Activity region = first 49 mature aa in the papers' 16-aa-signal numbering = precursor 17-65. Ensembl carries this protein only on NMD transcripts (FAS-210, FAS-211). Related variants FasDel3/B/C = P25445-3/-4/-5.
```

Alternative (editorial): keep `decoy_soluble`, and report receptor-directed soluble inhibitors as a blind spot of the class
system. FasDel2 then stays a permanent class miss.

**Optional (d), DB only:** curated FASLG residues in `binding_sites_curated.tsv`, so that FAS binding rests on the mapped
contacts instead of the merged CRD element:

```
FAS	P25445	FASLG	K100,R102,R103,L106,E109,H142	Serine-scanning mutagenesis of Fas-Ig: R86S / R87S (CRD2) abolish FasL binding (ELISA, BIAcore, inhibition of FasL-induced Jurkat apoptosis); K84S, L90S, E93S (CRD2) and H126S (CRD3) reduce it; paper numbering = UniProt - 16	9126929;9360957	CRD1 is also required (Fas/TNFR1 chimeras; C66R = C82 abolishes binding, 9360957) but contributes no mapped contact; residues checked against the P25445 sequence; FASLG is the only CellChatDB partner of FAS
```

Effect, from an in-memory M2 rebuild of FAS:
- **no class change** in any of the 15 coding FAS proteins;
- FasTMDel keeps 6/6, FasDel2 0/6;
- two proteins keep 5/6 and are rescued by the "same domain models" branch;
- gold unchanged.

The row is not needed for the gold stand
ard (the relabel decides the row); it only makes the FAS binding call rest on mapped contacts.

*(The end of case 10 and the summary below were completed by hand on 2026-11-11: the agent's append stopped
mid-sentence.)*

**Summary of this round**

| case | verdict | proposed change | gold effect (human, alone) | DB effect |
|---|---|---|---|---|
| NRP2 s9NRP2 | (c): DB bug, NRP2 described by the UniProt entry of NELL2 (`entries[0]`) | **fix U** in `annotate.run_uniprot` / every `entries[0]` reader: take the reviewed entry whose primary gene name is the symbol (synonym hits only as a fallback); NRP2 then gets a 14-residue a1/a2 interface by paralog transfer | 62/76 | M2: 3 human coding rows (all NRP2; NRP2b would become decoy_soluble, wrong: its TM helix is not credited, check after the fix); the same bug in 10 human + 9 mouse genes (CCR4, DMP1, GAL, GJC1, KLK3, NRP2, PSAP, PTH2, SELP, SMO, ...), 8 of them with wrong secretion modes -> measurable only after a rebuild |
| FAS FasDel2 | (a): no FasL contact kept, inhibits through membrane Fas | row -> `loss_of_function` (+ PMID 10608899); spec: `decoy_soluble` requires ligand binding (mirrors round 4b's `decoy_membrane` criterion); optional curated FASLG residues (no class change) | 62/76 | none |

**State after all rounds (15 of 15 misses reviewed).** Open decisions for the authors, all applied together before the
rules are frozen: gold relabels (PRLR intermediate, EPOR-T, RANK-e5a, GH1 17.5K, CLEC2D 2/4, RANK-c, GHS-R1b, FasDel2;
IL15-SSP confidence), spec criteria (trap = intact protein retained for a topogenic reason; decoys require ligand
binding), rule changes (partial interface, TM window, homologous exon "H"), and the UniProt entry bug (fix U, a bug fix,
not a rule). Scores are to be recomputed by the rebuild, not by the arithmetic of the individual rounds.

**AI-assisted curation.** Literature retrieval, quotes and proposals in this round were produced with AI assistance and
must be checked by the authors before anything is applied.

---

## 2026-11-12: authors' decisions

Source: `Decision sheet.docx` (version 2026-11-11, filled by the authors). Every A/B/D item was accepted except A3
(rejected), D3 (deferred), D8 (dropped) and D13 (accepted pending a check). Curation files were edited on 2026-11-12;
code items are left to the code changes (not applied here). Nothing takes effect before the rebuild (notebooks 3 §4 → 4 → 5).

**A · Specification (`GOLD_STANDARD_SPEC.md`)**

| item | decision | applied |
|---|---|---|
| A1 decoys must bind the ligand | agreed (2026-11-11) | already in the spec (decoy criterion) |
| A2 `trap_intracellular` = intact (or untested) protein retained for a topogenic reason; misfolded / non-binding retained isoforms = `loss_of_function` | accept | trap criterion added after the decoy criterion, dated 2026-11-12; class-table line points to it |
| A3 retained receptors = `loss_of_function` | **rejected** ("directly contradicts A2") | the trap criterion is written for ligands **and** receptors: a receptor intact except for the lost signal peptide / signal anchor is `trap_intracellular` by design; one that also lost binding or its signalling module is `loss_of_function`. Left to the code: the rules must be able to call a receptor `trap_intracellular` (today they never do, see round 4b) |

**B · Gold rows** (`gold_standard_receptors.tsv`, `gold_standard_ligands.tsv`; text as proposed in rounds 1–4b; every
changed row's `notes` ends with "relabelled / edited 2026-11-12 after the miss review (gold_standard_misses_review.md)")

| item | decision | applied |
|---|---|---|
| B1 PRLR intermediate (P16471-5) | accept | `competent` → `decoy_membrane`; mechanism, notes; + 33772010 |
| B2 EPOR-T (P19235-3) | accept | `competent` → `decoy_membrane`; mechanism, notes; + 8160019; 8573132; note "EPOR-Tph = P19235-3 to be confirmed from the full texts" (check still open) |
| B3 RANK-e5a (Q9Y6Q6-6) | accept | `loss_of_function` → `competent`; exon_structure exact (aa 143-157 → C); mechanism, notes (NF-κB magnitudes unchecked) |
| B4 GH1 17.5K-hGH (P01241-5) | accept | `trap_intracellular` → `loss_of_function`; mechanism, notes; + 10372722; 11707520; 12538635; 16491012 |
| B5 CLEC2D isoform 2 (Q9UHP7-3) | accept | `trap_intracellular` → `loss_of_function`; exon_structure corrected (splice-site use within exon 4 + frameshift); mechanism, notes |
| B6 CLEC2D isoform 4 (Q9UHP7-5) | accept | `trap_intracellular` → `loss_of_function`; exon_structure, mechanism, notes |
| B7 RANK-c (Q9Y6Q6-2) | accept | `trap_intracellular` → `decoy_soluble`, confidence low; mechanism corrected (co-localisation; cell-intrinsic inhibition); spec notes the `low` exception |
| B8 GHS-R1b (Q92847-2) | accept | `decoy_membrane` → `loss_of_function`; mechanism, notes; + 21903149; 27129257 |
| B9 FasDel2 (P25445-2) | accept | `decoy_soluble` → `loss_of_function`; full round-4a row (exon_structure, mechanism, evidence_type, notes); + 10608899 |
| B10 IL15-SSP (P40933-2) | accept | class kept; confidence high → medium; + 19696432; notes extended (known blind spot). Limitation sentence for Methods still to write |
| B11 CRH-R1d (P34998-4) | accept | class kept; exon_structure, mechanism, notes; + 18772229; 19006179; 20083850; confidence → high |
| B12 IL3RA SP2 (P26951-2) | accept | mechanism: binding-mode result marked as mouse data. Left to the code: drop "(reduced affinity)" from the C1 element name |

Not in the sheet and not applied: the s9NRP2 row edits of round 4a (exon_structure, notes; class unchanged).

**C · Rule changes: all accepted, all left to the code**

| item | decision | to do in code |
|---|---|---|
| C1 partial binding interface | accept, `interface_module` = 0.25 | `build_m3` interface rescue; report threshold sensitivity |
| C2 partial TM helix | accept | `element_ok` same-length window, new M2 column `iso_window` |
| C3 homologous exon H | accept (with D1) | `element_ok` alternative-exon branch and `build_m3` rescue, `alt_exon_homology` 0.5 |
| C4 enzyme cofactors by catalytic core | accept | PORCN: catalytic core (His341, MBOAT, TM helices, Wnt pocket; 35831507); check Porcn-220 |
| C5 cofactors get their ligand as partner | accept | `cellchat_partners`; partner list from the literature where needed (BMP3 → ACVR2B); check PDB 9R3S |
| C6 interface transfer without reviewed UniProt | accept | `gene_interfaces` / `build_m2` Ensembl fallback + location exception H2-Bl -209 / -210 (12902470) |
| C7 integrin α β-propeller | accept, **prefer (b)** | paralog interface from α6β1–laminin-511 (34188035; recheck PDBe-KB for P23229); (a) only if unreachable |
| C8 LoF translations cut at first stop | accept | translate `protein_coding_LoF` models up to the first stop |
| A3 note | (see A) | allow a receptor `trap_intracellular` call when only SP / signal anchor is lost and binding + signalling module are kept |

**D · Curated database evidence (`binding_sites_curated.tsv`)**

| item | decision | applied |
|---|---|---|
| D1 CLEC2D residues (21572041) | accept (with C3) | row added: KLRB1, Y165,N167,K169,R175,R180,K181, checked against human canonical Q9UHP7 (191 aa, Ensembl ENSP00000290855, same md5); note: use only with rule H |
| D2 FAS–FASLG residues | accept | round-4a row appended verbatim (K100,R102,R103,L106,E109,H142; checked against P25445) |
| D3 isoform-level location column | **deferred** (after the MVP) | nothing |
| D4 NPNT | accept (incl. Npnt-206 downgrade) | row already present |
| D5 TNC | accept | row already present; note already states RVD in mouse and the unmapped partners |
| D6 PORCN: no row | accept | — (C4) |
| D7 TNFRSF12A | accept | row already present. Open (authors' note): whether Tnfrsf12a-204 is the main mouse Fn14 protein — no information found yet; check before the rebuild |
| D8 CLSTN3 | **dropped** ("we cannot trust the papers") | no row |
| D9 ITGA7, D10 H2-Bl, D11 LTBP1: no row | accept | — (C7, C6, C5) |
| D12 FREM1 | accept | row already present; note already states the weak in-vivo evidence |
| D13 TULP1 | accept **pending** the check of Fig. 4A of 20978472 | row kept; note appended "Positions mapped from sequence; Fig. 4A to be checked" |
| D14 BMP3, D15 CD1D2, D16 H2-T10: no row | accept | — |

**Scored development set after B1–B12** (`validation_gold_standard.tsv` of the current build joined with the edited
rows; human + mouse, `structure_can_tell` and in DB; n = 87, unchanged): by gold class competent 36, membrane_only 3,
secreted_only 1, decoy_soluble 21, soluble_agonist 2, decoy_membrane 13, loss_of_function 7, trap_intracellular 4; by
expected class competent 40, decoy_soluble 23, decoy_membrane 13, no_signal 7, trap_intracellular 4. The nine relabelled
rows (B1–B9) all agree with the current calls, so class agreement on the current build would be 81/87 (human 70/76),
before any rule change; the rebuild decides.
