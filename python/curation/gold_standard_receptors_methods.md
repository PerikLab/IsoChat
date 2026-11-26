# Gold standard (receptor side) — curation log

Curator: Claude agent (receptor-side part), run date 2026-11-02.
Scope: CellChatDB human genes with roles receptor / co_A_receptor / co_I_receptor (and soluble binding proteins listed as antagonists),
from `resources/annotation/homo_sapiens/cellchat_roles.tsv`. Ligand isoforms were left to the ligand curator.
Built from literature and UniProt only; IsoChat calls were not consulted.

## Tools / sources
- PubMed (NCBI) via the PubMed MCP connector: `search_articles`, `lookup_article_by_citation`, `get_article_metadata`
  (title + abstract fetched for every PMID in the table), `get_full_text_article` (PMC full text when the abstract
  did not give the isoform structure or which isoform was tested).
- UniProtKB REST (`rest.uniprot.org/uniprotkb/search?...fields=cc_alternative_products,ft_var_seq` and
  `includeIsoform=true` for isoform lengths): isoform accessions, VSP definitions and the PMIDs UniProt cites for each VSP.
- Isoform -> UniProt mapping: by isoform name/synonym in ALTERNATIVE PRODUCTS, by length and by the unique C-terminal
  sequence / exon event reported in the paper. Rows without a UniProt isoform give the exon event and the novel peptide
  so the transcript can be matched by translated sequence.

## Rules applied
- Only primary experimental papers; every PMID's abstract (or full text) was read and had to name the isoform and the tested claim.
- `expression_only` isoforms were not entered. Binding-only evidence -> confidence `medium`; isoform expressed and tested
  functionally (signalling/inhibition/in vivo) -> `high`.

## Log by family (queries, screened, kept)

