# Negative / excluded candidates — consolidated log

Per-gene reasoning for candidates that were *checked but not kept* during HO1 and HO2 held-out-set
curation (literature leads that turned out not to fit a class, were ambiguous, already covered, or
otherwise excluded). Consolidated here, read-only, in case any of these are worth a second look later
(e.g. if the class criteria change again, or a borderline call deserves revisiting). Source batch logs
are archived in `archive/ho1_batches/` and `archive/ho2_batches/`; this file losslessly concatenates
their prose, grouped by round.

---

## HO1 (first held-out set, 2026-11-13)

### heldout_b1.md

# Held-out batch b1: curation log (2026-11-13)

Curated blind to the IsoChat calls (I did not open `resources/isochat_db/**`, the review logs, dev additions or the other batches). AI-assisted; the authors still need to check it.
Sources: PubMed abstracts and PMC full text where available, plus UniProt REST (isoform lengths and VAR_SEQ). One WebSearch was used for each of two questions: the CB1 variant pharmacology, and the GR-Delta313-338 result.
I set the class from the papers, not from `class_hint`. I applied the decoy and trap criteria from GOLD_STANDARD_SPEC.md.
Result: **17 kept, 14 skipped** out of 31 candidates.
Kept rows by class: competent 10, decoy_soluble 1, secreted_only 3, loss_of_function 3.

| cand_id | decision | class / reason |
|---|---|---|
| H001 | kept | competent (medium). The y0z0 agrin plasmid was overexpressed and drove chondrogenesis in vitro and in vivo, and the effect needed both LRP4 and alpha-DG (26290588, PMC full text). The plasmid's species and its N-terminal form are not stated. |
| H002 | kept | decoy_soluble (high). sALCAM is secreted and binds ALCAM. It blocks ALCAM homophilic binding and ALCAM's endothelial effects (15496415). CD6 binding was not tested, but the V1 domain is intact. |
| H003 | skipped | The cited papers are gene-level CD147 studies (e.g. 11688976, 11943775) and do not name or compare isoforms. UniProt gives the general BSG function to the predominant short form, so the isoform identity cannot be verified from the papers. |
| H004 | skipped | Same isoform as H003. The statement is a microbial receptor function (P. falciparum RH5), not cell-cell signalling. |
| H005 | skipped | Same isoform as H003. The statement is a microbial entry function (HCMV), not cell-cell signalling. |
| H006 | skipped | 37166307 tests measles H-protein-triggered fusion through CADM1/2. That is a viral function, the isoform is not compared, and CADM signalling was not tested. |
| H007 | kept | loss_of_function (medium). CD28i lacks the exon-2 ligand-binding domain (B7 motif). It only amplifies CD28 and CD40L signals by association (11877290, 15067037 full text). It cannot bind B7, so it is not a decoy. |
| H008 | skipped | CD74 p41 was tested only for antiviral and cathepsin activity (32855215). Its MIF/APP receptor behaviour was not tested. |
| H009 | kept | competent (medium). CB1a was expressed and tested in binding and GTPgammaS assays (15620723), in CHO pharmacology (18761332) and in autaptic neurons (22014238). The papers disagree on 2-AG pharmacology. |
| H010 | kept | competent (medium). CB1b has the same evidence as H009. |
| H011 | kept | competent (high). ER46 comes from a separate transcript (exon 1E to exon 2). It binds estradiol, transactivates where AF-2 dominates and drives membrane eNOS signalling (10970861, 21937726). |
| H012 | kept | loss_of_function (medium). Alarin does not bind galanin receptors (20880399), and its vasoactivity is independent of galanin receptors (17535903). The cited paper 23537644 covers antimicrobial activity only, so it was not used. |
| H013 | kept | competent (high). EAA3a forms functional kainate-gated homomeric and heteromeric channels with high-affinity kainate binding (8589992). |
| H014 | kept | secreted_only (medium). In 16366734 (PMC full text), the alternatively spliced soluble HLA-G secreted by 221-sG cells is internalised through KIR2DL4. The signalling assays used a recombinant single-chain sHLA-G. The other cited PMIDs either do not specify the isoform in the abstract or use membrane/homodimer HLA-G, so they were not cited. |
| H015 | kept | competent (high). FXRalpha2(-) shows ligand-induced transactivation (23928191). |
| H016 | kept | competent (high). FXRalpha1(+) shows ligand-induced transactivation (23928191). Q96RI1-1 is not the UniProt displayed isoform; the canonical one is Q96RI1-3. |
| H017 | kept | competent (high). FXRalpha1(-) is the most active isoform (23928191). 26888176 is a mutation paper and was not used. |
| H018 | kept | competent (medium). GR-Delta313-338 keeps transactivation and transrepression (20484466). The isoform is named in the abstract, but the result comes from the UniProt annotation and the authors' conference abstract; I did not read the full text. |
| H019 | skipped | GR-alphaB is an alternative-initiation product of the GR-alpha mRNA, with no separate transcript. |
| H020 | skipped | GR-alphaC1: alternative initiation (no separate transcript). |
| H021 | skipped | GR-alphaC2: alternative initiation (no separate transcript). |
| H022 | skipped | GR-alphaC3: alternative initiation (no separate transcript). |
| H023 | skipped | GR-alphaD1: alternative initiation (no separate transcript). |
| H024 | skipped | GR-alphaD2: alternative initiation (no separate transcript). |
| H025 | skipped | GR-alphaD3: alternative initiation (no separate transcript). |
| H026 | kept | secreted_only (high). RAET1G2 is a TM-less splice form that is secreted from cells, and the secreted protein downregulates NKG2D (19223974, found by PubMed search). The cited 18544572 does not state the RAET1G2 claim in its abstract. |
| H027 | kept | secreted_only (medium). RAET1G3 is a soluble splice variant. The soluble protein downregulates NKG2D, and the plate-bound protein induces NK IFN-gamma (18544572, abstract only). |
| H028 | kept | competent (medium). Lasso, a TENM2 splice variant, binds LPH1 and triggers Ca2+ signalling (21724987). The experiments were in rat (PMC full text empty, so abstract only), and the human isoform mapping is a UniProt curator inference. |
| H029 | skipped | TGase-S was tested only for intracellular cytotoxicity and oligomerisation (17116873). Its interaction with ADGRG1, its secretion and its receptor signalling were not tested, so no class applies. |
| H030 | kept | loss_of_function (high). GR-beta does not bind dexamethasone or RU38486 and is inactive on its own. It acts as a dominant negative without binding ligand (7769088, 8621628, 20484466). |
| H031 | skipped | The cited papers test proteolytically shed or recombinant sIL-11R ectodomain (26876177, 30279168), not the spliced HCR2 isoform. A PubMed search found no primary paper on a spliced soluble IL11RA. |

Notes
- target_file follows `resources/annotation/homo_sapiens/cellchat_roles.tsv`.
- All PMIDs in the TSV were fetched from PubMed (title and abstract), and the isoform is named in each. Where the claim is not stated in the abstract (20484466 for H018), confidence is medium and the reason is in `notes`.
- Rows come from rodent experiments where noted (H012, H028). They are kept on the human isoform accession given in the candidate file.
- Two web fetches failed: the FEBS Lett full text for 15620723 and a Europe PMC query, which hit a client error and then a rate limit.

### heldout_b2.md

# Held-out batch b2: curation log (2026-11-13)

Curated blind to IsoChat calls. AI-assisted, to be checked by the authors. Sources: the PMIDs cited in `candidates_b2.tsv`.
Metadata and abstracts came from PubMed, full text from PMC where it was available (19244107). UniProt REST was used for
isoform accessions, VAR_SEQ, lengths and the MANE-Select mapping. Classes follow GOLD_STANDARD_SPEC.md (decoy and trap criteria).
Output: `heldout_b2.tsv` has 20 rows covering 21 cand_ids (12 competent, 8 loss_of_function). 10 cand_ids were skipped.

| cand_id | decision | class / reason |
|---|---|---|
| H032 | kept | loss_of_function: LBD-less, so DHT does not induce it and casodex does not block it (ligand-independent). high |
| H033 | kept | loss_of_function: LBD-less, active on a reporter without androgen. medium, because the DHT response was tested only for AR3 |
| H034 | kept | competent: binding is identical; cAMP potency is 100x lower but maximal cAMP is the same; no Ca2+ response. Decided from the paper, not from UniProt's "non-functional" |
| H035 | kept | loss_of_function: the abstract states the protein has no GAD activity. medium (no full text) |
| H036 | skipped | not tested. The abstract says "unknown function" (possible pseudogene). There is no PMC text, so the inactivity claim could not be verified |
| H037 | skipped | not tested. The paper covers cloning and tissue distribution only; "lacks catalytic activity" is a sequence inference |
| H038 | kept | competent: reaches the surface and inhibits NK/CTL lysis |
| H039 | kept | competent (same paper and assays) |
| H040 | kept | competent (same paper and assays) |
| H041 | kept | loss_of_function: no glycine uptake in COS-7 |
| H042 | kept | loss_of_function: no glycine uptake in COS-7 |
| H043 | skipped | canonical. Alpha-1 is the MANE-Select isoform (UniProt displays alpha-2) and the classical T3 receptor; no alternative-isoform test |
| H044 | skipped | not verifiable. The abstract of 22775292 (crystal structure, SNP variants) does not mention splice isoforms, and the full text is not accessible |
| H045 | skipped | as H044; also, isoform 3 is the MANE-Select isoform |
| H046 | kept | competent: basigin-2 (HAb18G/CD147) binds CypA (co-IP, SPR). medium, binding only |
| H047 | kept (merged) | same isoform and CypA-binding claim as H046; 11353871 added to that row |
| H048 | skipped | virus-entry statement (no spike binding); no CellChat-partner signalling tested |
| H049 | skipped | virus-entry statement (measles via CypB); no CellChat-partner signalling tested |
| H050 | kept | loss_of_function: does not bind alpha-BTX and is not integrated into functional AChRs; not a decoy |
| H051 | kept | competent: CX3CL1 binding, Ca2+ flux and chemotaxis (more sensitive) |
| H052 | kept | competent (same paper and assays) |
| H053 | skipped | only secretion was shown (60 kDa in medium). Ligand binding and antagonism were not tested, and domain III is truncated (ends at aa 405), so the decoy criterion cannot be applied |
| H054 | kept | competent: recombinant Gal-9delta5/ecalectin attracts eosinophils and is anti-angiogenic in vitro and in vivo |
| H055 | skipped | the UniProt sequence of GR-P is "Not described" (cannot be mapped by sequence). The abstract shows only augmentation of GRalpha; GR-P's own ligand binding and activity are not reported (no full text) |
| H056 | kept | competent: homophilic binding and ITIM signalling are retained; the anti-apoptotic signal is lost |
| H057 | kept | competent: ligand-dependent activator and trans-repressor. Has a separate promoter, so it is not an alternative-translation-only isoform |
| H058 | kept | loss_of_function: ER-retained, no serotonin uptake (altered C-terminal TM, so not a trap) |
| H059 | kept | loss_of_function: truncated (C-terminal TMs lost) and retained intracellularly. medium, localization only |
| H060 | kept | competent: Na+/Cl- dependent glycine uptake, Km similar to GlyT-1c |
| H061 | kept | competent: ligand binding and PLC as for TPalpha; inhibits adenylyl cyclase |
| H062 | skipped | canonical. TMIGD3 i1 is the MANE-Select isoform. The paper tests only cell-autonomous NF-kB suppression, not the ligand response |

Notes: target_file follows the CellChatDB role (PECAM1 is ligand and receptor; it is filed under receptors because the change is in the cytoplasmic signalling tail).
Failed fetches: the JBC full text for 10671565 and the AJP-Renal full text for 12527552 (client error). No WebSearch was used.

### heldout_b3.md

# Held-out batch b3 — curation log (2026-11-13)

Curated blind to IsoChat's calls (no `resources/isochat_db/**`, no review logs, no other batches' outputs).
Sources: the primary papers cited in `candidates_b3.tsv` (PubMed / PMC full text where available), UniProtKB
`ALTERNATIVE PRODUCTS` / `VAR_SEQ` for isoform accessions and lengths, `cellchat_roles.tsv` for the role.
Class hints in the candidate file were ignored; every class was decided from the paper against
`GOLD_STANDARD_SPEC.md` (decoy criterion, trap criterion).

Kept 19 / 21, skipped 2.

| cand_id | decision | why |
|---|---|---|
| H092 | **skipped** | PTHrP nuclear forms come from alternative translation initiation at downstream non-AUG codons on the same mRNA, not from an alternative transcript/exon structure (the candidate says so itself), and the nucleolar localisation was shown with engineered constructs (ATG→ATC, added glycosylation site). No isoform to map by protein sequence. |
| H093 | **skipped** | Only GFP chimeras of the exon-5 (Eb) precursor were localised; nuclear/nucleolar signal was seen even with the signal peptide present, and neither secretion nor any signalling readout of the isoform protein was tested. Not enough for `trap_intracellular` (retention of the actual isoform not shown) and nothing else was tested. |
| H094 | kept — `decoy_soluble` | Recombinant soluble four-CRD CD40 (exon 6 skipped) binds membrane CD154 and inhibits CD154-induced RANTES secretion. Matches UniProt isoform II (P25942-2, 203 aa: aa 166-203 replaced, 204-277 missing). |
| H095 | kept — `decoy_soluble` | Same paper: the three-CRD soluble isoform (exon 5 skipped) also binds membrane CD154 and inhibits RANTES secretion. No UniProt isoform. |
| H096 | kept — `loss_of_function` | The two-CRD isoform (exons 5+6 skipped) was tested for binding and did **not** bind CD154; per the decoy criterion an isoform that does not bind the ligand is not a decoy. Negative control row. |
| H097 | kept — `loss_of_function` | Full text (McElvaine & Mayo 2006, Fig. 10): membranes from cells expressing only the truncated receptor show no cold-GHRH-competable binding, and the truncated receptor gives no cAMP response; it inhibits only via complex formation with the full-length receptor. Dominant-negative without ligand binding → `loss_of_function`, not `decoy_membrane`. |
| H098 | kept — `trap_intracellular` | Alternative-exon-5 (short signal peptide) IL-15 transgenic mice accumulate intracellular IL-15 that is hardly secreted, while normal IL-15 transgenics secrete it. Topogenic (leader replaced), mature IL-15 intact. |
| H099 | kept — `trap_intracellular` | Cxcl12-gamma cardiac transcript has a short leader without the signal peptide and a CUG start, and the protein localises to the nucleolus (NoLS in the gamma C-terminus) in adult mouse heart and in transfected cells. Confidence `medium`: localisation only, secretion not assayed. |
| H100 | kept — `trap_intracellular` | RANKL3 (UniProt O35235-3, aa 1-117 missing, 199 aa) loses the intracellular domain and the TM signal anchor while keeping the TNF homology domain; it does not drive osteoclastogenesis and blocks preosteoclast fusion when co-expressed. Confidence `medium` because the paper did not show localisation; the class follows the lost signal anchor (trap criterion). |
| H101 | kept — `decoy_soluble` | Plasmid-expressed murine sTim-3 (Q8VIM0-2, TM and cytoplasmic region spliced out, 197 aa) suppressed antigen-specific T-cell responses, IL-2/IFN-gamma and antitumour immunity. Ligand binding untested but the IgV binding module is intact → decoy criterion satisfied. |
| H102 | kept — `trap_intracellular` (not the hinted decoy) | Purified sCRFR2alpha binds CRF-family ligands at low nanomolar affinity and inhibits CRF/urocortin 1 responses in vitro (PMID 15701705), but the native variant is efficiently translated and then **fails to traffic for secretion** because of an ineffective signal peptide and is degraded; it does not alter full-length receptor trafficking or binding (PMID 19520785, verified). Intact binding module + topogenic retention → `trap_intracellular`. |
| H103 | kept — `decoy_soluble` | Serum LIF-binding protein purified from normal mouse serum is the soluble LIF-R ectodomain, binds LIF (Kd ~600 pM) and blocks LIF activity in culture at serum concentrations; the gene structure paper shows the alternative exon with B2-repeat polyadenylation. UniProt P42703-2 (719 aa). |
| H104 | kept — `decoy_soluble`, **species changed to mouse** | The candidate's PMID 26256265 shows mast cells make and release sST2 (production, not a functional test of the isoform). The functional primary paper is Hayakawa et al. 2007 (PMID 17623648, verified): murine soluble ST2 binds IL-33 directly, suppresses NF-kB activation in ST2L-expressing EL-4 cells and reduces IL-4/5/13 from IL-33-stimulated splenocytes. Recorded as mouse `Il1rl1` / P14719-2 (337 aa) as the experiments are murine. |
| H105 | kept — `decoy_soluble` | PMC full text: the intron-5-retention variant is released as a soluble truncated DR3 by transgenic myelocytes, co-precipitates with TL1A and blocks TL1A-induced PARP cleavage; it also heterotrimerises with wild-type DR3. Ligand binding shown → decoy, not loss-of-function. No matching UniProt isoform (the listed soluble LARD forms use other junctions). |
| H106 | kept — `decoy_soluble` | Recombinant FST288 (P19883-2, exon 6 skipped, 317 aa) binds activin like FST315, has the highest cell-surface binding and suppresses activin-dependent proliferation and endogenous activin bioactivity. Class per the spec's "binding-protein isoform" wording; `target_file = ligands` (CellChatDB role agonist;antagonist, secreted antagonist). |
| H107 | kept — `decoy_soluble` | Endogenous corneal sFlt-1 is a VEGF-A trap: antibody, RNAi and Cre-lox removal abolish corneal avascularity, recombinant sflt-1 restores it in corn1 and Pax6+/- mice. No mouse UniProt isoform. |
| H108 | kept — `decoy_soluble` | Corneal sVEGFR-3 binds and sequesters VEGF-C, blocks VEGFR-3 signalling and VEGF-C-induced VEGFR-2 phosphorylation; knockdown gives corneal lymph- and hemangiogenesis, overexpression suppresses it. Splice junction not stated in the available text, recorded as ectodomain-only. |
| H109 | kept — `decoy_soluble` | Murine sCD137 from differential splicing is released by activated T cells, forms trimers/multimers, binds CD137 ligand and inhibits IL-10 and IL-12 secretion. No mouse UniProt isoform. |
| H110 | kept — `decoy_soluble`, confidence `medium` | Recombinant mouse GHBP (P16882-2, TM + intracellular domains replaced by a hydrophilic tail, 297 aa) binds mouse GH with Ka ~3.8e8 M-1, like serum GHBP; the second PMID documents that GHR and GHBP come from separately spliced mRNAs. Binding only, no blocking assay → `medium`. |
| H111 | kept — `decoy_soluble`, confidence `medium` | FST288-only knock-in mice survive (unlike FST nulls) and show activin-hyperactivity-like fertility defects, i.e. the short isoform alone carries activin antagonism in vivo. **UniProt correction:** the candidate's P47931-2 is a different variant (aa 241-242 KA→T, 343 aa), not FST288, so the accession is left empty and the exon-6 skip / 317 aa is recorded instead. |
| H112 | kept — `decoy_membrane` | GC-B2 (Q6VVW5-2, 25-aa deletion in the kinase homology domain, 1022 aa) binds CNP but does not activate the cyclase and blocks active full-length homodimers. Binding shown, membrane-resident → `decoy_membrane` per the decoy criterion. |

## Kept rows per class

- `decoy_soluble` 12 (H094, H095, H101, H103, H104, H105, H106, H107, H108, H109, H110, H111)
- `trap_intracellular` 4 (H098, H099, H100, H102)
- `loss_of_function` 2 (H096, H097)
- `decoy_membrane` 1 (H112)

Total kept 19, skipped 2 (H092, H093).

## Notes on verification