### VEGFR / NRP / TIE (FLT1, KDR, FLT4, NRP1, NRP2, TEK, TIE1)
- UniProt: FLT1 P17948, KDR P35968 (+ mouse P35918), FLT4 P35916, NRP1 O14786, NRP2 O60462, TEK Q02763, TIE1 P35590.
- PubMed: `soluble neuropilin-2 s9NRP2 VEGF-C sequestration splice` (1 hit, kept); `FLT4 two isoforms biochemical characterization short long VEGFR-3 carboxyl terminus` (0 hits).
- PMIDs screened: 8248162, 18515749, 18593464 (full text), 20512933, 19668192 (full text), 10688880, 11112349, 8700872, 25752543.
- Kept: 8248162, 18515749, 18593464, 19668192, 10688880, 25752543. Dropped: 20512933 (intracellular kinase-only i21-VEGFR1, not a ligand-facing isoform), 11112349 (cloning/expression of s9NRP2 only; used as note), 8700872 (VEGF-C paper, not an isoform study).
- TEK: UniProt isoforms 2/3 come only from cDNA sequencing (14702039); no functional paper found -> nothing kept.
- FLT4 long vs short C-terminus (P35916-1/-2): no functional comparison found in this pass.
### Receptor-tyrosine-kinase soluble ASV screen (Jin et al. 2008, PMID 18593464, full text read)
- 10 ASVs expressed; ligand binding shown for VEGFR1-541, VEGFR2-712, VEGFR3-765 (in solution), PDGFRB-336, MET-877, CSF1R-306, TIE1-751 -> kept (7 rows).
- c-Kit-413 and FGFR1-320 secreted but ligand binding not shown -> dropped (FGFR1-320 reduced arthritis but no binding data). RAGE not a CellChat receptor.
### EGFR family (EGFR, ERBB2, ERBB3, ERBB4)
- UniProt: P00533, P04626, P21860, Q15303.
- PubMed: `herstatin intron 8 HER-2 secreted autoinhibitor` (1, kept); `secreted ErbB3 isoform inhibits heregulin-stimulated activation` (1, kept); `(soluble OR truncated) EGFR alternative transcript isoform inhibits EGF signaling human` (2, both irrelevant); `Elenius K[Author] AND (ErbB4 OR HER4) AND isoform` (23 hits, titles screened); citation lookup Elenius 1999 Oncogene 18:2607.
- PMIDs screened: 10485918, 11389077, 9681822, 19664633, 9333014, 9334263, 10353604. Kept: 10485918, 11389077 (+9681822 for transcript structure), 9334263, 10353604.
- EGFR soluble isoforms (P00533-2/-3/-4): only expression/cloning papers found -> not entered.
### FGFR1-3
- UniProt: P11362, P21802, P22607; mouse P16092, Q61851.
- Citation lookups: Werner 1992 MCB 12:82; Chellaiah 1994 JBC 269:11620.
- PMIDs screened: 1309608, 1652059, 7866434, 2167437, 1313574, 7495869, 1309595, 7512569, 11703096, 1647213.
- Kept: 1309608, 2167437, 1309595 (2 rows), 7512569, 11703096. Dropped as expression/cloning only: 1652059, 7866434, 1313574, 7495869, 1647213.
### KIT, RET, NTRK1-3
- UniProt: KIT P10721, RET P07949 (+ mouse P35546), NTRK1 P04629, NTRK2 Q16620 (+ mouse P15209), NTRK3 Q16288 (+ mouse Q6VNS1).
- Citation lookups: de Graaff 2001 Genes Dev 15:2433; Tacconelli 2004 Cancer Cell 6:347; Eide 1996 J Neurosci 16:3123; Caruana 1999 Oncogene 18:5573; Palko 1999 J Neurosci 19:775; Clary 1994 PNAS 91:11133; Dorsey 2006 Neuron 51:21; Esteban 2006 J Cell Biol.
- PubMed: `truncated TrkB.T1 dominant negative BDNF mouse in vivo isoform` (1 hit, kept 22209410).
- PMIDs screened: 11562352, 15488758, 8627351, 10523834, 9880597, 7972023, 22209410, 16815329, 16636148. All kept except 7972023 (TrkA-I vs TrkA-II, NT-3 responsiveness: experiment in rat PC12nnr5 with rat cDNAs; not entered because only human/mouse rows are in scope).
### INSR, GHR, PRLR, EPOR, MPL, LEPR
- UniProt: INSR P06213, GHR P10912, PRLR P16471, EPOR P19235, MPL P40238 (+ mouse Q08351), LEPR P48357 (+ mouse P48356).
- PubMed: `soluble erythropoietin receptor splice variant inhibits erythropoietin` (0 hits); `(Mpl-K OR c-mpl-K OR "MPL-K") thrombopoietin receptor isoform` (2 hits, both expression-only).
- Citation lookups: Coers 2004 JBC; Frasca 1999 MCB 19:3278; Dos Santos 2004 Nat Genet 36:720; Bjorbaek 1997 JBC 272:32686; Ghilardi 1996 PNAS 93:6231.
- PMIDs screened: 9058373, 8855247, 9360546, 11518703, 10585417, 12351696, 12580759, 1324524, 15210714, 10207053, 15208626, 9405487, 8692797, 11027834, 9369413.
- Kept all except 11027834 and 9369413 (MPL-P/MPL-K expression only). MPL-K (P40238-2): no functional paper found -> not entered (spec example); Mpl-tr (mouse, Q08351-2) entered instead. GHR1-277 (P10912-3): described but not functionally tested (<1% of transcripts) -> not entered. EPOR-S (soluble, P19235-2): no functional primary paper found in this pass -> not entered.
### Class I/II cytokine receptors and IL-1R family (IL4R, IL5RA, IL6R, IL6ST, IL7R, IL1RAP, IL1RL1, IL13RA2, IL23R, CSF2RA, CSF2RB, CSF3R, IL3RA, IFNAR2, OSMR)
- UniProt: P24394, Q01344, P08887, P40189, P16871, Q9NPH3, Q01638, P15509, P32927, Q99062, P26951, P48551, Q5VWK5, Q99650; mouse P16382, P14719, O88786.
- PubMed: `differentially spliced soluble interleukin-6 receptor DS-sIL-6R trans-signaling` (1, kept); `soluble IL7R exon 6 skipping IL-7 bioactivity autoimmunity` (0); `soluble IL7Ralpha potentiates IL-7 bioactivity` (2, kept 23610432); `human soluble interleukin-4 receptor alpha alternative splicing exon 8 isoform` (0); `IL-4 receptor soluble isoform splice variant human antagonist IL-4` (0); `Gale RE[Author] AND truncated isoform beta chain ...` (1, kept); `White SM[Author] AND class IV granulocyte colony-stimulating factor receptor isoform` (2, kept 10828013); `Tabata Y[Author] AND IL-13 receptor alpha2 alternative splicing soluble` (2, kept 17114462).
- Citation lookups: Smith 2003 Immunity 18:87; Smeets 2005 Arthritis Rheum 52:2202; Crawley 2010 J Immunol; Smith 2009 Immunity 30:817; Gregory 2007 Nat Genet 39:1083; Hayakawa 2007 JBC 282:26369; Yu 2010 J Immunol 185:7302; Raines 1991 PNAS 88:8203; Diveu 2006 JBC 281:36673 (Sommer 2014 sgp130-E10 and Lundstrom STM lookups ambiguous/not found).
- PMIDs screened: 1833065, 1495999, 1732409, 10880057, 10799889, 12530978, 15986350, 20304824, 19481478, 15100312, 23610432, 17660817, 17623648, 1832774, 19109256, 7665574, 7759950, 7588638, 2147944, 21076058, 17028186, 9414269, 10828013, 17114462, 2805066.
- Dropped: 1732409 (IL5RA cloning; soluble clone not functionally tested). Human soluble IL4R (P24394-2): no primary functional paper found in this pass -> not entered (mouse secreted Il4r entered instead).
### TNFRSF and checkpoint receptors (FAS, TNFRSF1A, TNFRSF1B, CD40, TNFRSF11A, TNFRSF9, CTLA4, PDCD1)
- UniProt: P25445, P19438, P20333, P25942 (+ mouse P27512), Q9Y6Q6, Q07011 (no isoforms), P16410, Q15116 (no isoforms).
- Citation lookups: Cheng 1994 Science 263:1759; Gregory 2012 Nature 488:508; Oaks 2000 Cell Immunol 201:144; Ward 2013 Eur J Immunol; Wan 2006 J Immunol 177:8844; Papanastasiou 2012 Breast Cancer Res.
- PMIDs screened: 7533181, 8648105, 14688072, 11172023, 7510905, 22801493, 23664977, 18595775, 10831323, 23400950, 23575697 (wrong hit of ambiguous lookup), 17142787, 22824341 (full text read for RANK-c localisation).
- Dropped: 11172023 (CD40 isoforms; abstract does not establish whether type II is secreted or retained, full text not in PMC -> class undecidable); 18595775 (CTLA4 isoform expression only); 23575697 (unrelated). TNFRSF9 (sCD137) not entered (no UniProt isoform, no splice-specific functional paper checked).
### TGF-beta family receptors (TGFBR2, ENG, ACVR1B, ACVR1C, BMPR2)
- UniProt: P37173, P17813, P36896.
- Citation lookups: Rotzer 2001 EMBO J; Zhou 2000 Mol Endocrinol 14:2066; Velasco 2008 J Cell Sci 121:913; Blanco 2008 Circ Res 103:1383; Bellon 1993 Eur J Immunol 23:2340.
- PMIDs screened: 11157754, 11117535, 18303046, 18974388, 34568316, 8370410. Kept all except 11117535.
- Dropped: 11117535 (truncated ALK4 isoforms are dominant-negative, but the tested pituitary-tumour isoforms could not be mapped to UniProt P36896-2/-3 or to a defined exon structure from the abstract). ACVR1C, BMPR2: not searched in depth (time).
### Additional receptor families for membrane decoys / positive controls (GHSR, DRD2, DRD3, IL31RA, EPHA7, CXCR3)
- UniProt: Q92847, P35462, Q8NI17, P49682; mouse Q61772 (Epha7), P61168 (Drd2).
- Citation lookups: Leung 2007 Cell Signal 19:1011; Elmhurst 2000 Brain Res Mol Brain Res; Diveu 2004 Eur Cytokine Netw; Holmberg 2000 Nature 408:203; Lasagni 2003 J Exp Med 197:1537; Usiello 2000 Nature 408:199.
- PMIDs screened: 17229547, 11039730, 15627637, 11089974, 12782716, 11089973, 11798182. Kept all except 11798182 (TrkB-T-Shc: not phosphorylated by full-length TrkB; inhibitory role only proposed, not tested).
### Final additions (ACVR1B, IFNAR2 mouse, CRHR1, PTPRC, CD44, IL12RB1, PRLR SF1c)
- PubMed: `Alexander JM[Author] AND activin receptor pituitary adenoma alternate splicing` (1); `IL-12Rbeta1 isoform 2 splicing Mycobacterium tuberculosis dendritic cell migration` (0).
- Citation lookups: Hardy 2001 Blood 97:473; Grammatopoulos 1999 Mol Endocrinol 13:2189; Xu 2002 Nat Immunol 3:764; Orian-Rousseau 2002 Genes Dev 16:3074; Katagiri 1999 Cancer Res 59:219; Robinson 2010 J Immunol (not found); Dubois 1999 JBC (ambiguous).
- PMIDs screened: 8636304, 8058741, 11154225, 10598591, 12134145, 12464636, 9892210, 20032052.
- Kept: 11117535 + 8058741 (ALK4-2, medium, mapping assumed), 11154225, 10598591, 12134145.
- Dropped: 8636304 (ALK4 variant expression only); 12464636 (CD44v6 is a MET co-receptor, but the exact v-exon composition of the tested isoform is not given in the abstract -> cannot map among 19 UniProt isoforms); 9892210 (CD44 variants/OPN, rat cells, isoforms unspecified); 20032052 (PRLR SF1c: sperm expression study, isoform not functionally tested).