- Every PMID in `heldout_b3.tsv` was fetched from PubMed and the isoform plus the claim checked in the
  abstract (full text for PMID 29180447 via PMC and for PMID 16423869 via the authors' PDF).
- Added PMID 19520785 (Evans & Seasholtz 2009) for H102 after checking it directly; it changes the class
  away from the candidate's hint.
- UniProt isoform accessions and lengths were taken from `ALTERNATIVE PRODUCTS` / `VAR_SEQ`
  (P25942-2 203 aa; Q8VIM0-2 197 aa; O35235-3 199 aa; P42703-2 719 aa; P14719-2 337 aa; P19883-2 317 aa;
  P16882-2 297 aa; Q6VVW5-2 1022 aa). Genes without a matching isoform entry were left blank rather than guessed.

### heldout_b4.md

# Held-out batch b4 — curation log (2026-11-13)

Blind to IsoChat calls (no access to resources/isochat_db/** or review logs). AI-assisted, to be checked by the authors.
Sources: cited primary papers (PubMed abstracts; PMC/publisher full text or supplement where needed), UniProt
ALTERNATIVE PRODUCTS / VAR_SEQ for isoform mapping and lengths. Class decided from the papers with the frozen
decoy and trap criteria (GOLD_STANDARD_SPEC.md). Candidates: 29; kept 28; skipped 1.

| cand_id | decision | class / reason |
|---|---|---|
| H063 | kept | competent, high — S4 binds phosphatidylserine directly, selectively required in microglia in vivo (32452062); altered ligand specificity, collagen III binding untested |
| H064 | kept | competent, high — E32 variant couples to G12/13 instead of Gs (38233523) |
| H065 | skipped | cited papers (11882021, 12601063, 23727514) use whole-gene knockout or pan-basigin antibody; no isoform-specific experiment |
| H066 | kept | competent, high — 4S homophilic adhesion in transfectants (1633107); stimulatory S-isoform function in gut T cells (23123061) |
| H067 | kept | loss_of_function, medium — ER isoform lacking the cadherin ectodomain (31043739); neurexin binding untested, module absent; 36477540 not checked, not cited |
| H068 | kept | loss_of_function, medium — alarin active in vivo but does not bind GAL1/GAL2 (17535903; binding detail via secondary sources, full text not retrieved); 12746327 not about the isoform |
| H069 | kept | competent, high — GFRalpha2c mediates NRTN-induced Ser727-STAT3 (23872421) |
| H070 | kept | competent, medium — functional kainate channel (1379666); isoform identity of the clone per UniProt (sequence conflict noted) |
| H071 | kept | competent, high — membrane-exon knockout abolishes B cells / allelic exclusion (1901381; 1545868); 28135254 not isoform-specific |
| H072 | kept | competent, high — AcPb mediates IL-1beta p-Src/NMDA potentiation, isoform-specific KO (22159118; 22778412); non-canonical |
| H073 | kept | competent, high — FXRbeta2 transactivation (12393883) |
| H074 | kept | competent, high — FXRalpha2 transactivation (12393883) |
| H075 | kept | competent, high — MOR1D cross-activates GRPR, required for morphine itch (22000021) |
| H076 | kept | competent, high — EP3beta binds PGE2, Gi coupling with lower potency (8381413; 8223569) |
| H077 | kept | competent, high — EP3gamma Gi + Gs coupling (8223569) |
| H078 | kept | loss_of_function, high — delta2 lacks AMH-binding region, dominant-negative in reporter assay (23624077); not decoy per decoy criterion. Hint (decoy_membrane) overruled |
| H079 | kept | decoy_membrane, high — kinase-deleted, ectodomain intact, dominant-negative (23624077); binding untested with module intact |
| H080 | kept | loss_of_function, high — GRbeta does not bind dexamethasone, inhibits GRalpha (20660300). Hint (decoy_membrane) overruled |
| H081 | kept | decoy_soluble, high — soluble AcP inhibits IL-1 in vivo/in vitro and enhances sST2 vs IL-33 (15986350; 18450470) |
| H082 | kept | competent, medium — IL-1R3 binds IL-1beta with AcPb, Akt / K+ current, non-canonical (22778412). Hint (no_signal) overruled |
| H083 | kept | loss_of_function, medium — s-p75NTR shows no neurotrophin binding (11559852, supplementary fig. 1); binding-only evidence; UniProt sequence not described |
| H084 | kept | trap_intracellular, medium — NTT-MMP-2 lacks signal peptide, not secreted, cytosolic/mitochondrial, active (22509276); cell work in rat H9C2 |
| H085 | kept | competent, high — RORgammat isoform-specific KO / overexpression (14691482; 16990136). Hint (trap_intracellular) overruled; other cited PMIDs not needed |
| H086 | kept | loss_of_function, high — delta223-247 no GM-CSF binding, no proliferation (17694571) |
| H087 | kept | loss_of_function, medium — truncated (no TM) isoform, no binding/proliferation on cells; secretion/decoy untested, FN-III truncated (17694571) |
| H088 | kept | loss_of_function, high — FISP-sp ER-retained, inactive, blocks FISP secretion (18708357); retention not shown topogenic, core disrupted |
| H089 | kept | competent, medium — beta1D focal adhesions, FAK/MAPK signalling; functional tests with human beta1D in CHO (8567725) |
| H090 | kept | competent, high — recombinant galectin-9 D5 suppresses IFN-gamma by mouse decidual NK cells, lactose-sensitive (23242525) |
| H091 | kept | competent, high — GlyT-1a glycine uptake in oocytes (1618338); non-displayed UniProt isoform |

Rows by class: competent 17; loss_of_function 8; decoy_membrane 1; decoy_soluble 1; trap_intracellular 1.
Confidence: high 20, medium 8. target_file: receptors 23, ligands 5 (Ceacam1 and Itgb1, both ligand;receptor, filed
under receptors as the tested function is the receptor/adhesion role).

---

## HO2 generic harvest batches (human)

### ho2_hs_b1.md

# HO2 human batch 1 (ho2_hs_b1) — curation log

22 leads reviewed, 6 kept (5 cand_ids, AKR1D1 split into 2 isoform rows), 17 excluded.
Blind to IsoChat's own calls and to all prior held-out curation, per task instructions.

## Excluded (17 of 22 leads — one line each, reason)

- **QH001 ACKR1** — PMID 26473357 only reports expression of two ACKR1/DARC promoter-driven transcript isoforms in lymphoblasts across ancestry groups; explicitly states function is unknown ("very little is known about... functionality"); expression_only, no binding/signalling/localization assay.
- **QH002 ACKR3** — PMID 40399676's "arrestin isoform" refers to arrestin-2 vs arrestin-3 (a different protein) engaging ACKR3's phosphorylation barcode, not an ACKR3 splice isoform; off-target match.
- **QH003 ACKR4** — PMID 39298333 is about alternatively spliced p53 isoforms; Ackr4 is merely a p53 target gene whose expression level (not isoform) is measured as a downstream readout; off-target.
- **QH004 ACVRL1** — PMID 30571259's functional rescue experiment (membrane vs soluble form) is for VEGFR1/FLT1, not ACVRL1; no ACVRL1 isoform is tested anywhere in the paper; gene mismatch.
- **QH005 ADGRB1** — PMID 38941066 discovers two novel short BAI1 isoforms (alternative intron-17 promoter) by immunoblot/RT-PCR/promoter-luciferase, but explicitly states "further studies are warranted to compare the functions of these isoforms"; expression/discovery only, no binding, signalling or localization assay performed on the isoforms themselves.
- **QH006 ADGRG1** — PMID 38468592 studies full-length GPR56 homo-oligomerization (BRET/FRET); "the prevalence of numerous splice variants" is generic family background text, not data on a specific ADGRG1 isoform.
- **QH007 ADGRG6** — PMID 41296714's ΔCUB splice-variant cAMP signalling assay is real and isoform-specific, but performed entirely with zebrafish ADGRG6 constructs (zfADGRG6, zebrafish UniProt numbering) expressed in HEK293 cells; no human or mouse data — outside this gold standard's species scope.
- **QH011 ADIPOQ** — PMID 32915782 is a GWAS/eQTL fine-mapping paper; "a splice variant" is one candidate mechanism proposed for an association signal, never functionally tested; computational/genetic-association only.
- **QH012 ADIPOR1** — PMID 28635626 (review) uses "two isoforms (AdipoR1 and AdipoR2)" to mean two different paralogous genes/receptor subtypes, not alternative splice/transcript isoforms of one gene; no primary functional isoform data.
- **QH013 ADIPOR2** — same source and reason as QH012.
- **QH014 "ADM"** — PMID 36915230 is about Cyclin D1 (CCND1) splice variants in breast cancer; "ADM" in the matched sentence is the Adriamycin(doxorubicin)-resistant cell line "MCF-7/ADM", not the ADM (adrenomedullin) gene; false-positive keyword match. (Note: a follow-up search found older literature on PAMP, a distinct proteolytic fragment of the ADM precursor with its own pharmacology (PMID 8770930 and related), but full text could not be retrieved in this session and the receptor/class mapping relative to CellChatDB's ADM-CALCRL/RAMP pair is unclear, so it was not pursued as a replacement lead this round.)
- **QH015 ADRB2** — PMID 38705724 is about the reticulophagy receptor RETREG1/FAM134B; ADRB2 appears only inside the paper's abbreviations glossary list; no isoform information for ADRB2 at all.
- **QH016 AGRP** — PMID 19038268 engineers synthetic cystine-knot peptide libraries using the AgRP scaffold to bind integrin αvβ3; these are lab-engineered mutant peptides, not a naturally occurring AGRP splice/transcript isoform.
- **QH017 AGT** — PMID 34734785 lists "angiotensin (AGT)" only as one of many unrelated genes in a muscle-polymorphism association study; no isoform data for AGT.
- **QH018 AKR1C3** — PMID 24787657 (review) uses "isoforms" to mean the paralogous genes AKR1C2 vs AKR1C3, not alternative splice/transcript isoforms of AKR1C3; no primary isoform-specific functional data.
- **QH020 ALDH1A1** — PMID 41402250's "other ALDH isoforms" means other ALDH family genes used as an off-target selectivity control for a photosensitizer probe, not an ALDH1A1 splice isoform.
- **QH021 ADIPOQ** — PMID 22046359 characterizes missense point variants (R55H, R112H, R131H, G90S, R112C), i.e. single-residue substitutions in the canonical protein, not alternative-splice/transcript/proteolytic isoforms.

## Kept (6 rows from 5 cand_ids)

- **QH008 ADGRL1** → `competent`. PMID 31339586: the intracellular "SSB"-containing splice variant of LPHN1/ADGRL1 adds constitutive + ligand-dependent Gs-like cAMP production on top of the Gi-mediated cAMP decrease shared with the SSB-deficient form (cAMP assay, HEK293, human) — an isoform that still signals but with an added/altered pathway.
- **QH009 ADGRL2** → `competent`. PMID 41794036: transcript variant v4's short cytoplasmic C-tail almost abolishes TA-dependent Gα12/13 activation but maximizes arrestin-3 recruitment relative to the reference variant (BRET2/NanoBiT/SRE-luciferase, HEK293, human) — a splicing-driven shift from G-protein to arrestin-biased signalling, not loss of signalling.
- **QH010 ADGRL3** → `competent` (medium confidence). PMID 30726739: tissue-specific LPHN3/ADGRL3 splice variant(s) in pancreatic islets couple to Gi to lower cAMP and suppress insulin secretion, unlike other LPHN3 variants (in vitro + ex vivo); kept on the strength of the abstract/MeSH since full text was inaccessible this session — flagged for re-check.
- **QH019 AKR1D1** → `loss_of_function` ×2. PMID 33502336: AKR1D1-001 (Δexon5, UniProt P51857-3/ENST00000411726, 285 aa) and AKR1D1-006 (Δexon8+VARSS, UniProt P51857-2/ENST00000432161, 290 aa) both lose essentially all steroid-clearance activity (cortisol, prednisolone, testosterone, androstenedione) bar weak residual dexamethasone turnover, and are additionally misfolded/proteasomally degraded — functional (substrate-clearance/reporter) assay plus structural modelling, human, high confidence.
- **QH022 ADORA1** → `loss_of_function`. Primary paper PMID 24264405 (found via search_articles; the batch's given PMID 24682832 is a later review of the same work): the N-terminally truncated, exon-skipped ADORA1-VAR heterodimerizes with full-length ADORA1 (co-IP) and abolishes its agonist-induced cAMP inhibition when co-expressed, with no ligand-binding assay on the variant itself — the spec's textbook "inhibits via association with the full-length receptor" loss_of_function example, not a decoy. Mouse-first discovery (NOD model) with a human ortholog independently cloned and used in the same HEK293 assays.

### ho2_hs_b2.md

# ho2_hs_b2 curation log

All 22 leads in this batch carried `class_hint = decoy_membrane`, generated from text snippets containing wording
like "dominant negative isoform". Reading the actual papers (and, where the lead was off-target, searching for a
better primary paper on the same gene) showed that the great majority of these hints point at a *different* gene's
variant mentioned in the same sentence as background/pathway context, or at a disease point mutation rather than an
alternative-splicing isoform. Two leads survived: one reclassified to `loss_of_function` (the paper's own "dominant
negative isoform" terminology, like the spec warns, did not mean the isoform actually binds its ligand), and one
rescued as `competent` via a replacement paper found by searching past the off-target hit.

## Excluded (20)

- **QH023 AKR1C3** — off-target: PMID 35393780 is about small-molecule bile-acid-ester inhibitors of AKR1C2/AKR1C3
  (molecular docking "decoys" in the computational sense), not a protein isoform of AKR1C3.
- **QH024 AMH** — off-target: the "dominant-negative isoform" is TRalpha1 (thyroid hormone receptor); AMH is only
  named because the Cre driver used is AMH-Cre. Follow-up search found AMHR2 (the receptor, not AMH) splice variants
  (Amhr2-delta9/10, Amhr2-delta2) with expression only, no binding/functional data — not usable either.
- **QH025 AVP** — not an alternative-splicing isoform: the paper describes a ~10.4 kb genomic deletion removing most
  of the AVP gene; the dominant-negative mechanism is ER retention/misfolding of a mutant prohormone (a disease
  allele), not a splice product.
- **QH026 BMP4** — off-target: the dominant-negative variant described is in SMAD5 (point mutation), unrelated to a
  BMP4 isoform.
- **QH027 CCL1** — off-target: "dominant negative isoform" refers to M-RAS, unrelated to CCL1.
- **QH028 CCL19** — off-target: PMID 42550812 characterizes CCR7 (the receptor) splice isoforms; CCL19 itself is only
  used as a ligand/stimulus, no CCL19 isoform is reported.
- **QH029 CCR4** — off-target: the dominant-negative variants described are in CNOT1. A secondary database mentions
  an unverified CCR4 nonsense variant (Q330, ATLL-associated); could not confirm it as a primary, verified finding,
  so not used.
- **QH030 CCR5** — off-target: the paper is an HIV gene-therapy vector combining a TRIM5-alpha transgene, a CCR5
  shRNA knockdown, and an HIV TAR RNA decoy; no CCR5 protein isoform is tested.
- **QH031 CCR7** — KEPT, see below.
- **QH032 CCR8** — off-target: "dominant negative isoform" refers to M-RAS, unrelated to CCR8 (same source sentence
  as QH027).
- **QH033 CD22** — off-target: the dominant-negative mutations described are in NUMB/NUMBL (Notch1 regulators). A
  real CD22 splice isoform exists (CD22-delta-ex5-6, PMID 35015683) but the only functional evidence found is loss of
  a CAR-T/antibody-drug-conjugate epitope (immunotherapy resistance), not binding to CD22's physiological ligand
  (sialylated glycans) or BCR-pathway signalling — not enough to assign a CellChat-relevant class.
- **QH034 CD27** — off-target: the dominant-negative variants described are of p53, unrelated to CD27. No natural
  CD27 splice isoform with binding/functional evidence was found (only engineered CD27-Ig fusion constructs exist).
- **QH035 CD4** — off-target: the dominant-negative isoform described is PBX1-D, unrelated to CD4. Only engineered or
  proteolytic soluble CD4 fragments are documented; no natural splice isoform found.
- **QH036 CD40LG** — off-target: the "dominant-negative CD40 isoform" reported in the RA paper is a splice variant of
  CD40 (the receptor, a different CellChatDB gene), not of CD40LG (the ligand); the isoform belongs to a gene outside
  this candidate's scope.
- **QH037 CDH1** — KEPT (via a replacement paper), see below.
- **QH038 CDH11** — original lead off-target (point mutations causing Teebi hypertelorism/Elsahy-Waters syndromes). A
  genuine CDH11 splice variant does exist (Kawaguchi et al. 1999, J Bone Miner Res; function confirmed independently
  in Kashima et al. 1999, PMID 10550312): it lacks the cytoplasmic domain (frameshift at the TM-encoding exon) and
  does **not** independently mediate homophilic adhesion, but instead enhances/stabilizes the full-length receptor's
  adhesion and beta-catenin binding when co-expressed. This positive-modulator phenotype does not map cleanly onto
  any gold-standard class (it is not an inhibitory decoy, and it is not simply non-functional) — excluded rather than
  forced into a class that would misrepresent it.
- **QH039 CNTNAP2** — original lead off-target (missense point mutations R1119H/I869T/G731S). A short Caspr2 isoform
  lacking most extracellular domains is reported (Chen et al. 2015, Biochim Biophys Acta Proteins Proteomics) but it
  was only shown to retain ADAM22/LGI1/Kv1-channel binding, not binding to CNTN2/TAG-1 (the CellChatDB-relevant
  ligand, whose binding site likely sits in the lost ectodomain) — insufficient to classify with confidence.
- **QH040 COL1A1** — point mutations (glycine substitutions / dominant-negative alleles) causing osteogenesis
  imperfecta, not an alternative-splicing isoform.
- **QH041 COL1A2** — same source paper/mechanism as QH040; point mutations, not a splice isoform.
- **QH042 COL2A1** — review article discussing point mutations (haploinsufficiency vs. dominant-negative alleles) in
  Stickler syndrome; no primary isoform data, and not a splice isoform.
- **QH043 COL3A1** — transcriptome-only (expression_only) analysis of dominant-negative COL3A1 point/splice-site
  mutations in vEDS fibroblasts; no binding or signalling assay reported, so excluded regardless of mechanism.
- **QH044 COL4A1** — off-target: the dominant-negative effect described is of a WT1 variant acting on the COL4A1
  gene promoter (transcriptional regulation), not a COL4A1 protein isoform.

## Kept (2)

- **QH031 CCR7 -> `loss_of_function`** — splice isoform CCR7B (from V2 transcripts) lacks the N-terminal
  ligand-binding domain and signal peptide, cannot bind or signal in response to CCL19/CCL21 in any assay, and acts
  dominant-negative purely by heterodimerizing with and intracellularly trapping CCR7A — not by binding the ligand
  itself. Reclassified from the `decoy_membrane` hint once the binding criterion was checked against the full paper
  (PMID 42550812).
- **QH037 CDH1 -> `competent`** — CDH1a, a transcription-start/alternative-exon-1a isoform found via a follow-up
  literature search after the original lead proved off-target (PMID 22752307): it reaches the membrane, forms normal
  cadherin-catenin adhesion complexes, substitutes for full-length E-cadherin in E-cadherin-null cells, and modulates
  invasion/angiogenesis when co-expressed with canonical E-cadherin.

### ho2_hs_b3.md

# HO2 batch b3 (homo_sapiens) — curation log

22 leads reviewed (cand_id QH045–QH066). 2 kept, 20 excluded. Curated 2026-11-13, blind to IsoChat's calls; AI-assisted, to be checked by the authors.

## Excluded

- **QH045 COL4A3** — excluded. PMID 38214412 is a genotype-phenotype cohort study of heterozygous missense/truncating COL4A3/COL4A4 variants (Alport syndrome); no named splice isoform, no isoform-specific functional test.
- **QH046 COL4A4** — excluded. Same paper/reasoning as QH045 (38214412): patient variants, not a splice isoform.
- **QH047 COL6A1** — excluded. PMID 39595588 is a CRISPR correction of a disease-causing in-frame deletion (c.824_838del, exon 9) in patient fibroblasts; not an alternative-splicing isoform.
- **QH048 COL6A2** — excluded. PMID 18366090 describes de novo, patient-specific dominant-negative splice mutations; mechanism is defective collagen VI chain assembly/ER retention via misfolding (not a ligand-binding decoy, not topogenic retention), and the mutation is not a catalogued, pinnable isoform.
- **QH049 COL6A3** — excluded. Same paper/reasoning as QH048 (18366090).
- **QH050 COL9A3** — excluded. PMID 10655510 is a single-family exon-3-skipping splice-acceptor mutation; ER retention is due to a misfolded, cross-link-defective protein (loss_of_function mechanism per the trap criterion's misfolding carve-out), but it is a private patient mutation with no catalogued UniProt/Ensembl isoform identity — excluded per "prefer excluding if the transcript identity itself is unclear."
- **QH051 CRLF2** — excluded. Matched sentence (PMID 39034479) is about IKZF1 (Ikaros) isoforms Ik6/Ik8, off-target for CRLF2. Follow-up search found only a hypothesized soluble CRLF2/TSLPR splice form, confirmed in mouse but never demonstrated (nor tested for TSLP binding) in human — no functional evidence.
- **QH053 CYP11A1** — excluded. Matched sentence (PMID 24847019) is about dominant-negative ESR2 (ERβ) isoforms in a smoking/fetal-ovary study; off-target for CYP11A1. No functional CYP11A1 splice-isoform evidence found on further search.
- **QH054 DCC** — excluded. Matched sentence (PMID 12840034) concerns a dominant-negative presenilin-1 (PS1 D385A) mutant blocking γ-secretase cleavage of DCC — the relevant species is a proteolytic fragment (DCC-ICD), not a splice isoform. Follow-up search found a genuine DCC splice-isoform result (short isoform "DCCS" binds Netrin-1 with high affinity but fails to activate ERK1/2 — textbook decoy_membrane mechanism), but it was demonstrated in mouse (PMID 37149867), out of scope for this homo_sapiens batch.
- **QH055 DLL4** — excluded. Matched sentence (PMID 41055965) concerns RBPJ/NOTCH1 missense variants in Adams-Oliver syndrome, off-target for DLL4. No naturally occurring DLL4 splice isoform found in the literature; only recombinant/engineered soluble DLL4-Fc reagents exist.
- **QH056 EDN1** — excluded. Matched sentence (PMID 25026904) concerns GNAI3 variants in auriculocondylar syndrome, off-target for EDN1. No functional EDN1 splice-isoform evidence found.
- **QH058 EFNA4** — excluded (near miss). Matched sentence (PMID 35462405) concerns dominant-negative TrkB/NTRK2 point mutants, off-target for EFNA4. Follow-up search found the real EFNA4 splice isoform, secreted ephrin-A4(s) (PMID 10607706, Aasheim et al., Blood 2000), produced by activated human B lymphocytes — but the paper only shows secretion/expression and generic EphA2 detection on tonsillar dendritic cells using an ephrin-A4-Ig chimeric reagent, not isoform-specific receptor binding/activity of ephrin-A4(s) itself. Classed as expression_only, not gold standard.
- **QH059 EGF** — excluded. Matched sentence (PMID 19169273) concerns dominant-negative PKC-delta, off-target for EGF. No functional EGF splice-isoform evidence found (only the pro-EGF membrane precursor/cleavage biology, not a tested splice isoform).
- **QH060 EGFR** — excluded. PMID 35861718 uses antisense oligonucleotides to induce exon-16/18/21-skipped "dominant negative" EGFR mRNA isoforms; the authors explicitly could not detect the predicted protein isoforms by mass spectrometry and never tested EGF binding. No protein-level expression or binding evidence — falls short even of expression_only.
- **QH061 ADM** — excluded. Matched sentence (PMID 30609507) is from an LC-MS/MS assay-method paper quantifying several circulating biomarkers (incl. sFLT-1); not about an ADM isoform at all. No functional ADM splice-isoform evidence found.
- **QH062 ANXA1** — excluded. PMID 25510623 describes a secreted, active 33-kDa ANXA1 form, but it is generated by proteolytic cleavage (proteinase-3/elastase/calpain-type processing of the 37-kDa protein), not alternative splicing — not an isoform in IsoChat's sense despite genuine extracellular (FPR-agonist) activity.
- **QH063 APP** — excluded. Matched sentence (PMID 16772751) is a review on secretase-cleaved soluble APP (sAPPα/β) and cholinesterase inhibitors; this is a proteolytic product, off-target for splice isoforms. No isoform-specific binding/signalling evidence found for the known APP695/751/770 splice isoforms (KPI domain) despite search.
- **QH064 AXL** — excluded (near miss). PMID 24239956 shows sAXL genuinely binds GAS6 in plasma and blocks AXL-GAS6 signalling (textbook decoy mechanism) — but follow-up search established that sAXL is generated by ADAM10/ADAM17-dependent ectodomain shedding of full-length AXL, not by alternative splicing. Not a splice isoform, so excluded from this isoform-level gold standard.
- **QH065 CAP1** — excluded. Matched sentence (PMID 27891679) concerns adenylyl cyclase (ADCY) membrane vs. soluble isoforms, off-target for CAP1 (adenylyl cyclase-associated protein 1, an unrelated gene). No functional CAP1 splice-isoform/decoy evidence found.
- **QH066 CCL18** — excluded. Matched sentence (PMID 21251883) concerns IL-4/IL-4R splice variants (soluble IL-4R, IL-4δ2 — both already spec examples under the IL4/IL4R genes), off-target for CCL18. No functional CCL18 splice-isoform evidence found.

## Kept

- **QH052 CXCR4** — kept as `competent`. Real isoform found on follow-up search (lead PMID 28544312 was off-target: a STAT3 dominant-negative construct, not a CXCR4 isoform). CXCR4-Lo (UniProt P61073-2, synonym CXCR4-LO) has an altered N-terminal ectodomain (first 5 aa replaced by an alternative 9-aa sequence) but still signals classically via SDF-1/CXCL12 (Ca2+ flux, chemotaxis) when stably expressed — a genuine positive control. PMID 10452968 (Gupta & Pillarisetti 1999), confidence high.
- **QH057 EDNRA** — kept as `loss_of_function`. Real isoform found on follow-up search (lead PMID 35284927 was off-target: a PLCB4 dominant-negative construct, not an EDNRA isoform). The exon-3+4-skipped "ET-AR Delta-3,4" isoform (UniProt P25101-4, −109 aa, 318 aa) is the dominant ETA transcript in melanoma but showed no detectable ET-1/ET-3 binding when stably expressed in CHO cells — i.e. it fails the 2026-11-11 decoy-binding criterion and is loss_of_function, consistent with the prior batch's finding that most "dominant-negative receptor" leads resolve this way once binding is actually checked. PMID 9820169 (Zhang et al. 1998), confidence high.

## Binding-confirmed decoy tally

0 of the 22 leads resolved into a binding-confirmed `decoy_soluble` or `decoy_membrane` row. The two true decoy-like leads that did surface on deeper literature search — sAXL/GAS6 (QH064, AXL) and DCCS/Netrin-1 (QH054, DCC) — were both excluded for reasons other than lack of binding: sAXL arises by proteolytic ectodomain shedding rather than alternative splicing, and the DCC short-isoform decoy evidence is mouse-only. All other `decoy_membrane`/`decoy_soluble`-hinted leads in this batch turned out, on verification, to be either off-target keyword matches with no real isoform behind them, or (EDNRA) a genuine isoform that fails the binding requirement and is therefore `loss_of_function`.

### ho2_hs_b4.md

# HO2 batch 4 (human, 22 leads, all class_hint = decoy_soluble) — curation log

Curated 2026-11-13, blind to IsoChat's calls, AI-assisted (to be checked by the authors).
Kept: 3 (QH073, QH076, QH078). Excluded: 19.

## Kept

- **QH073 — CD200 — ligand_antagonist.** CD200tr, an exon-2-skip/downstream-reinitiation splice
  variant lacking ~30-43 aa of the N-terminal IgV domain (PMID 18946351). Competitively blocks
  CD200Fc-induced immunosuppression (MLR, skin-graft rejection in vivo) when expressed membrane-bound
  or as a soluble Fc-fusion — it binds the CD200R side of the axis and antagonises, so it is a ligand
  antagonist (CD200 is the CellChatDB ligand), not a decoy_soluble receptor-side case as hinted.
  UniProt isoform unpinnable (P41217 isoforms 2/3 don't match this mechanism) — left blank.

- **QH076 — CD6 — loss_of_function.** CD6Δd3 (UniProt P30203-7), a genuine alternatively-spliced
  isoform lacking the SRCR domain 3 (CD166/ALCAM-binding domain) (PMID 31162836, identification:
  PMID 17371992). Tetramer-binding flow cytometry directly shows CD6Δd3 does NOT bind CD166+ cells
  (vs. CRISPR CD166-KO cells) — a clean negative binding result for a real splice isoform, so
  loss_of_function per the 2026-11-11 decoy criterion, not decoy_soluble (also membrane-bound, not
  secreted).

- **QH078 — CD80 — ligand_antagonist.** s1CD80 (UniProt P33681-2), a splice isoform lacking exactly
  the transmembrane-domain exon (full IgV+IgC2 ectodomain retained), detected natively in human serum
  (PMID 17953528). Recombinant s1CD80 directly binds CD28-Ig and CTLA4(CD152)-Ig and inhibits
  MLR/T-cell proliferation — a secreted ligand isoform binding the receptor and antagonising, so
  ligand_antagonist (CD80 is the CellChatDB ligand), not decoy_soluble as hinted. A second soluble
  isoform from the same paper, s2CD80 (P33681-3, IgC2+TM both spliced out), was not included — its
  own receptor binding was not directly demonstrated in the text available.

## Excluded

- **QH067 — CCL21.** Soluble CCL21 is generated by plasmin proteolytic cleavage of the surface-bound
  chemokine (shedding), not alternative splicing. UniProt O00585: no splice isoforms.
- **QH068 — CCL5.** "S24F" is a naturally occurring missense/point-mutation allelic variant
  (polymorphism), not an alternatively spliced isoform. UniProt P13501: no splice isoforms.
- **QH069 — CCR1.** Off-target: the cited paper characterises a CCL5 ligand variant, not a CCR1
  isoform. UniProt P32246: no splice isoforms.
- **QH070 — CCR3.** Off-target: same CCL5-variant paper; no CCR3 isoform tested. UniProt P51677 has
  one minor splice isoform, uncharacterised for ligand binding; a GPCR losing TM helices and still
  secreting a folded decoy is not biologically plausible here.
- **QH071 — CCR7.** Off-target: "SLC-SEAP" is an engineered secreted-alkaline-phosphatase reporter
  fusion of the ligand (CCL21/SLC) used as a binding-assay tool, not a CCR7 isoform. UniProt P32248:
  no splice isoforms.
- **QH072 — CD160.** sCD160 is generated by metalloprotease/GPI-anchor cleavage of the GPI isoform
  (shedding), not splicing — UniProt O95971 states this explicitly. UniProt does list 4 real splice
  isoforms (GPI canonical, CD160ΔIg, CD160-TM, CD160ΔIg-TM); CD160-TM is a genuine splice-generated
  transmembrane, signalling isoform (a possible future "competent" candidate) but none is itself
  secreted, so none fits this batch's decoy_soluble question.
- **QH074 — CD22.** Cited source is a review with no CD22-specific primary data. UniProt P20273 lists
  5 splice isoforms, all membrane-bound (ectodomain Ig-count or cytoplasmic-tail differences only); no
  primary paper found describing a genuine secreted/decoy CD22 isoform.
- **QH075 — CD4.** "Soluble CD4" in the cited paper is an engineered recombinant ectodomain for SPR
  (binding essentially undetectable in solution, Kd > 2.5 mM), not a natural isoform. UniProt P01730:
  no splice isoforms.
- **QH077 — CD74.** "Recombinant, soluble CD74" is an engineered ectodomain construct for MIF-binding
  SPR, not a natural isoform. UniProt P04233 lists 5 natural isoforms (p45/p35/p41/p33/isoform 3), all
  retaining the type-II membrane anchor — none secreted.
- **QH079 — CEACAM1.** Cited paper is about horse CEACAM1 paralogs (wrong species, gene-family
  paralogs not isoforms). Human CEACAM1 does have 3 UniProt-annotated secreted splice isoforms
  (CEACAM1-4C1/P13688-2, CEACAM1-3/P13688-3, CEACAM1-3C2/P13688-4, all lacking the TM exon,
  structurally plausible decoys), but no human-specific primary binding/functional paper was found;
  the only functional confirmation located is for the mouse ortholog Ceacam1a-4C1 binding/neutralising
  mouse hepatitis virus (different species, different ligand) — flagged for a future/mouse batch.
- **QH080 — CNTF.** Off-target: cited paper studies CNTFR (the receptor), not an isoform of the
  ligand CNTF. UniProt P26441: no splice isoforms.
- **QH081 — CNTFR.** Soluble CNTFRα is generated by GPI-anchor cleavage (phospholipase C / GDE3), not
  alternative splicing. UniProt P26992 lists no splice isoforms at all, confirming there is no
  splice-derived soluble form to curate.
- **QH082 — CR2.** Source is a 1990 mini-review with no isoform-specific primary data; soluble CR2
  (sCD21) arises by proteolytic cleavage, not splicing. UniProt P20023 lists 4 splice isoforms (A-D)
  differing only in ectodomain SCR-repeat count, all retaining the transmembrane domain.
- **QH083 — CRH.** Wrong gene: the cited paper is about a splice variant of the receptor CRHR2
  (sCRH-R2α), not the ligand CRH. Even for CRHR2 itself, the paper's own conclusion is explicitly
  negative: sCRH-R2α fails to traffic for secretion (defective signal peptide) and is degraded, and
  binding assays show it does not alter ligand binding/trafficking of the full-length receptor — the
  authors state it does not act as a decoy.
- **QH084 — CX3CL1.** Cited source is a review; the soluble/membrane duality of CX3CL1 is well
  established to arise from ADAM10/ADAM17 metalloprotease shedding, not alternative splicing. UniProt
  P78423: no splice isoforms.
- **QH085 — DKK1.** Off-target (paper is about secreted LRP5/LRP6 constructs, not a DKK1 isoform).
  UniProt O94907: no splice isoforms at all.
- **QH086 — DKK2.** The cited protein is an engineered bacterial fusion construct (DKK2-LysRS ± Fc)
  for solubility engineering, not a natural isoform. UniProt Q9UBU2: no splice isoforms.
- **QH087 — DLK1.** DLK1 has 2 real UniProt splice isoforms (Long/P80370-1, Short/P80370-2, missing
  residues 229-301), but the secreted "soluble dlk1" (FA1) described in the literature is generated by
  proteolytic shedding of the juxtamembrane region of the Long isoform, not produced directly by
  splicing; the Short isoform retains the transmembrane domain (304-327) and is not itself shown in
  this paper to be shed or to bind a CellChat-relevant partner — the paper's new finding (DLK1-IGFBP1
  interaction) is a domain-mapping result, not an isoform-vs-isoform binding comparison.
- **QH088 — DLL4.** "A soluble form of Dll4 extracellular domain" is an engineered Fc-fusion/ectodomain
  reagent, not a natural isoform. UniProt Q9NR61: no splice isoforms.

### ho2_hs_b5.md

# HO2 batch b5 (human) — curation log

22 leads reviewed. Held-out set 2, curated 2026-11-13 blind to IsoChat's calls; AI-assisted, to be checked by the authors.
First ~7 rows carried `class_hint = decoy_soluble`; the rest `no_signal`. As with the four prior human HO2 batches,
**zero** of the `decoy_soluble`-hinted rows turned out to be a genuine binding decoy — each was either off-target,
proteolytic shedding, an untested hypothesis, or (for EPHA7) a real isoform whose mechanism doesn't satisfy the
binding criterion and is therefore `loss_of_function`.

## Excluded (14)

- **QH089 EDAR** (PMID 19657145) — paper is about EDA1 (the ligand) proteolytic processing to a soluble form; this is
  shedding, not an alternative splice isoform, and it is off-target for the stated gene (EDAR, the receptor). Excluded.
- **QH090 EFNB1** (PMID 16526919) — a germline frameshift point mutation (c.685_686insG) causing craniofrontonasal
  syndrome, not a naturally occurring splice isoform; the paper explicitly states the "soluble dominant-negative"
  hypothesis is untested ("further studies ... are needed to substantiate the hypothesis"). Excluded.
- **QH091 EGF** (PMID 23274063) — paper is about thrombomodulin (THBD), not EGF; completely off-target gene. Excluded.
- **QH092 EGFR** (PMID 24215440) — a review on trafficking of EGFR's transmembrane *ligands* (not an EGFR isoform);
  describes proteolytic shedding of pro-ligands, not alternative splicing of EGFR. Off-target + shedding. Excluded.
- **QH093 EPHA3** (PMID 10381569) — "soluble forms of human EphA3" used here are engineered/recombinant ectodomain
  constructs injected into zebrafish embryos as a dominant-negative tool, not evidence of a naturally occurring EPHA3
  splice isoform in vivo. Excluded (no isoform-specific endogenous evidence).
- **QH095 FGF23** (PMID 35513125) — paper is about soluble alpha-klotho and heparin as FGF23/FGFR co-factors, not an
  FGF23 splice isoform. Off-target. Excluded.
- **QH097 AMH** (PMID 29079276) — proAMH and AMH(N,C) are proteolytically processed forms of the same single-chain
  precursor (cleavage product vs precursor), not alternative splice isoforms; also "neither isoform has been tested
  individually" — expression/biomarker comparison only. Excluded (proteolytic processing, out of scope).
- **QH098 ANXA1** (PMID 32497150) — the "N-terminal-truncated form" of annexin A1 found in tumour vasculature is a
  proteolytic cleavage product (not described as arising from alternative splicing), and it was used only for antibody
  epitope mapping / IHC detection, not functionally tested. Excluded (proteolytic, expression_only).
- **QH099 APOA1** (PMID 25561462) — "4WF" is a site-directed point mutant (4 Trp→Phe substitutions), not a splice
  isoform. Excluded (not an isoform).
- **QH102 CD1D** (PMID 27863541) — paper characterises *canine* CD1d (a different species, outside human/mouse
  scope) as a disrupted/non-functional gene, not a human CD1D alternative-splicing event. Excluded (wrong species).
- **QH104 CD46** (PMID 11901164) — the CD46 Cyt1/Cyt2 cytoplasmic-tail splice isoforms differ only intracellularly
  (Tyr354 phosphorylation by Src-family kinase c-Yes after *Neisseria gonorrhoeae* pilus binding); the extracellular
  ligand/pathogen-binding domain is identical between isoforms, and the biology is bacterial-adhesion signalling, not
  a CellChat ligand-receptor pathway. Excluded (out of scope: no extracellular binding difference; non-CellChat context).
- **QH106 CD80** (PMID 36271469) — the paper characterises isoforms of **CD28** (CD28i, CD28∆ex2), CD80's receptor
  partner, not CD80 itself; off-target for the gene in this row (both CD28 isoforms are themselves loss-of-function
  with reduced CD80/CD86 binding, but that evidence belongs to a CD28 row, not CD80). Excluded.
- **QH108 CLSTN1** (PMID 30833663) — a whole-exome-sequencing/copy-number genetic study; identifies "a splice variant"
  only as a DNA-level finding among 20 genes, with no isoform cloned, named, or functionally tested at the protein
  level. Excluded (no isoform-specific functional evidence).
- **QH109 CLSTN3** (PMID 30833663) — same paper as QH108; same reasoning. Excluded.

## Kept (8 leads -> 9 rows)

- **QH094 EPHA7** -> `loss_of_function`. sEphA7 (soluble EphA7 ectodomain, UniProt Q15375-5) is a genuine splice
  isoform, but its antagonism of full-length EphA7 is shown to work via forming a complex with EphA7-FL (chaperone-like,
  receptor-receptor association), not via sequestering an ephrin ligand — so under the binding criterion it is
  `loss_of_function`, not `decoy_soluble`. PMID 32914261.
- **QH096 ALK** -> `loss_of_function`. ALK T1312fs*0 (exon-27-skipped kinase domain), found in 30/270 NSCLC tumours;
  kinase-dead (no autophosphorylation, confers no crizotinib resistance) when tested in the EML4-ALK backbone. PMID
  24419423 (primary paper, used as given).
- **QH100 AXL** -> `unresolved`. AXL3 lacks the Gas6-binding domain entirely yet is constitutively, ligand-independently
  active and required for mantle-cell-lymphoma survival — doesn't fit decoy (no binding), loss_of_function (it's
  active) or classic competent (non-classical, ligand-independent signalling). Swapped the batch's review PMID
  (40245163) for the primary functional paper, Gelebart et al. 2023, PMID 37339584.
  Flagged for the authors rather than forced into an existing bucket.
- **QH101 CADM1** -> two rows, both `competent`. SP4 (UniProt Q9BY67-1, canonical, 442 aa) is the dominant, fastest,
  most pro-adhesive/pro-survival human mast-cell isoform. SP1 (Q9BY67-4, 453 aa, +exon 9) still binds/adheres
  homophilically, just slower, with a secondary reduction in survival signalling that doesn't touch its binding
  function. PMID 22438059 (primary paper, used as given).
- **QH103 CD44** -> `competent`. CD44v6-bearing isoform is specifically required (not merely sufficient) to form the
  HGF/SF-CD44v6-c-Met ternary complex and enable c-Met autophosphorylation; UniProt isoform left unpinned (19
  overlapping CD44 isoforms, exon-level match not resolved — left blank per spec rather than guessed). PMID 12464636
  (primary paper, used as given).
- **QH105 CD6** -> `loss_of_function`. CD6∆D3 (UniProt P30203-7, exon 5 skip) lacks the SRCR domain 3 that carries the
  CD166/ALCAM-binding site; reaches the membrane normally but cannot localise to the immunological synapse because it
  cannot bind its ligand — a clean "lost the binding domain itself" loss_of_function example. PMID 17371992 (primary
  paper, used as given).
- **QH107 CDH1** -> `non_coding`. The 1054del83 exon-8-skipped transcript carries a premature stop and is degraded by
  nonsense-mediated decay (tested with emetine); no stable protein accumulates, so no adhesion assay exists or is
  possible. PMID 26674321 (primary/mechanistic paper, used as given).
- **QH110 COL2A1** -> `competent`. Type IIA procollagen (UniProt P02458-2, canonical, 1487 aa; retains the exon-2
  cysteine-rich N-propeptide domain) binds TGF-beta1 and BMP-2 via solid-phase binding assay and co-IP; the IIB
  splice form (P02458-1, lacking this domain) does not. Swapped the batch's review PMID (24669942) for the primary
  binding-assay paper, Zhu et al. 1999, PMID 10085302.

## Class breakdown of kept rows

- `competent`: 5 (CADM1 x2, CD44, COL2A1)
- `loss_of_function`: 3 (EPHA7, ALK, CD6)
- `non_coding`: 1 (CDH1)
- `unresolved`: 1 (AXL3)
- `decoy_soluble` / `decoy_membrane`: **0**

### ho2_hs_b6.md

# HO2 batch b6 (homo_sapiens) — curation log

22 leads reviewed, all with `class_hint = no_signal`. 2 kept, 20 excluded. See `ho2_hs_b6_curated.tsv` for the kept rows.

- **QH111 COL6A1** — excluded. PMID 37315421 describes a homozygous intronic variant (c.1741-6G>A) causing aberrant splicing, a frameshift and loss of collagen VI secretion in Ullrich congenital muscular dystrophy. A pathogenic disease allele, not an annotated physiological alternative isoform; no distinct stable isoform protein was characterized.
- **QH112 CRH** — excluded. PMID 17266535 is a review stating only that the CRH receptors (CRHR1–3) "contain active and inactive splice variants", with no specifics and no primary data, and no mention of the ligand CRH itself having isoforms. Supplementary PubMed searches found isoform data for CRHR1/CRHR2 (and for unrelated regulators, SRC-1 and ERβ, of the CRH promoter) but nothing on a CRH (ligand) splice isoform.
- **QH113 CXCL1** — excluded. PMID 16098041 shows endothelin-3 (an isoform of a different gene, EDN3) weakly inducing CXCL1 secretion from melanocytes; no CXCL1 protein isoform is involved. Supplementary search found no characterized CXCL1 splice isoform.
- **QH114 ESAM** — excluded. PMID 39414991 reports biallelic disease variants (one splice-site variant causing exon skipping + early truncation, one missense) in patients with perinatal intracranial haemorrhage/stroke. Disease alleles, not a normal alternative isoform; no functional characterization of any resulting protein.
- **QH115 F2** — excluded. PMID 38569017 is entirely about TNNI1/TNNI2 (troponin I isoforms in muscle disease) — a complete gene mismatch for F2 (prothrombin). No splice-isoform literature exists for F2 itself (its activity is regulated by proteolytic processing of a single transcript, not alternative splicing).
- **QH116 FSHR** — excluded from this human batch. PMID 10330114 characterizes four splice variants of **mouse** Fshr lacking various exons; all are shown not to bind FSH and, in cotransfection, not to modulate the full-length receptor's cAMP/progesterone response — a clean, genuinely tested "no interaction, no interference" (no_signal-type) result. However, the data are mouse-only; no human FSHR equivalent was found (broadened PubMed searches for a human FSHR splice isoform returned nothing), so this is a species mismatch for the human (`hs`) batch rather than a true exclusion of the biology. Worth flagging for a mouse batch.
- **QH117 GDF2** — excluded. PMID 42261662 (2026) characterizes missense point-mutation variants of GDF2/BMP9 (and BMP10) from PAH/HHT patients, with loss of function from folding/secretion defects. These are point mutations, not alternatively-spliced isoforms.
- **QH118 GHRH** — excluded. The truncated, signalling-defective splice variant in PMID 11453963 is of the receptor **GHRH-R**, not of GHRH (the ligand) itself. Off-target gene; no GHRH ligand isoform data found.
- **QH119 GRIA2** — excluded. PMID 40480833 concerns the GluA2 Q/R site, generated by ADAR2 A-to-I RNA editing of a single codon, not by alternative splicing of exons. Outside the alternative-splicing scope of this gold standard.
- **QH120 GRM1** — excluded. PMID 22901947: exon-8-skipping / intron-8-retention GRM1 transcripts found in hereditary ataxia patients are disease-causing aberrant splicing products arising from splice-site mutations, not a validated natural isoform. Only mRNA expression was assessed in lymphoblastoid lines ("nonfunctional" is inferred from the predicted structure, not from a protein-level binding/signalling assay).
- **QH121 HLA-E** — excluded. PMID 19181932 describes alternatively spliced isoforms of a different gene, PRDX5 (peroxiredoxin 5), whose unique peptide products happen to bind HLA-A2/HLA-E. No HLA-E protein isoform is involved; off-target gene.
- **QH122 HRH4** — **kept, loss_of_function.** Batch hint (no_signal) came from an unrelated Parkinson's-disease exome paper (PMID 30833663) that only listed HRH4 among 18 genes with generic LoF/missense variants, with no isoform data at all. Supplementary search found a dedicated primary paper, PMID 18452403: two cloned H4R splice variants (isoform 2 = UniProt Q9H3N8-2, missing residues 65–152 spanning TM2–TM4) are retained intracellularly, show no detectable histamine binding and no signalling on their own, but dominant-negatively hetero-oligomerize with full-length H4R(390), reducing its surface expression. Per the 2026-11-11 decoy criterion, a non-binding dominant negative is loss_of_function, not decoy_membrane — a good example of a no_signal-hinted lead that is actually loss_of_function once read.
- **QH123 IFNAR1** — excluded. The cited paper (PMID 18482773) and every isoform-specific hit from supplementary search concern **IFNAR2** (functional/non-functional/soluble isoforms), not IFNAR1. The one paper with IFNAR1-isoform data (PMID 11344274) used ovine (sheep) sequence and a recombinant bacterially-expressed ectodomain, not a human splice isoform. No human IFNAR1 splice isoform with functional testing was found.
- **QH124 INS** — excluded. PMID 31273433: the insulin variant "lacking histidine at B10" is a natural inter-species sequence difference in guinea-pig insulin (evolutionary divergence), not a human alternatively-spliced isoform. Wrong species and wrong mechanism for this entry.
- **QH125 INSL3** — excluded. PMID 32800774 is a review with only a vague, unreferenced statement about alternative splicing. Supplementary search found only splice-variant data for the receptors (RXFP2/LGR8 for INSL3, and the relaxin receptor LGR7), not for INSL3 itself.
- **QH126 KLK14** — excluded. PMID 41354337 is about KLK14 proteolytically processing a different protein, chemerin (RARRES2), generating the chemerin "156F/158S" proteoforms. No KLK14 isoform is involved; no KLK14 splice-isoform literature found.
- **QH127 KLK6** — excluded. The cited paper (PMID 40680950) is about APP splice isoforms (APP695/751/770) and their interaction with KLK6, not a KLK6 isoform. A dedicated KLK6-isoform paper found by supplementary search (PMID 15207701) reports cloning and tissue expression of KLK6 splice variants (exon 3 or exon 4 skipped) purely at the mRNA level (RT-PCR quantitation); no enzymatic-activity or protein-level functional test is reported — expression_only, excluded per spec.
- **QH128 LCK** — **kept, loss_of_function.** Batch hint (no_signal) came from an off-target paper about a truncated CD4 construct unable to bind Lck (PMID 16886061), with no LCK isoform data. Supplementary search found a dedicated primary paper, PMID 16107303: a rare, naturally occurring LCK mRNA variant with intron B retention + exon 7 skipping (in-frame, net 516 aa vs. 509 aa canonical), whose mRNA is sequestered in the nucleus; the encoded protein is unstable, and a recombinant fragment spanning the insertion plus the SH3 domain fails to bind known SH3-domain partners (Sam68, c-Cbl) in T-cell extracts. Isoform could not be pinned to any UniProt P06239 alternative-products entry (left blank, with notes, rather than excluded, since the sequence change is unambiguous in the paper). Confidence medium: the tested "partner" is an intracellular SH3 adaptor interaction, not a classical ligand/receptor pair, and the authors state the isoform's biological significance "remains to be elucidated."
- **QH129 LHCGR** — excluded. PMID 18433292 identifies a genuine, physiologically expressed cryptic exon (exon 6A) generating a 209-aa, predominantly cytosolic truncated LHCGR protein — a real natural isoform, well characterized at the mRNA/localization level. However, this specific isoform's own ligand binding or signalling activity was never directly tested (only its subcellular localization was shown by immunofluorescence); the paper's functional (cAMP) assay tested a disease mutation's effect on overall transcript ratios/NMD, not the truncated isoform's own activity. Expression_only by spec definition — excluded, but flagged as a strong recurring candidate if a future paper tests its ligand binding directly.
- **QH130 MAG** — excluded. The "truncated form of MAG missing Ig domains 1–2" in PMID 17715351 is a laboratory deletion construct built to map the neurite-outgrowth-inhibition site, not a naturally occurring splice isoform. MAG's two known natural isoforms (L-MAG/S-MAG) differ only in their cytoplasmic tail, not in the Ig ectodomain used here.
- **QH131 NOTCH4** — excluded. PMID 30833663 reports a heterozygous splice-donor variant (c.2865+2T>C) found by exome sequencing in two Parkinson's-disease patients, in the calcium-binding EGF-like domain region of the ectodomain. Genetic association only — no expression or protein characterization of any resulting isoform.
- **QH132 NPFF** — excluded. The splice variant in PMID 12609745 (lacking exon 1, "NPFF2 receptor" / NPGPR) is of the **receptor**, not of the ligand NPFF itself. Off-target gene.

## Class breakdown of kept rows
- loss_of_function: 2 (HRH4, LCK)
- No genuine no_signal, decoy_soluble, decoy_membrane or trap_intracellular rows survived full-text review in this batch.

## Note on the no_signal hint vs. true class
All 22 leads in this batch carried `class_hint = no_signal`, generated from an unreliable keyword match. On full-text review:
- 2/22 turned out to be real, isoform-specific findings, and in both cases the correct class was **loss_of_function**, not no_signal — both are dominant/structurally-compromised isoforms shown to fail a binding test to a defined partner (histamine for HRH4; Sam68/c-Cbl for LCK), which the 2026-11-11/12 decoy and trap criteria explicitly route to loss_of_function rather than decoy_membrane or trap_intracellular.
- One lead (FSHR, QH116) is a textbook, cleanly-tested true no_signal case (splice variants don't bind FSH and don't interfere with the full-length receptor) but had to be excluded here because the primary evidence is mouse, not human, and no human equivalent exists in the literature searched — it is flagged above for possible inclusion in a mouse-species batch.
- One lead (LHCGR, QH129) is a genuine, naturally-expressed, well-localized truncated isoform that looked like a strong trap_intracellular candidate (truncated before the transmembrane domain, kept intracellular) but had to be excluded because its own ligand binding/signalling was never directly tested, only its localization — i.e. expression_only once the indirect disease-mutation functional data is set aside.
- No decoy_soluble or decoy_membrane calls emerged from this batch; the two surviving positives are both loss_of_function, consistent with the broader pattern noted by the authors that decoy classes remain scarce in the literature relative to loss-of-function and off-target noise.

### ho2_hs_b7.md

# HO2 human batch 7 — curation log

Curated 2026-11-13, blind to IsoChat's calls (no file under `resources/isochat_db/`, no gold-standard-miss/binding-site review docs, no other `ho2_*` batch, no heldout report/receptor/ligand files were read). Every PMID below was fetched and checked (abstract/metadata, or full text where available) before use; when the given lead PMID was off-target or under-powered, PubMed was searched for a better primary paper on that gene's isoforms before excluding.

22 candidate rows (QH133-QH154). 3 kept, 19 excluded.

## Kept (3)

- **QH133 — NR1H3 — loss_of_function.** Adipose-tissue sQTL (METSIM cohort) colocalizing with an HDL-cholesterol GWAS signal identifies an NR1H3 (LXRalpha) alternative splice product that lacks the DNA-binding domain and fails to activate transcription in the authors' functional assay (Brotman et al. 2022, PMID 34995504). No evidence the isoform retains oxysterol binding or sequesters a partner, so classed loss_of_function rather than a decoy. Isoform could not be pinned to a UniProt/Ensembl accession (PMC full text blocked by a bot-check); none of UniProt's 3 catalogued NR1H3 isoforms match "lacks DBD" (they instead affect the LBD or N-terminal AF-1).
- **QH141 — THRA — loss_of_function.** The lead PMID (35255520, a 2022 review on TRalpha2) was used to trace the primary functional paper, Yang/Burgos-Trinidad/Wu/Koenig 1996 J Biol Chem (PMID 8910441), which UniProt also cites for isoform function. TRalpha2 (UniProt P10827-1, 490 aa) keeps an intact DNA-binding domain but its alternative C-terminal exon destroys the ligand-binding pocket, so it cannot bind T3 at all; it only weakly dominant-negatives TRalpha1 by competing for DNA/RXR, not by sequestering the hormone, so per the decoy criterion this is loss_of_function, not a decoy class.
- **QH143 — VLDLR — competent.** Sakai et al. 2009 Brain Res (PMID 19393635) directly compared human VLDLR splice variants: VLDLR-III (skips the exon encoding the 3rd LDL-receptor class-A repeat) shows the *highest* apoE/beta-VLDL binding capacity of all variants tested, in vitro and in vivo — an alternative isoform that still signals classically but with altered (increased) affinity. UniProt isoform accession left blank: VLDLR-III doesn't match either of UniProt's 2 catalogued human isoforms (which differ in the O-linked sugar domain/exon 16, not exon 4).

## Excluded (19)

- **QH134 — NRXN1.** PMID 42696786 (2026, C. elegans in vivo dissection): patient 3' deletion isoforms show mixed no-effect / partial-rescue / gain-of-function behavioral phenotypes in a heterologous nematode assay; "aberrant accumulation"/puncta described for several isoforms reads as misfolding/aggregation, not a clean topogenic retention signal. Excluded for classification ambiguity (doesn't map cleanly to any spec class) and because isoform structure/identity isn't resolved precisely enough in the abstract to pin a UniProt/Ensembl accession.
- **QH135 — NRXN2.** PMID 30076746 is actually about NRXN3 (its "alpha isoform"), not NRXN2 — gene/paper mismatch. Even the NRXN3 content is a genomic exonic deletion segregating with autism/neuropsychiatric phenotypes in one family (clinical/genetic association), with no experimental test of the resulting protein's binding or signalling. Excluded: off-target gene + no functional isoform testing.
- **QH136 — NRXN3.** Same paper (PMID 30076746): rare exonic deletion case-report/family segregation study; genetics/phenotype only, no biochemical or signalling assay of the isoform. Excluded: expression/genetics-only, not isoform-specific functional evidence.
- **QH137 — NTS.** PMID 26031236 is about ATP7B (Wilson's disease exonization), entirely unrelated to NTS/neurotensin. Excluded: wrong gene (off-target retrieval).
- **QH138 — PF4.** PMID 7797488 tests wild-type PF4 against VEGFA splice isoforms (VEGF121 vs VEGF165); no PF4 isoform is described or tested. Excluded: off-target — the isoform in this paper belongs to VEGFA, not PF4.
- **QH139 — RXFP2.** PMID 32800774 (review) only states, without citation or specifics, that RXFP2 "is subject to alternative splicing to yield a variety of possibly inactive or antagonistic molecules." No named isoform, no primary paper found describing a specific tested RXFP2 splice isoform. Excluded: no isoform-specific experimental evidence.
- **QH140 — TGFBR1.** PMID 31959851 (asthma GWAS): the TGFBR1 finding is a 3' UTR SNP with an eQTL effect ("gain of function" inferred from expression), not a defined alternatively-spliced protein isoform. Excluded: SNP/eQTL, not a splice isoform.
- **QH142 — TNFRSF8.** Same paper (PMID 31959851): the TNFRSF8 finding is a missense coding SNP that reduces surface and soluble TNFRSF8 levels — a point-mutant allele, not an alternatively-spliced isoform. Excluded: missense variant, not a splice isoform.
- **QH144 — ADIPOR1.** PMID 17697862 is about adiponectin (ligand) oligomeric isoforms (HMW/trimer/hexamer — not splice-derived) and ADIPOR1 mRNA expression levels in transplant/dialysis patients; no ADIPOR1 splice isoform is described or tested. Excluded: off-target/expression-only.
- **QH145 — ADIPOR2.** Same paper/reason as QH144. Excluded: off-target/expression-only.
- **QH146 — AKR1C3.** PMID 24964373: the "splice variants" note in the abstract ("COX2PAN") refers to COX2/PTGS2, not AKR1C3; no AKR1C3 isoform data anywhere in the paper. Excluded: off-target.
- **QH147 — ANGPTL4.** PMID 31862408: the spliced isoform characterized (HM1-3) belongs to the lncRNA HOTAIRM1; ANGPTL4 is only a downstream hypoxia-pathway target gene affected by HM1-3 knockdown, not itself alternatively spliced here. Excluded: off-target.
- **QH148 — APP.** PMID 11447837 describes a glycosylation-state-dependent (post-translational, not splicing) difference in APP secretion vs. perinuclear retention. Excluded: wrong mechanism (PTM, not an alternatively-spliced isoform); no clean APP trap/signal-peptide-loss splice isoform found on a follow-up check.
- **QH149 — BDNF.** PMID 39977257 is about the TrkB/NTRK2 receptor isoforms (full-length TrkB-F vs. truncated, decoy-like TrkB-T1), not a BDNF ligand isoform — gene mismatch. Even for NTRK2 this paper is only a clinical PBMC expression-correlation study (vs. relapse), not a functional isoform test, so it would be expression_only regardless. Excluded: wrong gene + expression-only evidence.
- **QH150 — C3.** PMID 30413532: "nuclear factor of activated T cell isoform c3" = NFATC3 (a transcription factor), unrelated to complement C3 — a gene-name collision. Excluded: off-target.
- **QH151 — C4A.** PMID 16532521: C4A and C4B are paralogous genes distinguished by copy-number variation (gene dosage), not alternatively-spliced isoforms of one gene; the paper is a gene-dosage quantification method with no functional isoform testing. Excluded: wrong mechanism (paralog/CNV, not splicing).
- **QH152 — C5.** PMID 25159093: again "isoform c3" = NFATC3, alongside the TRPC5 ion channel; no complement C5 content anywhere. Excluded: off-target (gene-name collision).
- **QH153 — CCL15.** PMID 16034099: the delta23/delta26/delta21 CCL15 forms are proteolytic (cathepsin G / elastase) N-terminal truncation products generated post-translationally in blood/hemofiltrate, not alternatively-spliced mRNA isoforms. Excluded: wrong mechanism (proteolysis, not splicing) — outside this gold standard's alternative-splicing scope, despite being a genuine gain-of-function positive-control-style finding.
- **QH154 — CCL27.** This is the best near-miss in the batch. The review (PMID 12718728) led to two strong primary papers: Baird et al. 1999 J Biol Chem (PMID 10559234) and Gortz et al. 2002 J Immunol (PMID 12133963), describing "PESKY," an alternatively spliced CCL27/Eskine isoform that replaces the signal peptide with a nuclear-targeting sequence and is retained intracellularly/nuclear instead of secreted — a textbook trap_intracellular mechanism (topogenic, SP loss + nuclear routing, chemokine body otherwise intact). However, both primary papers establish this in the **mouse** ortholog (murine ES-cell discovery, mouse 3T3-cell overexpression; "Eskine"/murine chromosome 4). Checked human CCL27 (UniProt Q9Y4X3) directly: only one canonical sequence is listed, no ALTERNATIVE PRODUCTS/isoforms section; Ensembl (ENSG00000213927) lists a single protein-coding transcript (CCL27-201); an independent web search also found no human-specific nuclear-isoform paper, only confirmation that the nuclear PESKY splice form is mouse-documented. Excluded from this *human* batch for species-identity reasons (species = mus_musculus, not homo_sapiens, despite "PESKY" appearing as an NCBI gene-symbol synonym for human CCL27). **Recommended for the mouse HO2 batch as gene Ccl27, class trap_intracellular, PMIDs 10559234 + 12133963.**

## Trap_intracellular flag

No `trap_intracellular` row survived into the kept set for this human batch. The one strong candidate found (QH154, CCL27/PESKY) is genuine trap_intracellular biology but is mouse-only evidence (Ccl27/Eskine) — flagged above for the mouse batch instead of being kept here under the wrong species.

### ho2_hs_b8.md

# HO2 batch b8 (human) — curation notes

22 leads, all with `class_hint = trap_intracellular`. 6 kept, 16 excluded. **0 genuine `trap_intracellular` cases confirmed** — every lead's "nuclear/cytoplasmic/intracellular" keyword hit turned out to describe something other than a topogenic retention of the CellChatDB gene itself (see per-row notes below). This continues the pattern reported for the prior 7 human batches (0/7).

Curated 2026-11-13, blind to the IsoChat calls and to all other `ho2_*` files; AI-assisted, to be checked by the authors.

## Excluded (16)

- **QH155 CCL5** — off-target. PMID 29208683 is about FAK/IL-33/soluble-ST2 (sST2) biology; CCL5 is only a downstream NF-κB target gene, no CCL5 isoform described or tested.
- **QH156 CCR1** — off-target. PMID 11449371 tests LD78β isoforms of the *ligand* MIP-1α/CCL3L1 binding to CCR1/CCR3/CCR5; no CCR1 receptor isoform is tested.
- **QH157 CCR3** — off-target, same paper/reason as QH156: a ligand isoform (LD78β) is tested, not a CCR3 isoform.
- **QH158 CCR4** — off-target. PMID 28591869 is about CNOT7 splicing inside the unrelated CCR4-NOT mRNA-deadenylation complex, not the chemokine receptor CCR4 (name collision only).
- **QH160 CD34** — off-target. PMID 29966078 is about a DLX-4 homeodomain-mimetic peptide; CD34+ cells are only the assay's cell type, no CD34 isoform involved.
- **QH161 CD36** — excluded: alternatively spliced CD36 transcripts detected in PBMC by RT-PCR only (PMID 10553499, expression_only); no protein expressed/tested functionally. A follow-up search for a genuine functional/trafficking isoform of CD36 did not turn up a citable primary paper.
- **QH163 CD47** — off-target. PMID 29463646 is about IDH1-mutation-driven transcriptional (PKM2/β-catenin/BRG1) regulation of CD47 mRNA/protein *levels*; no CD47 isoform.
- **QH164 CD55** — excluded: SNRNP70-driven CD55-Δe10 (exon 10 skip, PMID 39704173) promotes osteosarcoma proliferation/migration and correlates with an ADGRE5(CD97)/CD55 signal inferred from scRNA-seq + CellChat analysis only; no direct binding or secretion assay, and which structural module exon 10 affects is not characterized, so no confident class call could be made (could plausibly be a known soluble-DAF-type event, but unconfirmed).
- **QH167 CHAT** — excluded: the 82-kDa ChAT isoform (PMID 39528509) is a primate-specific nuclear-targeted form of an intracellular enzyme (acetylcholine synthase), not a secreted/surface ligand; in the AD model it mislocalizes nucleus→cytoplasm with disease progression, which is not a topogenic trap of a signalling-competent secreted form and does not fit the CellChat ligand/receptor-signalling framework.
- **QH168 COL1A1** — off-target. PMID 11867614 is about Nmp4 nuclear-matrix transcription-factor splice variants that regulate the COL1A1 promoter; no COL1A1 isoform tested.
- **QH170 COMP** — excluded: the review (PMID 41412253) states that aberrant isoforms of transformed cells are retained intracellularly, but the concrete primary paper found (Hanitrarimalala et al. 2024, PMID 38965233) tested full-length COMP together with an engineered ER-retention construct (COMP-KDEL) as a tool, not a natural splice isoform; no natural intracellular COMP isoform could be pinned.
- **QH171 CR2** — off-target. PMID 14719374 is a general review of CR2/CD21 and autoimmunity; the "alternatively spliced gene product" it mentions is CR1, not CR2, and no specific CR2 isoform is tested.
- **QH172 CSF2** — off-target. PMID 20696773 is about a nuclear-targeted CK1α splice isoform (CK1αLS) that regulates CSF2 transcription; no CSF2 isoform.
- **QH173 CX3CL1** — off-target. PMID 23143793 is about the NADPH-oxidase isoform Nox5 acting upstream of CX3CL1 induction; no CX3CL1 isoform.
- **QH174 CXCL1** — off-target. PMID 15905535 is about PKC isoforms downstream of CXCR1/CXCR2 signalling; no CXCL1 isoform.
- **QH176 CXCL13** — off-target. PMID 24671418 is about a Traf3 splice isoform (Traf3ΔE8) controlling non-canonical NF-κB and CXCL13 transcription; no CXCL13 isoform.

## Kept (6)

- **QH159 CD1D → decoy_soluble**, isoform "CD1d V2" (lacks exons 4+5). Follow-up from PMID 11006091 (+ 14719188): soluble CD1d retaining the intact antigen-binding α1/α2 groove but lacking the β2m-binding/TM exons. Evidence is structural only (no binding assay), medium confidence; flagged caveat that losing the β2m-binding domain could instead mean mis-folding (→ loss_of_function). class_hint (trap_intracellular) was a false positive on "soluble, secreted" language.
- **QH162 CD46 → competent**, isoform "CYT-2" (23-aa cytoplasmic tail, exon 13 included) vs CYT-1 (16-aa tail). Found via follow-up search, PMID 10657632: both isoforms reach the surface with identical complement-binding ectodomain; only CYT-2 is Src/Lck-phosphorylated, giving isoform-specific signalling. class_hint false positive on "cytoplasmic tails" language.
- **QH165 CD6 → loss_of_function**, isoform "CD6ΔD3" (isoform 7, UniProt P30203-7). Found via follow-up search, PMID 17371992 (Castro et al. 2007): exon-5 skip deletes the ALCAM-binding SRCR domain 3; surface-expressed but does not bind ALCAM/CD166 and fails to reach the immunological synapse. class_hint false positive — it's excluded from binding, not from the cell.
- **QH166 CEACAM1 → competent**, isoform "CC1-L" (long cytoplasmic tail, UniProt P13688-1) vs CC1-S (P13688-8). From the batch's own PMID 36719377: identical extracellular Ig domains, cytoplasmic-tail-length difference only; CC1-L actively suppresses neutrophil NETosis via S1PR2/S1PR3-autophagy signalling, shown in mouse + human liver-transplant data. class_hint false positive on "short and long cytoplasmic isoforms" language.
- **QH169 COL2A1 → competent**, isoform "type IIA procollagen" (UniProt P02458-2, retains exon-2 cysteine-rich NH2-propeptide domain). Batch lead PMID (17580305, TIA-1) was off-target (splicing-regulator paper, not a functional test); primary binding evidence found via follow-up search is Zhu et al. 1999 (PMID 10085302): IIA propeptide binds TGF-β1/BMP-2, IIB (exon-2-skipped) does not.
- **QH175 CXCL11 → reassigned to CXCR3, competent**, isoform "CXCR3-alt" (isoform 3, UniProt P49682-3). PMID 15528361: exon-skipping variant of the *receptor* CXCR3 (not the ligand CXCL11 of the original lead) replaces the C-terminal TM6/TM7 region, yet still reaches the surface and mediates CXCL11-induced activity. Gene column changed from CXCL11 to CXCR3 to match the isoform actually characterized.

### ho2_hs_b9.md

# HO2 human batch 9 (ho2_hs_b9) — curation log

7 leads, all `class_hint = trap_intracellular`, all flagged unreliable by the miner. Each gene was
checked against its given PMID (fetched in full) and then against its own isoform literature on
PubMed and UniProt (`cc_alternative_products`), independently of the given paper. **All 7 excluded —
0 kept.** No genuine `trap_intracellular` case was confirmed for human in this batch (consistent
with 0/8 in the prior human HO2 batches).

## Excluded (7/7)

- **QH177 — CXCL5 (ligand) — excluded.** PMID 15100312 is off-target: it is about IL-6 soluble-receptor
  (sIL-6R) splice/proteolytic isoforms inducing *CXCL5 transcription*, not about a CXCL5 protein isoform.
  Targeted search found no CXCL5 splice isoform anywhere: UniProt P42830 has no
  `ALTERNATIVE PRODUCTS` block. The only documented CXCL5 "isoforms" in the literature are N-terminally
  proteolytically truncated, secreted, more-potent mature forms (ENA-78(8-78)/(9-78); Wuyts et al.
  1999, PMID 10095777) — processing variants, not splice isoforms, and not retained intracellularly.
  No match for any class.

- **QH178 — CXCL6 (ligand) — excluded.** Same off-target source PMID 15100312 (sIL-6R isoforms regulating
  CXCL6 transcription). UniProt P80162 has no curated alternative products (only one untested,
  unreviewed Ensembl-predicted transcript, D6RF92). Extensive literature (Wuyts/Van Damme/Proost
  group, e.g. PMID 9330312, 10570306, 12396718, 12533683) documents only N-/C-terminal proteolytic
  truncation isoforms of secreted GCP-2 (e.g. GCP-2(9-78)), all secreted and more active than the
  intact form — no splice isoform, no retention phenotype, no match for any class.

- **QH179 — CXCR1 (receptor) — excluded.** PMID 15905535 is off-target: it studies PKC-epsilon isoform
  activation downstream of CXCR1/CXCR2/CCR5, not a CXCR1 protein isoform. UniProt P25024 has no
  alternative products. Broader PubMed search ("CXCR1 isoform") returned only point-mutant structural
  studies (e.g. PMID 37588755, a Lys/Glu salt-bridge mutant) and no natural splice variant with a
  retention or decoy phenotype. No match for any class.

- **QH180 — CXCR2 (receptor) — excluded.** Same off-target PMID 15905535; its "ΔCXCR2" is an engineered
  cytoplasmic-tail-deletion lab construct used to study internalization, not a natural isoform, and it
  remains plasma-membrane-localized (would not fit `trap_intracellular` even if natural). UniProt
  P25025 has no alternative products. The only other isoform-adjacent hit is a purely computational
  AlphaFold2/ClusPro docking study (PMID 38003455) predicting that "highly truncated isoforms" of
  CXCR2 (and CXCR7/CCR2/CCR7) could block receptor dimerization — in silico prediction only, no
  expressed/tested protein, no evidence of binding or of intracellular retention. No match for any
  class.

- **QH181 — CYP11B2 (ligand) — excluded.** PMID 26658226 is off-target: it is about CYP11B1/CYP11B2
  metabolizing the xenobiotic steroid oral turinabol, nothing about isoforms. UniProt P19099 has no
  alternative products; a dedicated PubMed search for CYP11B2 splice variants/truncation returned zero
  hits. CYP11B2 (aldosterone synthase) is a single-transcript mitochondrial enzyme with no documented
  splice isoforms; it is also not a cell-surface/secreted signalling protein, so the topogenic
  "trap" framing (signal peptide/anchor loss, ER retention, nuclear routing) does not meaningfully
  apply. No match for any class.

- **QH182 — DIO3 (ligand) — excluded.** PMID 39527910 is off-target: it is an adipose-tissue gene
  expression study (diet-induced weight loss) where DIO3 mRNA is one of several measured transcripts,
  not an isoform paper. UniProt P55073 has no alternative products. DIO3 (type III iodothyronine
  deiodinase) is encoded by a single-exon, intronless gene — confirmed for the mouse ortholog
  (Hernandez et al. 1999, PMID 9886816, used here only as supporting gene-structure evidence, not as
  a primary isoform-testing paper) and consistent with the absence of any UniProt isoform annotation
  for human DIO3. No splice isoform is possible, which rules out `trap_intracellular` or any other
  splice-isoform class for this gene.

- **QH183 — DKK1 (antagonist) — excluded.** PMID 41898441 is off-target: a breast-cancer tissue-
  microarray/IHC study of KLF-4, KLF-5, ERβ, cyclin D1, E-cadherin and cytoplasmic Dkk1 protein
  expression as prognostic markers — Dkk1 is one bystander marker, not the subject of any isoform
  claim. UniProt O94907 has no alternative products. Targeted search found reports of a nuclear
  sub-pool of full-length DKK1 protein in normal and malignant colorectal epithelium (e.g. Diep et al.,
  Oncotarget) — this is a dual subcellular distribution of the single canonical secreted protein, not
  a separately encoded, retained isoform, so it does not meet the "one specific isoform" bar required
  for `trap_intracellular` (or any class). No match.

## Kept (0/7)

None.

---

## HO2 generic harvest batches (mouse)

### ho2_mm_b1.md

# HO2 mouse batch 1 (ho2_mm_b1.tsv) — curation log

22 leads reviewed. 4 kept, 18 excluded. Curated 2026-11-13, blind to IsoChat's calls and to all prior held-out/gold-standard curation files; AI-assisted, to be checked by the authors.

## Excluded (18)

- **QM001** Abca1 (PMID 35953814) — off-target: the "isoforms" in the matched sentence (LAP/LIP) belong to the transcription factor C/EBP-beta, which regulates ABCA1 transcription; no ABCA1 protein isoform is described.
- **QM002** Ackr4 (PMID 39298333) — off-target: the alternatively spliced isoforms are of p53 (Trp53); Ackr4 is only a downstream p53 target gene whose expression/level changes, not itself alternatively spliced.
- **QM004** Acvrl1 (PMID 30571259) — off-target: the isoform rescuing the Acvrl1+/- vascular phenotype is a membrane or soluble VEGFR1 (Flt1) transgene, not an Acvrl1 isoform.
- **QM005** Adgrb1 (PMID 38941066) — expression_only: novel N-terminally-truncated BAI1 isoforms from an alternative intron-17 promoter are confirmed by immunoblot/RT-PCR/promoter-luciferase assay, but the paper explicitly states their function "remains to be determined" — no binding, signalling, localization, or in vivo functional test.
- **QM006** Adipoq (PMID 26201081) — off-target: the isoform discussed is PPARG2 (a transcription-factor splice variant); Adipoq is only measured as a downstream expression marker.
- **QM007** Adipor1 (PMID 25696921) — off-target: "GRK isoform" = GRK2, a kinase paralog that phosphorylates AdipoR1; no AdipoR1 splice isoform is described.
- **QM008** Adipor2 (PMID 35916061) — off-target/expression_only: TDP-43 loss causes cryptic-exon inclusion in Adipor2 mRNA, used only as a splicing biomarker of TDP-43 dysfunction in an ALS senescence-biomarker study; no distinct Adipor2 protein isoform was isolated or functionally characterized (the measured effect is reduced total AdipoR2 level, not a tested isoform product).
- **QM009** Adm (PMID 23355395) — off-target: the isoforms described (Prrx1a/Prrx1b) belong to the transcription factor Prrx1; Adm/ADM is only the tissue context (acinar-ductal metaplasia), not a gene with a described isoform here.
- **QM010** Adora1 (PMID 36980872) — trivia/expression_only: a transcriptome-wide alternative-splicing landscape study; Adora1 is one of many genes noted as differentially spliced between aggressive and control mice with no isoform-specific functional test of any named Adora1 protein variant.
- **QM011** Agrp (PMID 38145289) — excluded: the paper precisely names three Agrp transcript isoforms (Agrp-A/B/C, distinct first exons), but the functional data (KLF4/ERK regulation, tissue-specific mRNA abundance) concern transcriptional/promoter-level control of isoform mRNA levels, not an experimentally tested functional difference between the encoded AgRP peptides themselves; does not clear the bar for isoform-specific protein function.
- **QM013** Aldh1a1 (PMID 41402250) — off-target: a chemical-biology paper on a photosensitizer probe selective for the ALDH1A1 enzyme over "other ALDH isoforms" (i.e. paralogous enzymes such as ALDH1A2/1A3), not splice isoforms of Aldh1a1.
- **QM014** Aldh1a2 (PMID 19190084) — off-target: "Aldh1a2, an isoform of Aldh1a" uses "isoform" to mean a paralogous family member (vs Aldh1a1/1a3), not an alternatively spliced isoform of the same gene.
- **QM015** Aldh1a3 (PMID 28581514) — off-target: the "isoform-specific ALDH1 inhibitor" targets the paralogs ALDH1A1 vs ALDH1A3 (different genes), not splice isoforms of Aldh1a3.
- **QM016** Alk (PMID 23814019) — off-target: the "tumor-specific isoform" is of pyruvate kinase (PKM2, a different gene) phosphorylated by ALK; no Alk isoform is described.
- **QM017** Alox5 (PMID 23246375) — off-target: compares the paralogous enzymes ALOX5 vs ALOX15 ("LOX-isoforms") via site-directed mutagenesis; not an alternatively spliced Alox5 isoform.
- **QM018** Amh (PMID 18445271) — off-target: the isoforms are WT1 +KTS/-KTS splice variants regulating the Amh promoter; no Amh protein isoform is described.
- **QM019** Angpt1 (PMID 33571136) — off-target/wrong gene: the alternatively spliced isoforms described (ANGPT2443, ANGPT2-DAP) belong to Angpt2, not Angpt1 (see QM020, which carries this finding under the correct gene).
- **QM021** Abca1 (PMID 12401893) — excluded: describes human Tangier-disease patient truncating point/nonsense mutations in ABCA1, tested in human fibroblasts/Cos-7 cells; a disease mutation, not a naturally occurring mouse alternative-splicing isoform.

## Kept (4)

- **QM003** Acvr2b — `competent`: knock-in mice expressing only the shortest splice isoform (ActR-IIB4/Acvr2b4, lacking two alternatively-spliced segments flanking the TM domain) are largely normal and substantially rescue the Acvr2a-null;Acvr2b-null lethal phenotype, i.e. the isoform retains receptor function (reduced activin-A affinity per UniProt, but not loss of function).
- **QM012** Alcam — `competent`: two mouse Alcam splice variants differing by a 13-aa, negatively-charged stalk segment differ in susceptibility to ADAM17-mediated shedding, but the ligand-binding Ig-domains are untouched, so both are expected to remain adhesion-competent at the membrane.
- **QM020** Angpt2 — `ligand_antagonist`: the naturally occurring, lower-oligomeric ANGPT2443 isoform (and its further-cleaved monomeric fragment ANGPT2-DAP) binds TIE2 but, lacking normal self-oligomerization, fails to cluster/activate it, acting as a competitive antagonist of ANGPT1-TIE2 signalling in vivo and in vitro (primary PMID 33037065, substituted for the batch's matched commentary PMID 33571136).
- **QM022** Adora1 — `loss_of_function`: the inflammation-induced, N-terminally truncated Adora1-Var splice isoform is dominant-negative via heterodimerization with full-length Adora1, not via shown/intact adenosine binding, so it is classified loss_of_function rather than decoy_membrane per the gold-standard decoy criterion (primary PMID 24264405, substituted for the batch's matched secondary PMID 24682832).

### ho2_mm_b2.md

# HO2 mouse batch 2 (ho2_mm_b2) — curation log

22 leads, all with `class_hint = decoy_membrane` (mouse). Curated 2026-11-13, blind to IsoChat's calls.
General finding: as in the human decoy_membrane/decoy_soluble batches, almost every lead's "truncated /
dominant-negative isoform" sentence refers to an **engineered, overexpressed truncation construct** used
as a research tool (not a naturally alternatively-spliced isoform of the named gene), or to a **different
gene entirely** picked up by keyword co-occurrence (e.g. "CCl4" the chemical vs. "Ccl4" the gene; a
dominant-negative isoform of some unrelated transcription factor or GTPase mentioned in the same sentence
as the CellChat gene). One gene (Cd40) yielded genuine, isoform-specific, functionally tested alternative
splice forms, including two decoy_membrane isoforms — the first confirmed binding-plausible decoy_membrane
calls in this keyword bucket.

## Kept (3 rows, 1 lead)

- **QM037 — Cd40 — decoy_soluble** (isoform II, P27512-2, 203 aa). Real mouse alternative-splicing event
  (exon 6 skipped) identified and functionally tested by Tone et al. 2001 (PMID 11172023): secreted,
  dominant-negative in mouse RAW264 cells (IL-12 p40 reporter). Direct CD40L binding shown only for the
  human orthologous isoform ("CD40-6", Eshel et al. 2008, PMID 18849075) — confidence downgraded to medium
  for the cross-species binding evidence. Original lead PMID (22488364) was off-target and discarded.
- **QM037 — Cd40 — decoy_membrane** (isoform III, P27512-3, 234 aa). Membrane-expressed, intact
  extracellular CD40L-binding ectodomain, 19-aa replacement cytoplasmic tail; surface expression (flow
  cytometry) and loss of signalling (IL-12 p40 reporter) both confirmed in mouse RAW264 cells. High
  confidence. PMID 11172023.
- **QM037 — Cd40 — decoy_membrane** (isoform IV, P27512-4, 222 aa). Same as isoform III but with a 7-aa
  replacement tail. High confidence. PMID 11172023.

## Excluded (21 leads)

- **QM023 — Alcam — excluded.** PMID 16204050: "truncated, dominant-negative ALCAM" reduces MMP-2
  activation in a melanoma xenograft model. On-target gene, but the truncated construct reads as an
  engineered (overexpressed) cytoplasmic-tail-truncated transgene from this group's earlier work, not a
  named, naturally alternatively-spliced isoform; exon structure/identity not given in this paper. No
  better isoform-specific paper found on a follow-up search (Alcam + splice/soluble isoform).
- **QM024 — Amh — excluded.** PMID 22539677 is about a dominant-negative thyroid hormone receptor alpha1
  isoform (TRα-AMI) expressed in Sertoli cells using the Amh-Cre driver; AMH itself is not the isoform
  under study (off-target / keyword co-occurrence via "AMH-Cre"). Follow-up search found genuine
  dominant-negative splice variants of the AMH **receptor** (Amhr2Δ2, Amhr2Δ9/10; PMID 23624077,
  FEBS Lett 2013) but that is a different gene (Amhr2, receptor) not in this lead's scope (gene = Amh,
  ligand) and not one of the 22 candidates, so no row was added for it.
- **QM025 — Bmp4 — excluded.** PMID 12905017: constitutively-active/dominant-negative isoforms are of the
  BMP **receptors** BMPR-1A/1B (point-mutant kinase constructs), not of BMP4 itself; off-target for Bmp4.
- **QM026 — Ccl1 — excluded.** PMID 12645948: the dominant-negative isoform is of the small GTPase M-RAS,
  used as a pathway-inhibitor tool downstream of CCR8 signalling; unrelated to any Ccl1 splice isoform.
- **QM027 — Ccl2 — excluded.** PMID 27212623: "Met-CCL2 (Y13A S21K Q23R)" is an engineered point-mutant
  decoy protein (GAG-affinity-enhanced, GPCR-activation-dead), not a naturally spliced isoform.
- **QM028 — Ccl4 — excluded.** PMID 24273171 is about CCl4 (carbon tetrachloride) liver-toxicity and a
  dominant-negative isoform of C/EBPβ (C/EBPβ-LIP, generated by alternative translation initiation, not
  splicing); wrong gene entirely (CCl4 chemical vs. Ccl4 chemokine gene — string-match false positive).
- **QM029 — Ccl5 — excluded.** PMID 20090949: "Met-CCL5" and "(44)AANA(47)-CCL5" are engineered point/motif
  mutants (dual CCR1/CCR5 antagonist; GAG-binding-dead), not natural splice isoforms.
- **QM030 — Ccr1 — excluded.** Same paper (PMID 20090949) as Ccl5 above; the antagonists are engineered
  CCL5 ligand variants, not a Ccr1 receptor isoform.
- **QM031 — Ccr5 — excluded.** Same paper (PMID 20090949); not a Ccr5 isoform. Follow-up search for a
  natural CCR5 splice decoy found nothing.
- **QM032 — Ccr8 — excluded.** PMID 12645948, same as Ccl1 above (M-RAS dominant-negative, off-target).
- **QM033 — Cd34 — excluded.** PMID 25370416: the dominant-negative isoform is IKAROS (IK6), expressed in
  CD34+ cells; off-target for Cd34 (CD34 is just the cell-surface marker used to isolate the cells).
  Follow-up search found a genuine, old (1992/1993) mouse/human CD34 alternative-splicing event
  (full-length 73-aa vs. truncated 16-aa cytoplasmic tail; extracellular selectin/mucin domain unchanged)
  with a documented functional difference (full-length, not truncated, blocks M1 myeloid differentiation;
  full-length promotes altered bone-marrow/thymus homing in vivo) — but the assay is about differentiation/
  trafficking via the cytoplasmic tail, not a clean "binds ligand but doesn't signal" or "doesn't bind"
  readout against CD34's CellChat-annotated ligand role (CD34/SELL pathway), so it was left out rather than
  force-mapped to a class without reading the primary papers in full.
- **QM034 — Cd36 — excluded.** PMID 23936544: the truncated dominant-negative receptor is TGF-β receptor
  II (Tgfbr2), stably transfected to block autocrine TGF-β feedback; off-target for Cd36 (CD36 is the
  scavenger receptor whose activation is the actual readout). Follow-up search found only engineered
  truncated-CD36 constructs and uncharacterized PBMC splice clones (exon skipping), none with a tested
  ligand-binding readout for a named natural isoform.
- **QM035 — Cd38 — excluded.** PMID 9160665: "trans-dominant negative mutation" is a dominant-negative
  retinoic-acid-receptor-alpha mutant (point mutant, HL-60R cell line) regulating CD38 **expression**
  transcriptionally; off-target and not an isoform of CD38 itself.
- **QM036 — Cd4 — excluded.** PMID 38056350: dominant-negative isoform is of PBX1 (PBX1-D), overexpressed
  in CD4+ T cells; off-target for Cd4 (CD4 just denotes the cell population).
- **QM038 — Cd47 — excluded.** PMID 36768931: the "oncogenic decoy" is MYCNOS (an MYCN-antisense lncRNA)
  whose induction is CD47-regulated; not an isoform of CD47 itself. Follow-up search found only
  cytoplasmic-tail splice variants of CD47 (ectodomain/SIRPα-binding region unchanged across all of them),
  with no isoform-specific decoy/loss-of-function test.
- **QM039 — Cdh11 — excluded.** PMID 20605916: the dominant-negative truncated cadherin construct is for
  N-cadherin (Cdh2), referenced for context; Cdh11 itself is only studied via knockout, not an isoform.
- **QM040 — Cdh2 — excluded.** PMID 17002573: "targeted expression of a dominant-negative truncated form
  of N-cadherin" refers to a well-known engineered transgene (extracellular-domain-truncated NCAD construct
  used across this group's bone papers), not a named naturally-spliced isoform with a documented exon
  structure; no qualifying natural Cdh2 splice isoform found on follow-up search.
- **QM041 — Cntf — excluded.** PMID 12126945: the dominant-negative point mutation is in the unrelated
  rds/peripherin-2 gene (photoreceptor degeneration model); "secreted CNTF" here is an AAV-delivered
  engineered construct (CNTF normally lacks a signal peptide) for gene therapy, not a natural splice
  isoform. Off-target and no natural decoy isoform found for Cntf on follow-up search.
- **QM042 — Cntnap2 — excluded.** PMID 29788201: all variants studied (R1119H, N407S, I869T, G731S) are
  point missense mutations, not alternatively-spliced isoforms; excluded per the point-mutation rule. No
  natural CNTNAP2/Caspr2 splice decoy found on follow-up search (only proteolytic ectodomain shedding is
  described in the literature, out of scope per the spec).
- **QM043 — Col1a1 — excluded.** PMID 15598659: the truncated dominant-negative isoform is p20 C/EBPβ
  (generated by alternative translation initiation of Cebpb, not splicing of Col1a1); the Col1a1 promoter
  is only used to drive the transgene. Off-target for Col1a1.
- **QM044 — Col2a1 — excluded.** PMID 17904922: the dominant-negative truncated protein is NFIB (a
  gene-trap mutant), not a Col2a1 isoform; off-target. Follow-up search found a genuine, well-studied
  Col2a1 alternative-splicing event (type IIA, with an extra 69-aa cysteine-rich N-propeptide exon, vs.
  type IIB; PMID 10085302, human) where the IIA N-propeptide binds and sequesters BMP-2/TGF-β1 — but this
  activity is in an entirely different signalling axis (BMP/TGF-β ligand sequestration by the cleaved
  propeptide) from Col2a1's CellChat-annotated role (COLLAGEN ligand for integrins/CD44/SDC4), and the
  mature, processed collagen itself is identical between the two splice forms once the propeptide is
  cleaved — judged out of scope for a decoy/antagonist call against Col2a1's own pathway, so left out.

### ho2_mm_b3.md

# HO2 mouse batch 3 (ho2_mm_b3) — curation log

22 leads reviewed (17 `decoy_membrane`-hinted, 5 `decoy_soluble`-hinted). All `class_hint` values were keyword
guesses off "dominant negative"/"soluble" language and turned out to be unreliable for this batch: most rows were
off-target (the dominant-negative/soluble entity discussed in the abstract is a different gene than the lead's
`gene` column, or an engineered construct/point mutant, not a naturally alternatively-spliced isoform of the lead
gene). 2 of 22 kept; both reclassified away from their `class_hint`.

## Kept (2)

- **QM057 — Epor — `loss_of_function`** (hint: decoy_membrane). Genuine natural isoform: "DA-EpoR", an
  N-terminally truncated EpoR transcribed from an alternative transcription start site, found endogenously in
  substantia nigra dopaminergic neurons (Marcuzzi et al. 2016, PMID 27488413) and shown by STAT5-phosphorylation
  assay to act as a dominant-negative when co-expressed with full-length EpoR. Kept but downgraded from the hinted
  decoy_membrane to loss_of_function: EPO binding by the truncated receptor itself was never tested, the N-terminal
  truncation likely removes part of the extracellular ligand-binding (CRH) module, and a later review states the
  mechanism "has not yet been characterized" — so the decoy/binding-intact criterion is not met. Confidence medium.

- **QM065 — Btla — `decoy_soluble`** (hint: decoy_soluble, confirmed). The batch's own PMID (19923459) is an
  engineered plasmid-expressed BTLA ectodomain (psBTLA), not a natural isoform, so it does not by itself justify a
  keep. A better, isoform-specific primary paper was found: Monaghan et al. 2018 (PMID 30134817) used deep RNA-seq/
  rMATS in a mouse critical-illness model and identified a natural alternative 3' splice site upstream of exon 4
  that creates a premature stop codon, so only exons 1–3 (signal peptide + most/all of the HVEM-binding Ig-V
  ectodomain) are translated — a genuine soluble decoy isoform (sBTLA), distinct from a separate exon-3-skipping
  event that destroys the Ig domain. The original engineered-ectodomain paper (19923459) is kept as secondary
  support that the free BTLA ectodomain binds HVEM. Confidence medium (native isoform's own binding/translation not
  directly confirmed; surrogate Fc-fusion constructs used in both supporting papers).

## Excluded (20)

- **QM045 — Col4a1** (decoy_membrane). Off-target: paper is about dominant *missense point mutations* (glycine
  substitutions in the collagen triple-helix) in an allelic series, not an alternatively-spliced isoform.
- **QM046 — Col6a1** (decoy_membrane). Off-target: CRISPR knock-in point mutation (p.Gly293Arg), not a splice
  isoform.
- **QM047 — Cxcr4** (decoy_membrane). Off-target: the "dominant negative variant" in the abstract is of STAT3, an
  unrelated downstream transcription factor, not a Cxcr4 isoform. No Cxcr4 splice-isoform/decoy paper found on
  follow-up search.
- **QM048 — Dbh** (decoy_membrane). Off-target: the dominant-negative construct (ACREB) is a CREB-family variant;
  Dbh itself is only a downstream readout gene, not the isoform under study. No Dbh isoform paper found.
- **QM049 — Dcc** (decoy_membrane). Off-target/wrong mechanism: paper is about gamma-secretase/presenilin-dependent
  ectodomain shedding and intramembrane proteolysis of DCC (producing DCC-ICD), i.e. regulated proteolysis, not
  alternative splicing; the "dominant negative" variant mentioned is of presenilin-1 (PS1 D385A), not DCC.
- **QM050 — Dio3** (decoy_membrane). Off-target: the "dominant-negative acting isoform" discussed (TRα2) is encoded
  by *Thra*, a different gene; Dio3 itself is just a co-measured enzyme in the same study, with no isoform tested.
- **QM051 — Dll4** (decoy_membrane). Off-target: the dominant-negative proteins described are RBPJ missense
  variants; Dll4 is named only as one of several genes implicated in the disease, with no Dll4 isoform tested.
- **QM052 — Ednra** (decoy_membrane). Off-target: the dominant-negative effect is exerted by PLCB4 (a downstream
  signalling effector) variants over EDNRA signalling; no EDNRA isoform is described or tested.
- **QM053 — Efna4** (decoy_membrane). Off-target: the dominant-negative constructs are engineered kinase-dead/
  binding-deficient point mutants of TrkB (Ntrk2), used as tools to block EfnA4-induced reverse signalling; no
  EfnA4 isoform is involved, and the TrkB constructs are site mutants, not splice isoforms.
- **QM054 — Egfr** (decoy_membrane). Confirmed (via follow-up search) that "REM" is an engineered transgene — a
  truncated EGFR expressed from a kidney-specific (γ-glutamyl transpeptidase) promoter in transgenic mice — not a
  naturally occurring alternatively-spliced EGFR isoform.
- **QM055 — Epha4** (decoy_membrane). Off-target/engineered: the "kinase-dead" EphA4 dominant-negative is a
  site-directed point mutant used as a tool construct, not a natural splice isoform.
- **QM056 — Ephb2** (decoy_membrane). Off-target/engineered: the "truncated EphB2 receptor" is a gene-targeted
  (knock-in) mouse allele replacing the cytoplasmic region, a standard mouse-genetics tool allele, not a naturally
  alternatively-spliced isoform.
- **QM058 — Fas** (decoy_membrane). Off-target/engineered: "Fas DNR" is a genetically engineered, FADD-binding-
  deficient Fas construct introduced into T cells for adoptive-cell-therapy research, not a naturally occurring
  splice isoform (mouse does have a natural soluble Fas splice variant, but it is not the subject of this paper).
- **QM059 — Fasl** (decoy_membrane). Same paper as QM058; the paper studies an engineered Fas receptor construct
  only — no Fasl (ligand) isoform is described or tested, so this row is off-target for the ligand gene as well.
- **QM060 — Fgf10** (decoy_membrane). Off-target: both the "dominant negative receptor isoform" and "Fgfr2IIIb"
  mentioned belong to Fgfr2 (the receptor), not Fgf10 (the ligand); no Fgf10 isoform is tested. No alternative
  Fgf10-isoform paper found on follow-up search.
- **QM061 — Acvr2b** (decoy_soluble). Off-target for "alternatively-spliced isoform": the soluble ACVR2B used is an
  engineered IgG-Fc fusion of the ectodomain (a therapeutic biologic), not a naturally occurring splice product.
  No natural secreted-splice-isoform paper for mouse Acvr2b found on follow-up search.
- **QM062 — Adm** (decoy_soluble). Off-target: an analytical-chemistry (LC-MS/MS) method paper that happens to
  co-quantify the ADM peptide alongside several unrelated soluble markers (including sFLT1); no Adm isoform tested.
- **QM063 — Ar** (decoy_soluble). Off-target: "AR" appears only in an abbreviations list of an autophagy paper
  about motor-neuron disease; completely unrelated to any androgen-receptor isoform.
- **QM064 — Bmpr1a** (decoy_soluble). Off-target for "alternatively-spliced isoform": mBMPR1A-mFc is an engineered
  Fc-fusion of the receptor ectodomain (a therapeutic biologic), not a naturally occurring splice isoform. No
  natural secreted-splice-isoform paper for mouse Bmpr1a found on follow-up search.
- **QM066 — C4b** (decoy_soluble). Off-target: "Crry-Ig" is an engineered Fc-fusion of Crry (complement
  receptor-related gene y / Cr1l), a different gene from C4b; C4b is only mentioned as a substrate of Crry's
  cofactor activity, with no C4b isoform tested.

### ho2_mm_b4.md

# HO2 mouse batch 4 (ho2_mm_b4) - curation log

Curated 2026-11-13, blind to IsoChat's calls, AI-assisted (to be checked by the authors).
All 22 leads in `ho2_mm_b4.tsv` carried `class_hint = decoy_soluble`; per the brief this hint was treated as
unreliable and every gene got at least one follow-up PubMed/UniProt search beyond the given PMID.

Legend: **KEPT** rows are in `ho2_mm_b4_curated.tsv`; **excluded** rows are not.

- QM067 Cap1 - excluded. Given PMID (27891679) is about the ten adenylyl-cyclase (ADCY) isoforms (nine membrane,
  one soluble), not a Cap1 splice isoform; Cap1 is the mouse resistin receptor (RETN pathway) per cellchat_roles,
  but no literature search turned up a Cap1 splice isoform, soluble or otherwise.
- QM068 Cd160 - excluded. Given PMID describes soluble HLA-G1 (the ligand) binding membrane CD160, not a Cd160
  isoform. The genuine Cd160 splice isoform (CD160-TM) is membrane-bound; the soluble CD160 reported elsewhere
  arises from IL-15-induced metalloprotease shedding of the GPI-anchored form, not alternative splicing.
- QM069 Cd38 - excluded. Given PMID describes shed soluble CD38 (sCD38) binding CD31; this is a proteolytic
  shedding product. Follow-up search found no mouse Cd38 alternatively-spliced soluble decoy.
- QM070 Cd40 - **KEPT**, class `decoy_membrane`. Given PMID (10190893, TRANCE/RANK) was off-target. Follow-up
  search found Tone et al. 2001 (PMID 11172023), describing 5 mouse Cd40 splice isoforms generated by alternative
  splicing of the cytoplasmic/endodomain region; isoform III (UniProt P27512-3) keeps the CD154-binding ECD and
  the TM anchor but loses most of the TRAF-binding cytoplasmic tail and fails to signal (IL-12 p40 reporter assay).
- QM071 Cd46 - excluded. Natural Cd46 splice isoforms (BC1/BC2/C1/C2) all differ only in the membrane-proximal
  STP region / cytoplasmic tail and remain membrane-bound; the soluble CD46 in the given paper is ADAM10-shed.
- QM072 Cd6 - excluded. Given paper uses an engineered/transgenic soluble CD6 (sCD6) construct, not a natural
  isoform. The one well-characterised natural CD6 splice variant (CD6Δd3) lacks the ALCAM-binding SRCR domain
  (would be `loss_of_function`, not a decoy); no secreted, ALCAM-binding-competent CD6 isoform was found.
- QM073 Cd74 - excluded. Given paper uses a recombinant/engineered soluble CD74 ectodomain construct. Natural
  CD74 splice isoforms (p33/p35/p41/p43) all remain type-II membrane proteins, differing only in the N-terminal
  cytoplasmic extension.
- QM074 Cd80 - excluded. A natural soluble CD80 splice variant is described only in human (Kakoulidou et al.
  2007, PMID 17953528). Mouse Cd80 has only two RefSeq transcript variants and both encode the identical protein
  (3'UTR difference only) - no alternative-CDS mouse isoform exists to support this row.
- QM075 Cr2 - excluded. Given PMID (1985) concerns the soluble ligand C3d, not a Cr2 isoform. The mouse Cr2 gene
  does genuinely produce two splice products (CR1-like, 21 SCRs, and CR2-like, 15 SCRs; Kurtz et al. 1990, PMID
  2139460), but that paper is cDNA-sequencing/Northern-blot only (`expression_only`); no primary functional or
  binding paper comparing the two products' ligand specificity in mouse was found despite additional search.
- QM076 Crh - excluded, off-target gene. Given PMID is about a splice variant of CRHR2 (the receptor, a different
  gene from Crh/the ligand); keyword search matched "CRH" inside "CRH-R2alpha". Noted for the record: that paper
  itself reports the CRHR2 variant (sCRH-R2alpha) is retained/degraded and explicitly does NOT act as a decoy.
- QM077 Ctla4 - **KEPT**, class `decoy_soluble`. Given PMID (19966213) described the engineered CTLA4Ig fusion
  reagent. Follow-up search found the natural sCTLA-4 splice variant (skips the transmembrane exon, retains the
  B7-binding IgV domain), with direct mouse in vivo evidence from Gerold et al. 2011 (PMID 21602513, NOD mice).
- QM078 Cxcl16 - excluded. Soluble CXCL16 is generated by ADAM10-mediated proteolytic shedding of the membrane
  form, not alternative splicing (confirmed by the given paper itself).
- QM079 Cxcr6 - excluded, off-target gene. Same paper as Cxcl16; concerns CXCL16 (ligand) shedding, not a Cxcr6
  receptor isoform.
- QM080 Dhh - excluded. "Full-length soluble" Dhh vs. the N-terminal Shh fragment reflects Hedgehog precursor
  autoproteolytic processing, not alternative splicing - fails the isoform requirement.
- QM081 Dkk1 - excluded, off-target. Given paper tests a secreted LRP5/LRP6 ectodomain construct (which had no
  inhibitory effect), not a Dkk1 isoform.
- QM082 Dlk1 - excluded. The "soluble Dlk1" tested is generated by ADAM17/TACE proteolytic shedding; alternative
  splicing (exon 5 region) only determines whether a given isoform carries the shedding site, it does not itself
  produce the secreted protein. No direct receptor-binding evidence, and the paper does not specify which named
  isoform(s) (A/B/C/D) were used.
- QM083 Dll4 - excluded. "Soluble form of Dll4 extracellular domain" in the given paper is an engineered/
  recombinant reagent; no natural secreted mammalian Dll4 isoform was found.
- QM084 Eda - **KEPT**, class `competent`. Given PMID (12629675) used an engineered soluble Edar reagent, not an
  Eda isoform. Follow-up search found the natural EDA-A1/EDA-A2 pair (2-aa switch, EDAR vs. XEDAR specificity;
  Yan et al. 2000, PMID 11039935) with direct mouse in vivo evidence (Srivastava et al. 2001, PMID 11751679).
- QM085 Edar - excluded. No natural soluble Edar splice isoform found; both the given paper and follow-up search
  only turned up engineered/recombinant soluble Edar reagents used as research tools.
- QM086 Fasl - **KEPT**, class `loss_of_function`. Given PMID (12840807) described soluble Fas (gene Fas, not
  Fasl) - off-target gene. Follow-up search found the genuine Faslg splice variant FasLS (Ayroldi et al. 1999,
  PMID 10552956; UniProt P41047-2), which structurally lacks most of the TNF-homology receptor-binding fold, so
  it is classed as a dominant-negative loss_of_function rather than a confirmed decoy/antagonist.
- QM087 Fgf23 - excluded, off-target. Given paper concerns soluble alpha-klotho, a co-receptor, not an Fgf23
  isoform.
- QM088 Fgfr2 - **KEPT**, class `competent` (reclassified from the batch's `decoy_soluble` hint). This is the
  classic FGFR2 "b"/"c" alternative-splicing ligand-specificity switch (second half of Ig domain III), tested
  directly with mouse FGF9 in Santos-Ocampo et al. 1996 (PMID 8576175): both splice forms signal, they differ in
  which FGFs they bind.

## Summary

- 22 leads processed, 5 kept, 17 excluded.
- Kept class breakdown: `decoy_membrane` x1 (Cd40), `decoy_soluble` x1 (Ctla4), `competent` x2 (Eda, Fgfr2),
  `loss_of_function` x1 (Fasl).
- Main exclusion reasons: off-target keyword hits (wrong gene or non-isoform finding) - 9 rows (Cap1, Cd160,
  Cd38 partially, Cd74, Crh, Cxcr6, Dkk1, Fgf23, and the Cd6/Cd40/Ctla4/Eda/Fasl/Fgfr2 *given* PMIDs were also
  off-target before reclassification); proteolytic shedding or processing mistaken for splicing - 4 rows
  (Cd160, Cd46, Cxcl16, Dhh, plus Dlk1's shedding-dependent release); engineered/recombinant or Fc-fusion
  constructs mistaken for natural isoforms - 4 rows (Cd6, Cd74, Dll4, Edar, and the original Ctla4/Eda hints);
  natural isoform exists but lacks functional/binding evidence (expression_only or sequence-prediction only) -
  1 row (Cr2); no mouse-specific splice isoform found at all despite the human gene having one - 1 row (Cd80).

### ho2_mm_b5.md

# HO2 mouse batch 5 — curation log (ho2_mm_b5.tsv, 22 leads)

Curated 2026-11-13, blind to IsoChat's calls and to all other review/heldout files. `class_hint` in the
source file is an unreliable keyword guess (first rows tagged `decoy_soluble`, rest `no_signal`); every
row below was re-decided from the paper. Format: `cand_id — gene — decision (class) — why`.

## Excluded (18)

- **QM089 — Fgfr4 — excluded (off-target).** PMID 35513125 studies full-length FGFR4 vs. FGFR1
  paralog-specific binding to soluble klotho/heparin co-factors for FGF23; "FGFR4" here is a distinct
  paralog ("FGF receptor isoform 4"), not an alternatively spliced isoform of one FGFR gene. Searched for
  a natural secreted/decoy Fgfr4 splice isoform; found only engineered Fc-fusions and ECD constructs, no
  natural splice variant.
- **QM090 — Flt3 — excluded (engineered construct).** PMID 7505204 clones the FLT3 ligand (Flt3lg) using a
  soluble Flt3/Flk2-Fc fusion as a binding bait. The "soluble form of the receptor" is an engineered
  construct, not a naturally occurring alternatively spliced Flt3 isoform.
- **QM091 — Frzb — excluded (not an isoform).** PMID 19175684 uses canonical, full-length secreted FrzB
  (sFRP3) itself as a Wnt antagonist; there is no isoform-specific claim — FrzB is constitutively secreted
  by nature, not an alternative splice product being tested here.
- **QM092 — Fzd5 — excluded (mutation, not splicing).** PMID 26908622: the secreted truncated FZD5 arises
  from a germline frameshift mutation (p.Ala219Glufs*49) found in a human coloboma pedigree, not from
  alternative mRNA splicing. Spec explicitly excludes point/frameshift mutations.
- **QM093 — Gas1 — excluded (shedding, not splicing).** PMID 24992044 (tGAS1). Follow-up literature search
  indicates soluble GAS1 arises via proteolytic shedding of the GPI anchor, not alternative splicing —
  excluded under the same rule as other shed/proteolytic fragments.
- **QM094 — Gh — excluded (gene mismatch).** PMID 11834450 is about GH-binding protein (GHBP), which is
  derived from the GH **receptor** (Ghr), not the ligand Gh. This specific paper further attributes the
  membrane-vs-soluble GHBP difference to differential N-glycosylation of one polypeptide, not to
  alternative splicing.
- **QM095 — Hc — excluded (keyword collision).** PMID 9603922 studies an engineered soluble, truncated
  mouse H-2Db MHC class-I **heavy chain** ("HC" = heavy chain, an abbreviation), unrelated to the mouse
  gene symbol *Hc* (complement component 5) used in CellChatDB. Off-target keyword match.
- **QM096 — Anxa1 — excluded (proteolytic fragment, expression-only).** PMID 32497150: N-terminal-truncated
  AnxA1(27-346) is a proteolytic cleavage product used to raise an antibody for IHC; no binding/signalling
  assay of the fragment itself, and it is not a splice isoform.
- **QM097 — Apoa1 — excluded (point mutant).** PMID 25561462: the "4WF isoform" is an engineered
  quadruple Trp→Phe point mutant of human APOA1 expressed in transgenic mice, not an alternatively
  spliced isoform.
- **QM098 — Ar — excluded (no mouse isoform tested; doesn't fit the taxonomy).** PMID 33753863 is about a
  Pin1 inhibitor + ralaniten combination acting on human AR-NTD in human prostate-cancer cells/xenografts;
  it references human AR splice variants (AR-Vs) contextually but does not itself generate/compare a mouse
  Ar splice isoform. Even setting species aside, AR-Vs' ligand-independent, constitutively active behaviour
  (missing the ligand-binding domain yet gaining function) does not map onto decoy/loss_of_function/
  competent as defined.
- **QM099 — Axl3 — excluded (human-only; doesn't fit the taxonomy).** PMID 37339584: AXL3 is identified and
  functionally tested (CRISPRi, drug inhibition) only in human mantle-cell-lymphoma lines; the in vivo
  xenograft also used human cells in mice, not a mouse Axl isoform. No mouse ortholog evidence found, and
  the ligand-independent constitutively-active phenotype does not fit decoy/loss_of_function/competent.
- **QM100 — Cd80 — excluded (off-target).** PMID 34287036 maps a 40-aa region of the **viral protein
  ICP22** (HSV-1) required for CD80-promoter binding; this is about a truncated viral protein, not an
  isoform of Cd80.
- **QM101 — Cd8a — excluded (engineered reporter).** PMID 20039367: "truncated CD8a" is a deliberately
  nonfunctional engineered flow-cytometry surface-marker tag fused to VEGF, not a natural splice isoform.
- **QM103 — Cort — excluded (gene mismatch).** PMID 29186135: "CORT" in this paper = corticosterone (a
  steroid hormone); the truncated-receptor biology described is for TrkB/Ntrk2, unrelated to the *Cort*
  (cortistatin) gene used in CellChatDB.
- **QM104 — Epo — excluded (wrong gene / engineered constructs).** PMID 10515870: the "truncated isoforms"
  are engineered, progressively C-terminal-deleted constructs of the **receptor** (Epor) made for
  structure-function mapping of internalization, not natural splice isoforms of the ligand Epo.
- **QM107 — Gdf2 — excluded (point mutations).** PMID 42261662: GDF2(BMP9)/BMP10 variants are patient
  missense mutations causing folding/stability defects, assessed in a functional reporter assay — disease
  variants, not alternatively spliced isoforms.
- **QM108 — Ghsr — excluded (PTM, not splicing; gene mismatch).** PMID 27026049: desacyl- vs acyl-ghrelin
  are post-translational (de)acylation states of the same *Ghrl* ligand peptide, not splice isoforms of
  *Ghsr*; also the varying molecule is the ligand, not the receptor gene given.
- **QM109 — Il18 — excluded (wrong gene; no isoform of Il18 itself).** PMID 11053080 (a review) describes
  isoforms of **IL18BP**, a different, non-CellChatDB gene, not of Il18. Confirmed via UniProt that mouse
  Il18 (P70380) has no annotated alternative splice products. No primary paper describing an Il18 ligand
  splice isoform was found.

## Kept (4)

- **QM102 — Col2a1 — competent.** Natural developmentally-regulated type IIA/IIB alternative-splicing
  switch of the N-propeptide (exon 2, a 69-aa cysteine-rich vWC-like domain). Type IIA (exon 2 retained;
  UniProt P28481-3, 1487 aa, RefSeq NM_031163.4/NP_112440.2), made by chondroprogenitors/perichondrium,
  selectively binds/sequesters BMP-2 and TGF-beta1 (not bFGF/IGF-1) via that domain — a growth-factor
  matrix-presenting function lost in the exon-2-skipped type IIB isoform (P28481-2/-7) made by
  differentiated chondrocytes. PMIDs 22248926 (mouse knock-in, expression/switch) + 10085302 (human
  ortholog, binding assay). Confidence medium (binding evidence is ortholog-only).
- **QM105 — Erbb4 — competent.** Natural CYT-1/CYT-2 splice isoforms (mouse UniProt Q61527-1 canonical /
  Q61527-3), differing by a 16-aa intracellular PPXY/Itch-binding cassette present only in CYT-1. CYT-1 is
  efficiently ligand(NRG-1)-induced-endocytosed/degraded; CYT-2 is endocytosis-impaired and partly
  constitutively phosphorylated. A genuine mouse transgenic in vivo study (PMID 19596786, found via UniProt
  citations) shows their proteolytic fragments drive opposing but both signalling-competent effects on
  mammary epithelium; mechanistic isoform-specific endocytosis data from PMID 18334649. Confidence high.
- **QM106 — Fshr — loss_of_function.** Four natural RT-PCR-cloned mouse Fshr splice variants (missing
  exon2; exon2+5; exon5+6; exon2+5+6) tested directly: none bind FSH, none elicit cAMP/IP3/progesterone
  signalling, and none show a dominant-negative effect when co-expressed with full-length receptor (PMID
  10330114). Not a decoy (binding test failed) and not no_signal (an interference/dominant-negative test
  was explicitly run and came back negative). Confidence high.
- **QM110 — Nrp1 — decoy_soluble.** Original heldout PMID (12381667) was off-target — it is about
  heparin-binding Vegfa splice isoforms and explicitly found no Nrp1-isoform-specific signalling defect.
  Replaced, after a literature search, with the primary paper on a genuine natural soluble Nrp1 isoform
  (sNrp1, intron-10 read-through, 588 aa; PMID 24977735): retains the VEGF/HGF-binding a1a2b1b2 ectodomain,
  lacks MAM/TM/cytoplasmic domains, secreted by hepatocytes, sequesters VEGF/HGF as an endogenous
  angiogenesis-limiting decoy. Confidence medium — mouse cloning/expression/regulation is direct, but the
  ligand-blocking functional read-out is extrapolated from the human ortholog.

### ho2_mm_b6.md

# HO2 batch ho2_mm_b6 - curation log

held-out set 2, curated 2026-11-13 blind to the calls; AI-assisted, to be checked by the authors.
22 leads reviewed (QM111-QM132): 5 kept, 17 excluded.

## Kept (5)

- **QM111 Prlr** -> `competent`. Mouse-specific primary evidence (Davis & Linzer 1989, PMID 2725531, cloned the short isoform PRL-R1/PRL-R2; Devi et al. 2009, PMID 19703295, showed the short isoform PRLR-S signals - modulates transcription-factor DNA binding in a tissue-specific, PRL-dependent manner - in Prlr-knockout mice expressing only the short form). Classed `competent` rather than a decoy because it demonstrably signals (via a distinct, non-canonical route) rather than being inert; flagged that other species show dominant-negative behaviour in heterodimers, so this is a judgment call for author review. Original hint PMID (9447986, chimeric rat-PRLr/human-GM-CSFr construct) not used as primary evidence.
- **QM114 Thra** -> `loss_of_function`. Original hint PMID (35255520) is a human review (background only). Primary mechanistic evidence is the rat orthologue (Koenig et al. 1989, PMID 2537467): TRalpha2 cannot bind T3 (ligand) but still binds DNA and antagonises TRalpha1/TRbeta transactivation - the 2026-11-11 decoy criterion makes this `loss_of_function`, not a decoy, because the dominant-negative effect does not involve ligand binding. Mouse Thra is confirmed to generate the structurally equivalent isoform (O'Shea & Williams 2002 review, PMID 12475367; UniProt P63058-1) but no mouse-specific biochemical re-test was found - confidence medium, species caveat noted.
- **QM117 Vldlr** -> `competent`. Original hint PMID (19393635) is itself on-target. VLDLR-III (exon 4 skipped, lacks one ligand-binding repeat) binds apoE-containing beta-VLDL with higher capacity than full-length VLDLR - tested on the human protein; mouse brain was shown to express the same exon-4-skipped transcript (30-47% skipping) but was not itself assayed for binding. Confidence medium (ortholog function + mouse expression only); no UniProt isoform available for mouse Vldlr, so identifiers partly blank.
- **QM125 Calcr** -> `competent`. Original hint PMID (26851124) was off-target (ATP6V0D2/NFATc1, not Calcr). Replacement primary evidence: Moore et al. 1995 (PMID 7476993), human calcitonin receptor insert+/insert- isoforms - identical calcitonin binding, but the insert-positive form couples far less efficiently to adenylate cyclase/PLC and loses the calcium response. Human-only functional data; the one alternative isoform UniProt annotates for mouse Calcr (Q60755-2) is a different, functionally-untested variant, so nothing was pinned for mouse - confidence medium.
- **QM131 Cd40** -> `decoy_membrane`. Original hint PMID (24706909) was off-target (osteopontin "iOPN" isoform, not a CD40 isoform). Replacement primary paper found via the UniProt mouse Cd40 citation chain: Tone et al. 2001 (PMID 11172023) describes 5 mouse CD40 splice isoforms. Type III (and the equivalent type IV) keep the full extracellular CD154-binding ectodomain and reach the cell surface, but lack the signalling endodomain, and dominantly suppress CD40-driven IL-12 p40 induction in transfected mouse RAW264 macrophages - a clean, mouse-tested decoy_membrane. (The quantitatively major alternative isoform, type II, is a separate, non-surface, largely ER-degraded/misfolded product; under the current criteria that one would be `loss_of_function`, not a decoy, and was not added as a separate row.) High confidence - this is genuine mouse primary data, not an ortholog call.

## Excluded (17)

- **QM112 Ptch1** - off-target (sentence is about Gli protein isoforms, not Ptch1). Follow-up found genuine PTCH1-Delta10/Delta15 splice variants confirmed at the transcript level in mouse (Yu et al. 2017, PMID 28390897) that localise intracellularly yet still bind/internalise SHH-N - a plausible `trap_intracellular` candidate - but the species of the functional (localisation/binding) assays and whether retention is topogenic vs. a structural/misfolding consequence of the exon-10 (sterol-sensing-domain) deletion or the exon-15 frameshift/premature stop could not be confirmed (no accessible full text; paywalled). Excluded per "prefer excluding if identity/mechanism is unclear"; flagged as the most promising lead for follow-up in a future round.
- **QM113 Shh** - off-target, same paper as Ptch1 (Gli isoforms, not Shh); no Shh-specific splice-isoform evidence found.
- **QM115 Tnf** - off-target (PI3K p110delta isoform controlling general TNF Golgi trafficking, not a Tnf splice isoform). No genuine Tnf alternative-splicing isoform found; membrane-to-soluble TNF conversion is via ADAM17 proteolysis, not splicing.
- **QM116 Vip** - off-target (the isoform tested is the receptor VPAC2/Vipr2 short-deletion splice variant, not the Vip ligand). No Vip-ligand-specific splice isoform found.
- **QM118 Adipor1** - off-target (AMPKalpha1 isoform, not Adipor1). No Adipor1 splice-isoform literature found.
- **QM119 Adipor2** - off-target (AMPKalpha2 isoform, not Adipor2). No Adipor2 splice-isoform literature found.
- **QM120 Apob** - off-target (Rbm39/Hif1a-driven splicing regulating Apob transcription, not an Apob protein isoform). ApoB48/ApoB100 arise from mRNA C-to-U editing, not alternative splicing, so out of scope.
- **QM121 App** - off-target (nuclear thyroid-hormone receptor repressing the APP promoter, not an APP protein-isoform property). The genuine App splicing story (APP695/751/770, KPI-domain exon 7/8 inclusion) is well documented but no paper found ties a specific isoform to altered receptor binding/surface signalling of the kind the gold-standard classes capture; differences described are in amyloidogenic processing, not cell-cell ligand-receptor behaviour.
- **QM122 Bdnf** - off-target (CaMKIIdelta3 nuclear isoform driving Bdnf transcription, not a Bdnf protein isoform). No Bdnf protein-isoform-specific binding/signalling evidence found.
- **QM123 Bmp7** - off-target (vitamin D receptor nuclear translocation increasing Bmp7 expression, not a Bmp7 isoform). No Bmp7 splice-isoform literature found.
- **QM124 C3** - off-target and wrong gene: the sentence is about NFATC3 ("nuclear factor of activated T cells isoform C3"), not complement C3. No complement-C3 splice-isoform literature found.
- **QM126 Ccl12** - off-target (NFATc1beta isoforms transcriptionally inducing Ccl12, not a Ccl12 protein isoform). No Ccl12 splice-isoform literature found.
- **QM127 Ccl5** - off-target (nuclear FAK driving Ccl5 transcription, not a Ccl5 protein isoform). Follow-up search surfaced only isoforms of unrelated genes that modulate or respond to CCL5 (prothymosin-alpha variants, TRAM/TAG, CCRL2/CRAM-A/B, PYK2/CADTK) - none are Ccl5 isoforms.
- **QM128 Ccl7** - off-target, same NFATc1beta paper as Ccl12. No Ccl7 splice-isoform literature found.
- **QM129 Ccr2** - off-target (same NFATc1beta paper). A biologically compelling mechanism exists for the human paralogue CCR2A (alternatively-spliced C-terminal tail carrying a cytoplasmic retention signal; mostly retained intracellularly but binds MCP-1 normally and signals normally when it does reach the surface - Wong et al. 1997, PMID 8995400; Park et al. 2022, PMID 35551672), but mouse UniProt (P51683) has no annotated alternative-splicing isoforms for Ccr2 and no mouse-specific functional paper was found. This is the closest candidate to a genuine `trap_intracellular` in the batch but could not be confirmed for mouse, so excluded.
- **QM130 Ccr5** - off-target (PKC isoforms mediating receptor desensitisation/phosphorylation, not a Ccr5 splice isoform). No Ccr5 splice-isoform literature found.
- **QM132 Cd44** - off-target (FBXO7/FoxM1 pathway upregulating total CD44 levels, not a CD44 isoform property). CD44 standard-vs-variant (CD44v3/6/7/9/10) splicing is well documented to alter matrix-ligand binding and function, including isoform-specific osteopontin responsiveness and distinct roles in mouse EAE/alopecia models, but these are a combinatorial family of variant-exon isoforms rather than one cleanly pinnable isoform - excluded per preference to exclude when isoform identity is unclear.

## Answer to "any genuine trap_intracellular confirmed for mouse?"

No. The best mechanistic candidate (CCR2A, cytoplasmic retention via its spliced C-terminal tail) is human-only evidence; mouse Ccr2 has no annotated alternative-splicing isoform in UniProt and no mouse-specific functional paper was found, so it was excluded rather than included at low confidence. A second candidate (PTCH1-Delta10, confirmed at the mouse transcript level) was also excluded because the functional/localisation assay species and the topogenic-vs-misfolding mechanism could not be confirmed from the available text.

### ho2_mm_b7.md

# HO2 mouse batches b7 + b8 -- curation log (trap_intracellular leads)

Curated 2026-11-13, blind to the development/held-out gold-standard calls and to all other `ho2_*` batch files.
25 leads total: `ho2_mm_b7.tsv` (22, QM133-QM154) + `ho2_mm_b8.tsv` (3, QM155-QM157), all `class_hint = trap_intracellular`.
For every row the given PMID was fetched (abstract/metadata, full text where available via PMC) and, when it looked
off-target or thin, an independent PubMed/UniProt search was run for the gene's real isoform literature before
excluding. UniProt (`cc_alternative_products`) was checked for every gene to see whether a curated mouse splice
isoform exists at all.

## Kept (2)

- **QM144 — Epor — decoy_soluble.** Given lead (PMID 7926812, Barron 1994) describes murine soluble EpoR splice
  transcripts in 32D cells but doesn't test EPO binding and doesn't match the exact UniProt-pinned isoform, so it
  was not used as primary evidence. Independent search found UniProt's curated isoform EPOR-S (P14753-2): intron
  retention replaces the TM-encoding exon with a 20-aa stop-terminated segment, deleting the TM + cytoplasmic
  domain while keeping the full extracellular EPO-binding domain (incl. WSXWS motif) intact; it is secreted, not
  membrane-bound (Kuramochi et al. 1990, PMID 2175360, mouse). The retained WSAWS motif is shown to be required for
  both secretion and EPO binding in a biochemically equivalent soluble EPOR ectodomain (Furmanek et al. 2003, PMID
  12859190). Reclassified from the trap_intracellular hint to decoy_soluble because EPOR-S is secreted, not
  intracellularly retained. Confidence medium (binding evidence is on an equivalent-sequence construct, not the
  natural splice product itself).

- **QM150 — Icam1 — trap_intracellular.** Given lead (PMID 35858420, Ptbp1/Icam1 transcriptional priming) was
  off-target -- about Icam1 mRNA transcription levels, not a protein isoform. Independent search of the original
  mouse Icam1/MALA-2 cloning paper (Horley et al. 1989, EMBO J, PMID 2573511) found that the authors isolated two
  full-length cDNA clones identical except for the 5' end, and that "expression of MALA-2 on transfected COS cells
  is only achieved with one of the two cDNA clones." UniProt's isoform 2 (P13597-2, VSP_002518) matches: it replaces
  the canonical 34-aa N-terminus (incl. the signal peptide) with an unrelated 28-aa non-hydrophobic sequence, while
  all five Ig-like domains, the TM helix and the cytoplasmic tail are unchanged. This is a genuine, directly tested
  (COS-cell transfection) mouse trap_intracellular finding -- the first confirmed trap_intracellular case in HO2
  for either species. Confidence high.

## Excluded (23)

- QM133 Cd47 -- given paper (PMID 16081415) is about SIRPalpha/SIRPbeta1 isoforms (the CD47 *receptor*, SIRP), not
  a CD47 isoform. UniProt mouse Cd47 has only one alternative-splicing isoform (Q61735-2), differing by a 22-aa
  insertion in the extracellular loop near TM1; both isoforms keep the signal peptide and all 5 TM helices, i.e.
  both are fully surface-targeted -- no topogenic trap exists. Excluded.
- QM134 Cd55 -- given paper (PMID 39704173, SNRNP70/CD55 splicing in osteosarcoma) reports that a splicing factor
  regulates Cd55 splicing but does not pin or functionally test a specific retained isoform. UniProt mouse Cd55
  (Q61475) has no curated alternative-splicing isoforms. Excluded.
- QM135 Cdh1 -- given paper (PMID 20223764) is about APC^Cdh1, i.e. Fzr1 ("Cdc20 homologue 1"), a cell-cycle gene
  that happens to share the old alias "Cdh1" -- wrong gene entirely, not E-cadherin. Real E-cadherin (Cdh1,
  P09803) has no UniProt alternative-splicing isoforms (only proteolytic CTF1-3 cleavage fragments, not splice
  products). Excluded.
- QM136 Chat -- given paper (PMID 39528509) describes a primate-specific 82-kDa nuclear ChAT isoform that becomes
  mislocalised *to* the cytoplasm in Alzheimer's disease (the opposite direction of "trapped"), studied via a human
  transgene in mice (not a native mouse isoform), and ChAT is a cytoplasmic/nuclear enzyme that does not itself
  bind a cell-surface receptor, so it does not fit the ligand/receptor-binding trap paradigm. Real mouse Chat
  (Q03059) has no UniProt alternative-splicing isoforms (note: the gene symbol "Chat" also collides with Sh2d3c, an
  unrelated adaptor protein with its own isoforms -- not relevant here). Excluded.
- QM137 Cntf -- given paper (PMID 8980880) compares an engineered "non-secreted" CNTF construct used to probe
  systemic wasting, not a natural splice isoform. UniProt mouse Cntf (P51642) has no curated alternative-splicing
  isoforms. Excluded.
- QM138 Cx3cl1 -- given paper (PMID 23143793) is about Nox5 ("the main NADPH isoform"), not a CX3CL1 isoform --
  off-target. UniProt mouse Cx3cl1 (O35188) has no curated alternative-splicing isoforms. Excluded.
- QM139 Cxcl1 -- given paper (PMID 15905535) is about PKC-epsilon isoforms in CXCR1/CXCR2 cross-desensitisation,
  not a CXCL1 isoform -- off-target. UniProt mouse Cxcl1 (P12850) has no curated isoforms. Excluded.
- QM140 Cxcl5 -- given paper (PMID 29446045) mentions the Myh2 "MyHC-IIA isoform" in an unrelated muscle-contraction
  study -- off-target. UniProt mouse Cxcl5 (P50228) has no curated isoforms. Excluded.
- QM141 Cxcr1 -- same off-target PKC-epsilon paper as QM139. UniProt mouse Cxcr1 (Q810W6) has no curated isoforms.
  Excluded.
- QM142 Cxcr2 -- same off-target PKC-epsilon paper; the "DeltaCXCR2" construct mentioned is an engineered
  cytoplasmic-tail deletion mutant used to study internalisation resistance (stays on the surface *longer*, the
  opposite of being trapped), not a natural retained isoform. UniProt mouse Cxcr2 (P35343) has no curated isoforms.
  Excluded.
- QM143 Dmp1 -- given paper (PMID 12615915) describes a nuclear isoform of *casein kinase II* phosphorylating DMP1,
  and developmental relocalisation of the same DMP1 protein (nucleus -> ECM) during osteoblast maturation, not an
  alternative splice isoform of DMP1 itself. Real mouse Dmp1 (dentin matrix protein 1, O55188) has no curated
  alternative-splicing isoforms (note: "Dmp1" is also an old alias for the unrelated gene Dmtf1, which does have
  UniProt-curated isoforms -- not relevant to the dentin matrix protein / CellChat ligand). Excluded.
- QM145 Erbb4 -- given paper (PMID 31291965) describes ERBB4 splice variants affecting PI3K/nuclear signalling in
  MPNST; these correspond to the well-characterised JM-a/JM-b (ADAM17 cleavage site) and CYT-1/CYT-2 (PI3K-binding
  motif) isoforms. UniProt mouse Erbb4 (Q61527) confirms all three annotated isoforms are full-length membrane
  receptors (signal peptide and TM intact in all). The "nuclear signalling" arises from regulated intramembrane
  proteolysis of the membrane-inserted receptor (ligand-induced ADAM17/gamma-secretase shedding), not from a
  retained/trapped splice isoform -- doesn't fit trap_intracellular or loss_of_function as a distinct isoform.
  Excluded.
- QM146 F2 -- given paper (PMID 12695501) is about the NFATC2 transcription-factor isoform downstream of the
  PGF2alpha receptor, not an F2 (prothrombin) isoform -- off-target. UniProt mouse F2 (P19221) has no curated
  isoforms. Excluded.
- QM147 Fgf23 -- given paper (PMID 22836867) is about nuclear high-molecular-weight isoforms of FGF2 (a different
  gene/pathway) that indirectly raise FGF23 levels in a transgenic model -- wrong gene. UniProt mouse Fgf23
  (Q9EPC2) has no curated alternative-splicing isoforms. Excluded.
- QM148 Fgfr4 -- given paper (PMID 16857743) relies on ptd-FGFR4, an N-terminally truncated, signal-peptide-less
  FGFR4 isoform. Its foundational description and mouse transgenic model (Ezzat et al. 2002, J Clin Invest, PMID
  11781352) is a **retracted publication**. Independently of the retraction, ptd-FGFR4 also lacks the first two
  extracellular Ig-like domains (part of the ligand-binding module), which per the spec's trap criterion would make
  it loss_of_function rather than trap_intracellular even if the evidence stood. Given the retraction of the
  primary paper underlying this isoform's identity and mechanism (with later papers building on the same claim),
  excluded rather than used.
- QM149 Flt3 -- given paper (PMID 35906694) is about tnFGFR1 (a truncated, nuclear-localised fragment of a
  chimeric FGFR1 kinase) transcriptionally upregulating Flt3 -- wrong gene, not a Flt3 isoform. UniProt mouse Flt3
  (Q00342) has no curated alternative-splicing isoforms. Excluded.
- QM151 Ifng, QM154 Il18, QM155 Il1a, QM156 Il1b, QM157 Il22 -- all five share the same off-target lead (PMID
  32019420, HMGB1 autophagy/psoriasis paper); each gene name appears only in the paper's abbreviations glossary, not
  in any isoform-specific claim. UniProt confirms zero curated alternative-splicing isoforms for mouse Ifng, Il18,
  Il1a, Il1b and Il22 (all of which are naturally signal-peptide-less, unconventionally secreted cytokines with a
  single canonical form -- not an alternative-splice comparison). Excluded, all five.
- QM152 Il17a -- same off-target HMGB1/psoriasis paper. UniProt mouse Il17a (Q62386) has no curated isoforms.
  Excluded.
- QM153 Il17rc -- given paper (PMID 42253988, SNRPE in human endometrial cancer) is about a splicing regulator
  affecting a list of hub genes including IL17RC in human tumour cells, without pinning or testing a specific
  retained mouse isoform -- off-target and wrong species. Independent search found the real primary mouse Il17rc
  paper (Kuestner et al. 2007, J Immunol, PMID 17911633), which functionally tested four splice isoforms
  (IL17RC/delta7/delta7,8/delta8) and found **all four** are cell-surface, single-pass membrane proteins -- none
  intracellularly trapped. A fifth isoform (UniProt Q8K4C2-2) has an unrelated, truncated cytoplasmic SEFIR-domain
  tail but comes only from an untested MGC-project cDNA clone (expression_only, no localisation/function data) --
  per spec, not gold-standard. No qualifying isoform found. Excluded.

---

## HO2 targeted search round 1

### ho2_targeted_human.md

# HO2 targeted follow-up: classic human decoy-receptor genes

Held-out set 2, targeted search, curated 2026-11-14; AI-assisted, to be checked by the authors.

Context: the systematic PubMed keyword-harvest round for HO2 (17 batches, ~340 genes) filled `competent`/
`loss_of_function` well but found essentially zero human `decoy_membrane`, `decoy_soluble`, or
`trap_intracellular` cases, because those classes are concentrated in a short, well-known list of genes rather
than scattered randomly. This is a small, targeted follow-up on four specific, well-known decoy-receptor
candidates (IL1R2, IL1RL1, CNTFR, TNFRSF11B), each researched individually rather than by keyword match.
Template/worked examples used (per the task): FLT1 (sFlt1/sVEGFR-1 isoforms), MET (Met-877), ERBB2 (herstatin),
TNFRSF1A (delta6-TNFR1) and TNFRSF1B (DS-TNFR2) - all `decoy_soluble` rows in the **development** set
(`curation/gold_standard_receptors.tsv`), which is where these five genes actually reside (not in
`curation/heldout_receptors.tsv`, which does not contain them under any capitalisation). The 2026 decoy
criterion (binding to the ligand shown or structurally plausible, not just dominant-negative inhibition) and the
trap criterion (topogenic retention of an otherwise intact protein) from `curation/GOLD_STANDARD_SPEC.md` were
applied throughout. All four candidate genes were confirmed, by inspection of the files in `curation/` available
to this task, not to be already present in the development set, HO1 (`heldout_receptors.tsv`/`heldout_ligands.tsv`)
or the already-written rows of this targeted file.

## IL1R2 - KEPT (decoy_soluble)

IL1R2 (CD121b) is the textbook IL-1 "decoy" receptor: unlike IL1R1, it has no TIR/signalling domain in any form,
so binding IL-1 simply removes it from circulation without triggering signalling. The classic papers establishing
the decoy concept are Colotta et al. 1993 Science (PMID 8332913, "Interleukin-1 type II receptor: a decoy target
for IL-1 that is regulated by IL-4") and Giri et al. 1994 J Immunol (PMID 7989776, elevated shed type II IL-1
receptor in sepsis) - but both of these concern the membrane receptor and its well-known proteolytic shedding
(metalloprotease cleavage of the ectodomain; see also Orlando et al. 1997, PMID 9395521), which the spec treats
as a secretion mode, not a splice isoform. The question for this task was whether, independent of shedding, a
genuine alternatively spliced soluble IL1R2 transcript exists and has been tested. It does: Liu et al. 1996 J Biol
Chem (PMID 8702856, "Cloning and characterization of an alternatively processed human type II interleukin-1
receptor mRNA") purified a ~55-60 kDa soluble IL-1-binding protein from COS1 cells and cloned a human/monkey
cDNA with the same 5' sequence as membrane IL1R2 but a different 3' end (~200 bp), predicting a 296-amino-acid
secreted protein. Transfection of this alternatively spliced cDNA into COS7 cells produced a secreted protein with
high-affinity IL-1beta binding (Ki ~1.2 nM, comparable to the membrane receptor), confirmed by radioligand
cross-linking. UniProt (P27930) curates this as isoform "Short" (P27930-2, VSP_042222, missing residues
297-398 of the 398-aa canonical "Long" membrane isoform), with its own CCDS (CCDS58719.1) and RefSeq
(NM_001261419.2/NP_001248348.1) distinct from the canonical transcript - i.e. it is a real, UniProt-annotated
alternative transcript, not merely a shed fragment, and it was experimentally tested for ligand binding. This
satisfies both the "real alternative transcript" and the "binds the ligand" criteria, so it is kept as
`decoy_soluble`, PMID 8702856, confidence high (expressed and tested functionally).

## IL1RL1 (ST2) - KEPT (decoy_soluble)

IL1RL1/ST2 is the IL-33 receptor gene and produces two principal, well-characterised, differentially expressed
transcripts from one locus: the membrane form ST2L (with the signalling TIR domain) and a secreted form, soluble
ST2 (sST2, UniProt isoform B/ST2S, Q01638-2). Historically, the soluble form was in fact cloned first (Tominaga
et al. 1992, PMID 1482686, "Nucleotide sequence of a complementary DNA for human ST2"), with the membrane
ST2L cloned later (Li et al. 2000 Genomics, PMID 10936050, "The cloning and nucleotide sequence of human ST2L
cDNA"), which also showed by RT-PCR that the soluble and membrane transcripts ("IL1RL1-a" and "IL1RL1-b") are
expressed differentially across tissues - i.e. this is a genuine alternative-transcript/promoter-usage story, not
proteolytic shedding, exactly as flagged in the task. UniProt confirms isoform B arises by alternative splicing
(VSP_002666/VSP_002667: a 5-residue substitution at 324-328 followed by loss of the transmembrane helix and the
entire cytoplasmic TIR domain), is annotated "Secreted", and is separately annotated in ComplexPortal as part of
an "IL33-IL1RL1 decoy complex" (CPX-10324). IL-33 was identified as the ST2 ligand by Schmitz et al. 2005
Immunity (PMID 16286016), and Hayakawa et al. 2007 J Biol Chem (PMID 17623648, "Soluble ST2 blocks
interleukin-33 signaling in allergic airway inflammation") directly showed that soluble ST2 binds IL-33 and
suppresses IL-33-induced NF-kB activation in ST2L-expressing cells, with matching in vivo effects on Th2
cytokines in a mouse asthma model. This combination (confirmed distinct alternative transcript + direct binding
+ signalling blockade) is kept as `decoy_soluble`, PMID 1482686;10936050;17623648, confidence high.

A third splice product, ST2V (isoform C, Q01638-3; discovered by Tominaga et al. 1999, PMID 10527832, and
further characterised by Tago et al. 2001, PMID 11478810), was investigated but excluded from this file: it
replaces part of the membrane-distal Ig-like domain with a novel hydrophobic tail and localises to the plasma
membrane in transfected COS7 cells, but neither paper (1999/2001) could test it against IL-33, since IL-33 was
not identified until 2005; no later paper was found doing so, UniProt flags it as likely subject to
nonsense-mediated decay (i.e. probably low abundance), and the partial loss of the ligand-contacting Ig3 domain
means binding cannot be assumed intact. It is therefore `expression_only` by the spec's definition and was left
out, rather than guessed into `decoy_membrane` or `loss_of_function`. Isoform 4 (Q01638-4, additionally missing
the N-terminal 117 residues) was likewise excluded: it comes from a large-scale cDNA sequencing project (Ota et
al. 2004, PMID 14702039) with no functional follow-up.

## CNTFR - EXCLUDED

CNTFR is unusual among cytokine receptors in being GPI-anchored rather than a single-pass transmembrane
protein, and a soluble form of CNTFR-alpha is well documented in cerebrospinal fluid, serum, and released from
denervated skeletal muscle (Davis et al. 1993 Science, PMID 7681218, "Released form of CNTF receptor alpha
component as a soluble mediator of CNTF responses"; reviewed in Stahl et al. 1994, PMID 8081242). Two separate
findings exclude it from this gold standard. First, mechanism: human UniProt (P26992) annotates no alternative
splicing products at all for CNTFR - a single canonical sequence, no isoforms - and the primary literature
describes the soluble form as "released" from the GPI anchor rather than cloned as a distinct spliced transcript;
Stahl et al. 1994 explicitly states that "whether the soluble form is released through GPI-anchor cleavage
remains to be determined," i.e. the mechanism under discussion is post-translational release/shedding of the
GPI-linked protein, not alternative splicing, and no paper describing an alternatively spliced soluble CNTFR
transcript (human or otherwise) was found despite several targeted PubMed searches. This is exactly the
"shedding, out of scope" case the task anticipated. Second, and independently disqualifying even if a splice
isoform existed: soluble CNTFR-alpha does not act as a decoy. Davis et al. 1993 showed that soluble CNTFR-alpha,
together with CNTF, forms a heterodimeric ligand that activates signalling through the shared beta-receptor
components (gp130/LIFR) on cells that lack membrane CNTFR-alpha entirely - i.e. it is an agonist-switcher/enabler
(conceptually similar to soluble IL6R trans-signalling, the `soluble_agonist` class), not a ligand-sequestering
decoy. Given neither a genuine isoform-level mechanism nor a decoy function, CNTFR was excluded and no row was
written.

## TNFRSF11B (osteoprotegerin, OPG) - EXCLUDED

OPG is the classic decoy receptor for RANKL, originally cloned by Simonet et al. 1997 Cell (PMID 9108485,
"Osteoprotegerin: a novel secreted protein involved in the regulation of bone density"). Critically, OPG's
canonical 401-aa precursor has no transmembrane domain or GPI signal at all - it is constitutively secreted by
gene-level design, so "OPG is a secreted RANKL decoy" is gene-level biology already captured without reference to
any isoform, and would not qualify for this isoform-level gold standard on its own (per the task's explicit
instruction). The question was whether a genuine alternative splice isoform of OPG with an isoform-specific
property (e.g. a membrane-bound variant, or altered RANKL-binding/dimerisation) has been described and tested.
None was found: UniProt (O00300) annotates zero alternative-splicing products for human TNFRSF11B/OPG. Multiple
targeted PubMed queries ("osteoprotegerin splice variant", "osteoprotegerin alternative transcript", "OPG
membrane-bound variant", "osteoprotegerin gene structure exon transcript", etc.) returned no primary paper
describing a functionally characterised OPG splice isoform; the only recent OPG-adjacent hit (Kuebart et al.
2025, PMID 39940700) concerns splice variants of a different gene, Periostin, and their effect on OPG secretion
levels, not an OPG isoform itself. An Ensembl lookup of the TNFRSF11B locus (ENSG00000164761) shows, besides the
canonical 401-aa transcript, only a retained-intron non-coding transcript, two nonsense-mediated-decay-tagged
transcripts predicting a truncated 145-aa product, and several very recent GENCODE/Havana-Tagene computational
gene models with no literature support for expression as protein or any binding/functional test. None of these
meets the spec's bar (a real, functionally tested isoform); per the task's explicit instruction to exclude and
say so clearly when no such isoform-specific story exists, TNFRSF11B was excluded and no row was written.

## Summary

| gene | outcome | class | cand_id |
|---|---|---|---|
| IL1R2 | kept | decoy_soluble | TH001 |
| IL1RL1 | kept | decoy_soluble | TH002 |
| CNTFR | excluded (shedding-based soluble form; functions as agonist-enabler, not decoy) | - | - |
| TNFRSF11B | excluded (no isoform-specific splice variant found; canonical secretion is gene-level) | - | - |

### ho2_targeted_mouse.md

# HO2 targeted follow-up: mouse orthologs of known human decoy-receptor genes

Held-out set 2, targeted search, curated 2026-11-14; AI-assisted, to be checked by the authors.

**Task.** Seven well-known decoy-receptor genes were nominated as a short, targeted follow-up list
(mouse, all confirmed not already in the development set, HO1, or HO2 as of the task brief). For each,
several have a well-characterized **human** decoy isoform already curated (TNFRSF1A delta6-TNFR1 PMID
22801493, TNFRSF1B DS-TNFR2 delta7,8 PMID 14688072, ERBB2 herstatin PMID 10485918, MET Met-877 PMID
18593464 — all in `curation/gold_standard_receptors.tsv`, the development set used here only as worked
examples of the kind of isoform story to look for). The question for each gene was whether the **mouse**
ortholog has the same or an analogous story, confirmed in mouse-specific primary literature, not assumed
by homology.

**Method.** For each gene: (1) PubMed search (`search_articles`/`get_article_metadata`, many query
variants per gene — gene symbol/aliases x soluble/alternative splicing/splice variant/decoy/exon
skipping/intron retention, with and without "mouse"); (2) the mouse UniProt reviewed (Swiss-Prot) entry
fetched in full flatfile form and checked for an `ALTERNATIVE PRODUCTS` (isoform) comment and for any
`PTM` comment explaining how a soluble/secreted form arises; (3) where UniProt cited a primary paper for
the soluble-form mechanism, that paper's abstract was pulled and read; (4) the human primary papers named
as worked examples were also checked for whether they report mouse/rat conservation.

**Result: all seven genes were excluded from this batch — no kept rows.** Below is the reasoning per
gene, with PMIDs.

## 1. Tnfrsf1a (mouse TNFR1) — excluded

No UniProt mouse isoform. The mouse Tnfrsf1a entry (UniProt P25118) carries no `ALTERNATIVE PRODUCTS`
comment at all; its only comment on a soluble form is a `PTM` line stating that "the soluble form (Tumor
necrosis factor-binding protein 1) is produced from the membrane form by proteolytic processing"
evidenced only `By similarity` to the human ortholog (P19438) — i.e. inferred from human, not demonstrated
in mouse, and proteolytic shedding rather than an alternative transcript. Targeted PubMed searches for a
mouse-specific exon-skipping / intron-retention / splice-variant soluble TNFR1 (the mouse analogue of
human delta6-TNFR1, PMID 22801493) returned nothing specific to mouse. The literature search did surface
a second, unrelated human-only TNFRSF1A splice story — TNFR1-d2, an exon-2-spliced, IRES-translated,
N-terminally truncated intracellular isoform implicated in TRAPS pathophysiology (Rittore et al. 2021,
PMID 33603056) — which only reinforces that the TNFRSF1A alternative-splicing literature is rich in human
and silent in mouse. Conclusion: only the human ortholog has been characterized this way; mouse Tnfrsf1a's
soluble form is proteolytic shedding, not a splice isoform, so it does not meet the gold-standard bar.

## 2. Tnfrsf1b (mouse TNFR2) — excluded

Directly and explicitly ruled out by the dedicated genomic characterization paper for this gene: Hurlé,
Segade, Rodríguez, Ramos & Lazo, "The mouse tumor necrosis factor receptor 2 gene: genomic structure and
characterization of the two transcripts" (Genomics 1998, PMID 9740674). The two mouse TNFR2 mRNAs (3.2 kb
and 4.1 kb) that motivated the paper's title are explained by alternative polyadenylation-site usage in
the 3' UTR of the terminal exon, not by alternative splicing of coding exons — the abstract states
verbatim: "No evidence of alternative splicing of the coding exons was found." Both transcripts therefore
encode the identical full-length receptor protein; there is no mouse coding-sequence analogue of the human
DS-TNFR2 delta7,8 splice decoy (PMID 14688072). Consistent with this, the mouse UniProt entry (P25119)
carries neither an `ALTERNATIVE PRODUCTS` comment nor even a `PTM` comment describing a soluble form (unlike
Tnfrsf1a, which at least gets a by-similarity shedding note) — mouse sTNFR2 is presumably generated purely
by proteolytic shedding, not discussed as an isoform in the curated entry at all. Excluded.

## 3. Erbb2 (mouse) — excluded

No UniProt mouse isoform (P70424, Neu) and no literature evidence of a mouse/rat herstatin analogue. The
original herstatin paper (Doherty, Bond, Jardim, Adelman & Clinton, "The HER-2/neu receptor tyrosine kinase
gene encodes a secreted autoinhibitor," PNAS 1999, PMID 10485918) reports herstatin mRNA expression
specifically in normal **human** fetal kidney and liver; mouse appears in that paper only as a heterologous
expression/transfection host (3T3 cells) for the recombinant human protein, not as evidence of an
endogenous mouse transcript. Repeated PubMed searches for a mouse or rat Erbb2/Neu intron-retention,
secreted-ectodomain, or autoinhibitor transcript analogous to herstatin returned nothing. Conclusion: only
the human ortholog has been characterized this way; no mouse Erbb2 isoform story currently exists in the
primary literature.

## 4. Met (mouse) — excluded

No UniProt mouse isoform (P16056). The "decoy Met" constructs described in the mouse-tumor-model
literature (Michieli et al., "Targeting the tumor and its microenvironment by a dual-function decoy Met
receptor," Cancer Cell 2004, PMID 15261142; Basilico et al., "Targeting the MET oncogene by concomitant
inhibition of receptor and ligand via an antibody-'decoy' strategy," Int J Cancer 2018, PMID 29693242) are
explicitly **engineered** soluble MET-ectodomain fusion proteins delivered by lentiviral vector or as
recombinant protein into mice — not naturally occurring splice isoforms. The paper that identified the
human Met-877 soluble splice variant already in the held-out set (Jin et al., "Novel splice variants
derived from the receptor tyrosine kinase superfamily are potential therapeutics for rheumatoid arthritis,"
Arthritis Res Ther 2008, PMID 18593464) cloned its alternative splice variants from a pooled **human**
tissue mRNA panel; mice appear in that study only as the arthritis-model host into which the secreted human
proteins were delivered by adenovirus, not as a source of an endogenous mouse MET splice variant. No
mouse-specific naturally occurring soluble/truncated Met transcript was found. Excluded.

## 5. Il1r2 (mouse) — excluded

The mouse UniProt entry (P27931) is unusually explicit and settles the question directly: it lists a
membrane form and a soluble form as two `CHAIN` (processed-product) features of the **same** precursor,
and its `PTM` comment states "A soluble form (sIL1R2) can also be produced by proteolytic cleavage at the
cell surface (shedding) involving a metalloproteinase" — shedding, not alternative splicing. There is no
`ALTERNATIVE PRODUCTS` comment. Moreover, the membrane form's defining property (no TIR domain, so it binds
IL-1 but cannot signal) is not the product of an alternative-splicing event competing against a TIR-domain-
containing form of the same gene — it is simply the single canonical Il1r2 gene product (the original
cloning paper, McMahan et al. 1991, PMID 1833184, and the decoy-receptor functional paper, Colotta et al.
1993, PMID 8332913, both describe the one receptor). There is therefore no "isoform" event to catalogue at
all for the membrane form, and the soluble form is shedding, not splicing. No mouse-specific publication
describing a genuine alternative Il1r2 transcript was found despite repeated targeted searches. Excluded
per the spec's requirement that `decoy_soluble`/`decoy_membrane` rows be built on a genuine alternative
transcript, not a baseline gene product or a proteolytic product.

## 6. Cntfr (mouse) — excluded (genuinely ambiguous mechanism considered, but moot)

The mouse UniProt entry (O88507) is explicit: CNTFR-alpha is GPI-anchored at the membrane, and its soluble
forms (a 100 kDa and a 90 kDa species) are generated by **enzymatic release** of the GPI anchor — by the
phospholipase GDPD2 in vivo, or by PI-PLC cleavage in vitro — not by alternative splicing. No
`ALTERNATIVE PRODUCTS` comment exists. This mirrors the task's own suspicion that the soluble CNTFR story is
shedding-like and out of scope. The literature search for a distinct alternatively-spliced soluble CNTFR
transcript (as opposed to GPI-anchor cleavage of the single canonical protein) found nothing for mouse (or,
by the "by similarity" citations in the mouse UniProt entry pointing to the human ortholog P26992, nothing
for human either). One related hit, Hashimoto, Kurita & Matsuoka, "Identification of soluble WSX-1 not as a
dominant-negative but as an alternative functional subunit of a receptor for an anti-Alzheimer's disease
rescue factor Humanin" (Biochem Biophys Res Commun 2009, PMID 19703422), does describe a genuine
alternatively spliced, secreted isoform that functions as an agonist-enabling (trans-signalling-like)
co-receptor subunit rather than a decoy — but it is a splice variant of **WSX-1/IL27RA**, a different gene
that partners with CNTFR for Humanin signalling, not a splice variant of Cntfr itself, so it is off-target
for this gene and not included. Because no splice-isoform of Cntfr itself exists in the mouse literature,
the genuinely interesting decoy-vs-agonist-switch question the task flagged (soluble CNTFR-alpha enabling
trans-signalling, à la soluble IL6R, versus acting as a simple decoy) never has to be adjudicated here —
there is no isoform to classify, only a proteolytically/enzymatically released form of the single canonical
protein. Excluded.

## 7. Tnfrsf11b / osteoprotegerin (mouse) — excluded

Canonical mouse OPG is already a constitutively secreted decoy for RANKL (no TM domain by default), and no
mouse alternative-splice isoform with a distinguishable property was found. The mouse OPG gene-structure
paper (Mizuno, Murakami, Nakagawa, Yasuda, Tsuda, Morinaga & Higashio, "Structure of the mouse
osteoclastogenesis inhibitory factor (OCIF) gene and its expression in embryogenesis," Gene 1998, PMID
9714833) describes a single five-exon gene (exons of 270, 367, 192, 225 and 1765 bp) with all four
cysteine-rich domains and both death-domain-homologous regions "rigidly conserved," and reports five
coding-sequence variants only as **strain polymorphisms** (129/Ola and NIH Swiss vs. BALB/cJ: R138P,
I161R, N165D, S288A, L296R — all missense SNPs, not splice isoforms; these are also annotated as `VARIANT`,
not `ALTERNATIVE PRODUCTS`, in the current UniProt entry O08712). No splice-variant-OPG paper for mouse was
found in PubMed despite dedicated searching. Per the task's own instruction, this is exactly the case to
exclude and say so: no isoform-specific story exists for mouse OPG beyond baseline secreted-receptor
biology.

## Summary

| gene | kept rows | reason |
|---|---|---|
| Tnfrsf1a | 0 | mouse soluble TNFR1 = proteolytic shedding (by-similarity only); no mouse splice paper found; human delta6-TNFR1 (PMID 22801493) not shown to be conserved |
| Tnfrsf1b | 0 | dedicated mouse gene-structure paper (PMID 9740674) explicitly finds no coding-exon alternative splicing; two transcripts differ only in 3' UTR/polyA site |
| Erbb2 | 0 | herstatin (PMID 10485918) is human-fetal-tissue-specific; mouse used only as a transfection host; no mouse/rat analogue found |
| Met | 0 | "decoy Met" (PMID 15261142, 29693242) is an engineered construct; natural ASV Met-877 (PMID 18593464) cloned from human tissue only; mice used only as the in vivo host |
| Il1r2 | 0 | UniProt explicitly attributes the soluble form to metalloproteinase shedding of the single canonical gene product, not splicing; no isoform event exists to catalogue |
| Cntfr | 0 | soluble CNTFR-alpha arises from GDPD2/PI-PLC-mediated GPI-anchor release, not splicing (mouse UniProt O88507 explicit); no Cntfr splice-isoform paper found (the one hit, PMID 19703422, concerns a different gene, WSX-1/IL27RA) |
| Tnfrsf11b | 0 | mouse OPG gene-structure paper (PMID 9714833) shows a single conserved 5-exon transcript; only strain-polymorphism missense variants reported, no splice isoform |

---

## HO2 targeted search round 2

### ho2_targeted2_human.md

# HO2 targeted search, round 2 (human) — gene-by-gene findings

Curated 2026-11-14, blind to IsoChat's calls and to all files listed as off-limits in the task brief. AI-assisted; to be checked by the authors. Round 2 of a targeted search for `decoy_membrane`, `decoy_soluble` and especially `trap_intracellular` examples among CellChatDB-adjacent receptors/ligands not already in the development set, HO1 or HO2. Searches used PubMed (via the MCP PubMed tool), UniProtKB flat-file records (`https://rest.uniprot.org/uniprotkb/<ACC>.txt`), and targeted web search where PubMed indexing missed a relevant paper (e.g. a conference-proceedings-style journal). Three of twelve candidate genes yielded a kept row (`curation/heldout/ho2_targeted2_human_curated.tsv`, cand_id UH001–UH003); nine are excluded below with the specific reason.

## Kept

**LEPR** — UniProt (P48357) lists five LEPR isoforms (A–E) produced by alternative splicing of the single-pass membrane receptor. Isoform E (P48357-5) lacks the entire transmembrane and cytoplasmic region (aa 840–1165 missing, VSP_001688) and is annotated as secreted; it is the classic soluble leptin-binding protein / soluble leptin receptor (OB-Re / SLR), originally reported alongside the signalling isoform OB-Rb in the founding cloning paper (Tartaglia et al. 1995, PMID 8548812). A dedicated human functional study (Yang et al. 2004, PMID 15016839) shows that SLR — stated to be "generated by alternative splicing of OB-R mRNA (OB-Re) and/or ectodomain shedding" — reduces leptin binding to the long signalling receptor OB-Rb and correspondingly reduces STAT3 tyrosine phosphorylation in a HEK293/OB-Rb reporter system, i.e. SLR sequesters leptin away from the signalling receptor. Kept as `decoy_soluble`, confidence medium: UniProt's isoform-E-specific antagonist annotation is by similarity to mouse (not direct human evidence), and the human functional assay used a pooled SLR preparation that may include shed receptor as well as the splice product.

**IL4R** — UniProt (P24394) lists isoform 2 as the "Soluble form" (sIL4Ralpha/splice, P24394-2), generated by a frameshift at aa 225–227 (YRE→NIC) followed by loss of aa 228–825 (rest of the TM domain plus the entire cytoplasmic domain). The primary paper establishing this as a genuine alternative-splicing product rather than a proteolytic fragment is Kruse et al. 1999 (PMID 10590262), which reports the genomic structure of human IL4Ralpha and shows a splice-derived soluble transcript (shuIL-4Ralpha/splice) distinct from the already-known shed form (shuIL-4Ralpha/prot). A follow-up genetic-association study (Hackstein et al. 2001, PMID 11491529) shows that a promoter SNP linked to this splice pathway lowers circulating total soluble IL-4R levels, supporting that the splice product is translated and secreted in vivo, though this is population-level, not a direct biochemical test of the isoform. The retained ectodomain (aa 26–224) is identical to the IL-4-binding domain solved by X-ray crystallography in complex with IL-4 (Hage et al. 1999, PMID 10219247), so the ligand-binding module is structurally intact even though the spliced protein itself was not directly re-tested for binding. Kept as `decoy_soluble` (binding module intact, per the 2026-11-12 decoy criterion), confidence medium. This is distinct from the engineered IL-4R-Fc fusion drug (e.g. Altrakincept/Nuvance) the task flagged as out-of-scope.

**IL11RA** — UniProt (Q14626) lists isoform HCR2 (Q14626-2), which lacks the C-terminal 32 residues (aa 391–422: the last TM residue plus the entire 31-aa cytoplasmic tail, VSP_011879). This isoform was first cloned alongside the canonical membrane receptor HCR1 in Cherel et al. 1995 (PMID 7670098), who describe "an isoform of the human IL-11 receptor that lacks the cytoplasmic domain". A 2016 mechanistic paper (Lokau et al. 2016, PMID 26876177) shows that soluble IL-11 receptor (sIL-11R) is biologically active and binds IL-11 to activate IL6ST/gp130-bearing cells that lack membrane IL11RA ("IL-11 trans-signalling"), and states explicitly that sIL-11R "is formed either by limited proteolysis of membrane-bound receptors... or directly secreted from the cells after alternative mRNA splicing" — i.e. both a shed and a splice-derived route exist for the same soluble entity, and UniProt's isoform-specific annotation (SUBCELLULAR LOCATION: Secreted; FUNCTION: agonist/trans-signalling) for isoform HCR2 carries an experimental (ECO:0000269) evidence code to this paper. Kept as `soluble_agonist` (not a decoy — it enables trans-signalling rather than blocking it), confidence medium, because the 2016 paper's functional assays do not appear to separate the HCR2 splice product from the ADAM10-shed ectodomain pool.

## Excluded

**IL2RA (CD25)** — UniProt (P01589) lists no alternative-splicing isoforms at all for human IL2RA. The modern primary literature is unambiguous that soluble CD25/sIL-2Ralpha is generated by proteolytic shedding, not splicing: Franke et al. 2024 (PMID 39427744) states plainly that "the sIL-2Ralpha is generated by proteolytic cleavage of the membrane-bound receptor" and studies how N-/O-glycosylation regulates ADAM10/ADAM17-mediated shedding. No splice-variant mRNA or protein for IL2RA was found in the literature search. Excluded: shedding, not a genuine alternative transcript.

**ROR1** — UniProt (Q01973) lists two non-canonical isoforms. (1) Isoform "Short"/T-ROR1 (Q01973-2) is a genuine alternative transcript (Reddy et al. 1996, PMID 8875995) encoding only the cytosolic C-terminal 388 aa (aa 550–937 of the full 937-aa protein) with the entire extracellular Wnt5a-binding region (Ig, Frizzled-CRD, Kringle) and the transmembrane domain missing. Per the trap criterion, an isoform that cannot bind its partner is `loss_of_function` regardless of retention location, and in any case the only evidence is mRNA detection (Northern blot) with no functional or localisation test — excluded for both reasons. (2) Isoform 3 (Q01973-3, 393 aa, ending within the Kringle domain, VAR_SEQ at aa 392–393) retains the Ig, Frizzled-CRD (Wnt5a-binding) and most of the Kringle domain, and UniProt's own sequence shows no transmembrane-like hydrophobic stretch at its C-terminus. This isoform appears to correspond to a transcript (reportedly GenBank NM_001083592) described at the protein level as a ~50–55 kDa truncated "Ror1-ECD" band on CLL cell surfaces by Baskar et al. 2008 (PMID 18223214, abstract does not itself describe the splice form in detail) and functionally modelled by Forouzesh et al. 2012 (PMID 23408137), who constructed an "exons 1–8" cDNA and showed by flow cytometry that the encoded protein reaches the CHO cell surface. However, Forouzesh et al. describe their construct as including "the entire extracellular and transmembrane domains", which conflicts with UniProt's isoform-3 boundary (ending before the annotated transmembrane region, aa 407–427, with no TM-like sequence of its own) — i.e. it is unresolved whether the real NM_001083592 transcript used in these studies matches UniProt's isoform 3 exactly, or is membrane-anchored at all. No Wnt5a-binding or signalling data exist for either truncated form. Given this unresolved structural inconsistency and the complete absence of ligand-binding/signalling evidence, ROR1 is excluded rather than forced into `decoy_membrane`.

**ROR2** — UniProt (Q01974) lists no alternative-splicing isoforms, and a targeted literature search for a ROR2 splice/truncated/soluble variant returned nothing. Excluded: no isoform found.

**TNFRSF13B (TACI)** — UniProt (O14836) lists two non-canonical isoforms: isoform 2 (O14836-2) loses CRD1 (aa 21–67 replaced by a single Trp) while retaining CRD2 (aa 70–104, the domain used in the APRIL co-crystal structure, PMID 15542592) and the full TM/cytoplasmic region; isoform 3 (O14836-3) has an altered C-terminal exon (aa 150–176 replaced) causing loss of the back part of the TM helix and the entire cytoplasmic domain (aa 177–293 missing), which could in principle produce a soluble ectodomain retaining both CRDs. However, both isoforms are known only from large-scale cDNA sequencing projects (Ota et al. 2004 MGC project, PMID 14702039, and an unpublished direct GenBank submission) with zero binding, secretion or signalling data. Excluded: real alternative transcripts, but no functional evidence beyond cDNA cloning (`expression_only`).

**TNFRSF13C (BAFF-R)** — UniProt (Q96RJ3) lists a second isoform that differs from the canonical sequence by a single inserted alanine (P→PA at aa 143) in a disordered cytoplasmic region, reported in the receptor's original cloning paper (Thompson et al. 2001, PMID 11509692) with no separate functional characterisation. This difference is too minor and uncharacterised to support any class assignment. Excluded: no meaningful isoform-specific story.

**TNFRSF17 (BCMA)** — UniProt (Q02223) lists isoform 2/TV4 (Q02223-2), in which aa 44–93 (part of the ectodomain, the entire TM signal-anchor, and part of the cytoplasmic tail) are replaced by a single Arg, consistent with a secreted truncated receptor retaining the single ligand-binding cysteine-rich domain (aa 7–41, intact) used by BCMA for high-affinity APRIL/BAFF binding (PMID 15542592). This transcript was identified by Smirnova et al. 2008 (PMID 17825416, "Identification of new splice variants of the genes BAFF and BCMA"), detected by RT-PCR only in some CD19+ B-cell samples, and separately deposited as "a novel, secreted isoform of human TNFRSF17" in an unpublished GenBank submission (Maia et al. 2004, not a citable primary paper). The Smirnova paper states explicitly that "functional studies ... are needed for elucidation of their significance," i.e. no binding, secretion or signalling assay exists for this isoform. The well-known, clinically important "soluble BCMA" biomarker in multiple myeloma is generated by gamma-secretase-mediated shedding of the membrane receptor, a distinct and out-of-scope mechanism. Excluded: genuine splice isoform exists but is untested (`expression_only`).

**FGF1** — UniProt (P05230) lists isoform 2, a drastically truncated 60-aa protein (aa 57–60 altered, aa 61–155 missing, VSP_036536/036537) corresponding to "aFGF'" first described by Yu et al. 1992 (PMID 1372643): generated by skipping the entire second coding exon, and shown functionally to "elicit only minimal fibroblast proliferation" and to "antagonize the effects of acidic fibroblast growth factor when added exogenously to or when coexpressed with aFGF" in BALB/c/3T3 cells. This is a real, functionally tested alternative-splicing product, but it removes almost the entire beta-trefoil fold (the fold requires essentially the whole 140+ residue core, including the heparin-binding region aa 127–143), so the protein is grossly truncated/misfolded rather than intact — per the trap criterion this would be `loss_of_function` (dominant-negative without a demonstrated intact binding module), not `trap_intracellular`, and in any case the paper describes it acting when "added exogenously" or secreted alongside full-length FGF1, i.e. it is not described as retained intracellularly. No isoform was found that is otherwise intact but specifically fails the Cu2+/S100A13-dependent non-classical secretion pathway (PMID 11432880, PMID 20220137) while an "exported" full-length counterpart signals normally — the nuclear-localisation-signal region (aa 24–27) and the rest of the known export/import machinery are identical between isoform 1 and isoform 2 as far as the shared N-terminal 56 residues go. Excluded: the only documented isoform is a structural truncation, not a topogenic trap, and additionally lacks the receptor-binding fold needed to call it a decoy.

**IFNGR1** — UniProt (P15260) lists isoform 2, which has an alternative N-terminal 28 residues replacing the native signal peptide (aa 1–17) with a different, unrelated 18-aa leader (MLLKSPENSLLQFQFKYG, VAR_SEQ aa 1–28), an altered segment near the end of the ectodomain (aa 184–196), and loss of the rest of the ectodomain plus the entire transmembrane and cytoplasmic domains (aa 197–489 missing). This is structurally exactly the kind of case the task asked about — an alternative/non-functional signal peptide potentially causing intracellular retention of an otherwise substantially intact IFN-gamma-binding ectodomain fragment (~183 aa of the ~228-aa D1 ligand-binding domain retained). However, this isoform is known only from a single cDNA clone identified by the Ota et al. 2004 MGC large-scale sequencing project (PMID 14702039, tissue: amygdala) with no expression, localisation, binding or signalling data of any kind — it has not even been confirmed as a translated, stable protein. Excluded: a structurally plausible topogenic-trap hypothesis with zero supporting evidence beyond a single cDNA sequence (`expression_only`).

**IFNGR2** — UniProt (P38484) lists no alternative-splicing isoforms, and a targeted search for an IFNGR2 splice/truncated/soluble variant returned nothing. Excluded: no isoform found. (The well-documented soluble IFNGR2 ectodomain in the literature arises from shedding, which is out of scope per the task brief.)

## Search notes
- UniProt isoform comments were fetched per gene at `https://rest.uniprot.org/uniprotkb/<ACC>.txt` and cross-checked against the cited primary literature via the PubMed MCP tool (`search_articles`, `get_article_metadata`); every PMID listed above and in the TSV was verified by title/abstract fetch.
- Web search (not PubMed) was used once, for the ROR1 CLL "Ror1-ECD" construct paper (Forouzesh et al. 2012), which is indexed in PubMed under PMID 23408137 but was first located via general web search because the initial PubMed query string did not surface it.
- Two full-text fetch attempts (Cell Reports webpage for PMID 26876177; Europe PMC REST API) failed (client error / rate limit) and were not pursued further given the UniProt curator's experimentally-tagged (ECO:0000269) isoform-specific annotations, which were used instead.

### ho2_targeted2_mouse.md

# HO2 targeted search, round 2 (mouse) — curation notes

Held-out set 2, targeted search round 2, curated 2026-11-14; AI-assisted, to be checked by the authors.
Scope: 9 mouse genes (Ror1, Ror2, Il2ra, Tnfrsf13b, Tnfrsf13c, Tnfrsf17, Fgf1, Ifngr1, Ifngr2), each checked
independently in mouse-specific literature and against mouse UniProt "Alternative products" annotations (own
UniProt REST queries plus PubMed searches/PMID verification via `get_article_metadata`/`search_articles`).
Result: **0/9 kept** — a second consecutive clean negative round, for different reasons per gene (see below).
No row was added to `ho2_targeted2_mouse_curated.tsv` (header only).

## Ror1 — EXCLUDED
Mouse UniProt canonical entry Q9Z139 (ROR1_MOUSE, 937 aa) carries **no "Alternative products" annotation**
(confirmed by direct query). RefSeq does list a second mouse transcript (NM_001312690.1/NP_001299619.1,
"isoform 2") that skips several exons and uses an extended/frameshifted terminal exon, truncating the protein
before the tyrosine-kinase domain while apparently leaving the signal peptide, Ig/Frizzled-CRD/Kringle
ectodomain (the Wnt5a-binding module) and TM intact — a genuine alternative transcript by gene-model annotation,
not an engineered construct or shedding product. However, no functional characterization of this transcript
exists at all, even for the human ortholog: a 2022 bioinformatic/expression survey of human ROR1 splice variants
(Chatterjee et al., *Biomedicines*, PMID 36289823) explicitly states that the analogous kinase-domain-less human
ROR1-v2 transcript "has not been analyzed in detail" — no binding, localization or signalling data in any
species. This sits below the spec's `expression_only` floor (not even confirmed at the protein level in mouse),
so it is excluded rather than assigned a class.

## Ror2 — EXCLUDED
Mouse UniProt canonical entry Q9Z138 (ROR2_MOUSE, 944 aa) has **zero annotated alternative-splice isoforms**;
every other mouse "Ror2" UniProt accession (A0A803YUD8, Q8BSP6, Q8C3W2, Q3TZP9, E9PUN5, Q8K0Q8, plus recent
Ensembl-only entries) is a redundant/partial automated gene-model submission from the same locus, not a
functionally distinct isoform. PubMed searches ("Ror2 alternative splicing truncated isoform", "Ror2 soluble
ectodomain Wnt5a mouse", "Ror2 Robinow brachydactyly splicing") returned nothing. A 2024 structure-function study
of the ROR2 cysteine-rich domain (soluble ROR2 ectodomain constructs tested in Ror1/Ror2 double-knockout mouse
embryonic fibroblasts) is relevant mechanistically but uses engineered truncations to dissect domain function,
not naturally occurring splice products. Human ROR2 mutations causing Robinow syndrome/brachydactyly type B are
germline point/truncating *mutations*, not alternative-splicing products of the wild-type transcript, so they are
out of scope by the task's own stated caveat. Clean negative — no isoform story of any kind.

## Il2ra (CD25) — EXCLUDED
Mouse UniProt entry P01590 (IL2RA_MOUSE, 268 aa, reviewed) has **no "Alternative products" section** (confirmed
independently by direct query — all other "Il2ra" accessions are unreviewed TrEMBL duplicates of the same
locus). Targeted PubMed searches ("mouse Il2ra alternative splicing soluble CD25", "murine soluble IL-2 receptor
alpha splice variant", "CD25 mRNA transmembrane exon skipping mouse") found no mouse-specific splice-derived
soluble CD25 story. Instead, the mouse-specific literature explicitly attributes soluble CD25 to **proteolytic
shedding**: Kirschke et al. 2022 (*J Biol Chem*, PMID 35398356) show that CD4-lineage-specific ADAM10 knockout
mice have reduced serum soluble CD25 in vivo, directly implicating ADAM10-mediated ectodomain shedding; Agueznay
et al. 2007 (*Clin Exp Immunol*, PMID 17680822) implicate MMP-9 in protease-mediated release; and the classic
Junghans & Waldmann 1996 study (*J Exp Med*, PMID 8666917) frames soluble Tac/CD25 explicitly as a
surface-shed, truncated form with its own catabolism kinetics. No mouse transcript lacking the transmembrane exon
has been reported. Clean negative — shedding, not splicing, exactly the mechanism the task flagged as out of
scope.

## Tnfrsf13b (TACI) — EXCLUDED
Mouse UniProt entry Q9ET35 (TR13B_MOUSE, 249 aa) has **no alternative-products annotation**. The only other
mouse "Tnfrsf13b" UniProt accessions (B1ATI4, 140 aa; B1ATI3, 73 aa) are unreviewed, non-terminal (`NON_TER`)
automated Ensembl gene-model fragments identical to the canonical sequence up to their truncation point — i.e.
incomplete predictions, not characterized alternative transcripts. No paper was found describing a mouse TACI
splice isoform analogous to the well-documented human TACI-ΔCRD1/TACI-S short isoform from CVID genetics; that
human story has not been shown to have a mouse counterpart. Clean negative.

## Tnfrsf13c (BAFF-R) — EXCLUDED
Mouse UniProt Q9D8D0 (TR13C_MOUSE, 175 aa) **does** carry an annotated splice isoform — isoform 2 (Q9D8D0-2,
feature VSP_006506, an 11-residue deletion at positions 133–143), sourced to the founding BAFF-R discovery paper
(Thompson et al. 2001, *Science*, PMID 11509692; confirmed independently via UniProt REST query and
`get_article_metadata`). The deleted segment, however, lies entirely within the **cytoplasmic tail** (TM
≈72–92; cytoplasmic 93–175), well outside the extracellular BAFF-binding CRD (≈residues 29–34 within aa 1–71).
The Thompson et al. paper (about discovering BAFF-R and the A/WySnJ B-cell-deficiency locus) never functionally
tests isoform 2 — it is a second cDNA clone recorded alongside the canonical sequence, with no binding or
signalling data, and no follow-up study has characterized it since. This is `expression_only` by the spec's own
exclusion rule, and in any case the deletion does not touch the ligand-binding module, so even if tested it would
most likely just be `competent` with no behavioral distinction worth a row. Excluded.

## Tnfrsf17 (BCMA) — EXCLUDED
Mouse UniProt O88472 (TR17_MOUSE, 185 aa) likewise carries an annotated isoform 2 (O88472-2, feature
VSP_006507, a 5-residue deletion at positions 87–91), sourced to the original mouse BCMA cloning paper (Madry et
al. 1998, *Int Immunol*, PMID 9846698; confirmed independently). As with BAFF-R, the deleted segment falls
entirely within the **cytoplasmic domain** (TM ≈50–70; cytoplasmic 71–185) and does not touch the extracellular
TNFR-Cys-repeat ligand-binding region (≈1–49). The paper describes cloning the murine BCMA cDNA/genomic
structure (3 exons, 185-aa canonical protein) and records isoform 2 as a second sequence with no functional
characterization; no later study tested it. `Expression_only`; excluded.

## Fgf1 — EXCLUDED
Mouse UniProt P61148 (FGF1_MOUSE, 155 aa) has **no alternative-products annotation at all** (confirmed
independently); every other mouse "Fgf1" UniProt accession is an unreviewed, automated TrEMBL/Ensembl
prediction, mostly short N-terminal fragments, none annotated as a distinct topogenic variant. The genuine FGF1
isoform diversity that does exist in the literature is **transcriptional, not a protein-level splice contrast**:
four alternative, tissue-specific, untranslated first exons/promoters (−1A/−1B/−1C/−1D; Myers et al. 1993,
*Oncogene*, PMID 7678925, human data) all splice onto the same protein-coding exon, producing mRNAs that differ
only in the 5′UTR and encode the **identical 155-aa protein** — this cannot carry a topogenic (signal-peptide-
loss / NLS-gain) distinction as the `trap_intracellular` class requires, because there is no protein-sequence
difference between the "isoforms." The well-documented FGF1 nuclear-vs-exported duality is a property of this
single constitutive protein, governed post-translationally (association with the S100A13/Cu2+/synaptotagmin-1
unconventional release complex; cell-cycle-dependent nuclear import via its C-terminal NLS), not by two distinct
splice or translation products. This contrasts with FGF2, where alternative CUG-initiated start codons do
generate separate nuclear high-molecular-weight N-terminally extended isoforms versus the cytoplasmic AUG-
initiated form — no analogous alternative-initiation or splicing event was found for FGF1 itself in mouse (or
human) literature despite a specific search for it. Excluded: no genuine protein-sequence isoform contrast
exists to classify.

## Ifngr1 — EXCLUDED
Mouse UniProt P15261 (INGR1_MOUSE) has no `cc_alternative_products` or `ft_var_seq` annotation. PubMed searches
("Ifngr1 alternative splicing soluble mouse", "interferon gamma receptor truncated cytoplasmic domain splice
variant mouse", "IFNGR1 intracellular retention nuclear localization isoform") returned no mouse-specific splice
isoform. The well-known mouse "soluble IFN-γ receptor / IFN-γ-binding protein" literature from the 1990s
describes **proteolytic shedding** of the ectodomain of the single-transcript receptor — explicitly the
mechanism the task flagged as out of scope — not an alternative transcript. Clean negative.

## Ifngr2 — EXCLUDED
All mouse "Ifngr2" UniProt entries (Q63953, Q3UVK9, Q8C352, plus Ensembl-predicted proteins) are unreviewed
TrEMBL records with no curated isoform/var_seq annotation. The original cloning literature for the AF-1/IFNGR2
accessory factor (reviewed in Pestka et al. 1994, PMID 7705745) describes a single gene product; no soluble or
intracellularly-retained splice variant has been documented for mouse Ifngr2 in any search performed
("interferon gamma receptor 2 accessory factor alternative splice isoform", "interferon gamma receptor 2 mouse
low-responder strain splice"). Clean negative.

## Summary
0 of 9 genes yielded a kept row. Three distinct negative patterns: (1) Ror1, Ror2, Il2ra, Tnfrsf13b, Fgf1,
Ifngr1, Ifngr2 — no genuine isoform-specific mouse functional story exists at all (either no alternative
transcript, only engineered constructs, or the documented mechanism is shedding/post-translational rather than
splicing); (2) Tnfrsf13c and Tnfrsf17 — genuine UniProt-annotated splice isoforms exist (from their 1998/2001
founding cloning papers) but the spliced segment is confined to the cytoplasmic tail, never touches the
extracellular ligand-binding CRDs, and was never functionally tested — `expression_only`, which the spec
explicitly excludes from gold standard. As with round 1, these are offered as clean, well-documented negative
results rather than forced/weak positive calls.

---