## Families checked with nothing usable (this pass)
- TEK (TIE2): UniProt isoforms only from cDNA sequencing; no functional isoform paper found.
- FLT4 long vs short C-terminus: no functional comparison found (only the secreted VEGFR3-765 entered).
- EGFR soluble isoforms (P00533-2/-3/-4, TEGFR/p110): cloning/expression papers only.
- MPL-K (P40238-2, spec example): only expression papers found (11027834, 9369413); not entered.
- GHR1-277, IL5RA soluble S2, EPOR-S, human soluble IL4R: no functional test found.
- CD40 isoforms (11172023): signalling-disabling isoforms shown, but fate (secreted vs retained) of type II not resolvable without full text.
- ACVR1C, BMPR2, NOTCH1-4, ROBO1/2, UNC5, DCC, PLXN, LILRB, NCAM1, ICAM/SELL, TNFRSF9/10A/25, IL2RA/B, IL15RA, IL17RA/RC, IFNGR1/2, FLT3, CSF1R (other than the ASV), PDGFRA, CD44: not curated in this pass (time) or isoform could not be mapped (CD44v6, 12464636; CD44v/OPN, 9892210 rat).
- TrkA-I vs TrkA-II (7972023): rat-only experiment, left out (human/mouse scope).
- TrkB-T-Shc (11798182): inhibitory role proposed but not tested.
- Ligand-like antagonists (IL1RN, IL36RN) and CD274 were left to the ligand curator (they appear in gold_standard_ligands.tsv).

## Summary
- Distinct PMIDs screened (metadata/abstract fetched): 109 (+3 PMC full texts: 18593464, 19668192, 22824341). Distinct PMIDs cited in the table: 86.
- Rows kept: 76 (homo_sapiens 61, mus_musculus 15).
- Classes: decoy_soluble 35, competent 19, decoy_membrane 15, loss_of_function 3, trap_intracellular 2, soluble_agonist 2.
- Confidence: high 48, medium 28.
- Genes (58): ACVR1B, CRHR1, CSF1R, CSF2RA, CSF2RB, CSF3R, CTLA4, CXCR3, DRD2, DRD3, ENG, EPHA7, EPOR, ERBB2, ERBB3, ERBB4, FAS, FGFR1, FGFR2, FGFR3, FLT1, FLT4, GHR, GHSR, IFNAR2, IL13RA2, IL1RAP, IL1RL1, IL23R, IL31RA, IL3RA, IL4R, IL5RA, IL6R, IL6ST, IL7R, INSR, KDR, KIT, LEPR, MET, MPL, NRP1, NRP2, NTRK1, NTRK2, NTRK3, OSMR, PDCD1, PDGFRB, PRLR, PTPRC, RET, TGFBR2, TIE1, TNFRSF11A, TNFRSF1A, TNFRSF1B.

## Rows flagged as uncertain (see `notes` column)
- IL7R soluble (medium): sIL7R inhibits IL-7 in vitro but potentiates it in vivo; functional papers used plasma/recombinant sIL7R, not explicitly the exon 6-skipped form.
- Mus Ifnar2a (soluble_agonist, medium): dual agonist/antagonist.
- Ob-Ra (decoy_membrane, medium), EPOR-T and PRLR intermediate (competent, partial signalling), CSF3R class IV (decoy_membrane, proliferation intact), CRH-R1d (loss_of_function, partial): partially signalling isoforms, class is a judgement call.
- Mapping assumptions: Fgfr3-IIIb species (mouse, inferred), TrkC-T1 = Q6VNS1-3, EphA7-T1 vs T2, IL31RA short = Q8NI17-9, sOSMR = Q99650-2, sCTLA-4 = P16410-5, ALK4-2 = P36896-2, FLT4 VEGFR3-765 length (UniProt 830 aa vs paper 765 aa).
- Rows without UniProt isoform (map by translated sequence from the exon description): TIE1 Tie1-751, MET Met-877, ERBB2 herstatin, ERBB3 p85-sErbB3, Fgfr1-IIIa (mouse), IL7R soluble, CSF2RB betaIT, IL23R delta9, PDCD1 sPD-1, DRD3 D3nf.
- Non-ligand-binding inhibitors labelled decoy: herstatin (binds HER2), FasDel2 (N-terminal 49-aa domain), GHS-R1b and D3nf (dominant-negative heterodimers, no ligand binding shown).
