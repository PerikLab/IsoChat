# Gold standard (ligand side) — curation log

Curator: Claude agent (ligand/agonist/antagonist genes of CellChatDB human, `cellchat_roles.tsv`; receptor-only genes left to the receptor curator).
Date of searches: 2026-11-02.
Sources: PubMed (NCBI E-utilities via PubMed MCP: `search_articles`, `get_article_metadata`), UniProtKB REST
(`rest.uniprot.org/uniprotkb/search?...fields=cc_alternative_products` and `includeIsoform=true&fields=accession,length`)
for isoform accessions/lengths. Every PMID in the TSV had its title+abstract fetched and checked for (i) the isoform and (ii) the functional claim.
Curated without looking at IsoChat calls.

Conventions: `aa_length` = UniProt isoform length (precursor incl. signal peptide) unless noted; `class` per GOLD_STANDARD_SPEC.md.

## Family log (query -> hits screened -> kept)

### VEGFA / VEGFB / PGF
- UniProt ALTERNATIVE PRODUCTS: P15692 (17 isoforms), P49765 (2), P49763 (4).
- `VEGF165b inhibitory splice variant vascular endothelial growth factor` (<=2010): 8 hits screened; kept 12124351, 15520188; 14644752 (podocyte expression/siRNA only) not used.
- `VEGF121b anti-angiogenic isoform`: 5 hits; kept 19707198.
- `VEGFxxxb cautionary tale`: 1 hit (22567098, used only as caveat in notes).
- Targeted title/author searches: Park/Keller/Ferrara 1993 (8167412 kept), Poltorak VEGF145 1997 (9054410 kept), VEGF111 genotoxic (18086921 kept), Soker NRP1 1998 (9529250 kept).
- Broad query `(VEGF145 OR VEGF111 OR VEGF189 OR VEGF206 OR VEGF121) AND isoform AND (mitogenic OR extracellular matrix OR receptor binding) 1990-2008`: 123 hits, first 30 titles screened, no additional primary papers needed.
- VEGF-B: `Olofsson vascular endothelial growth factor B isoforms 1996` -> 8702615 (biochemistry/expression only, not used); Makinen 1999 NRP1 (10409677 kept); Olofsson 1998 VEGFR-1 (9751730 kept).
- PlGF: Migdal 1998 (9712843 kept); `PlGF-1 PlGF-2 heparin-binding...` -> 14568677 (PlGF-4, expression only -> excluded).

### HGF
- UniProt P14210 isoforms + VAR_SEQ evidence (cites 1720571, 8662798, 1824873, 1280830).
- `HGF NK2 competitive antagonist alternative transcript` -> 2 hits (8662798 kept; 10777703 not relevant). Citation lookup Chan 1991 Science -> 1720571 kept; Hartmann 1992 PNAS -> 1280830 kept.
- `hepatocyte growth factor variant deletion of five amino acids first kringle biological activity` -> 4 hits; kept 8179615; 7981617 is a review (not cited).

### IL4
- `IL-4 delta 2 alternative splice variant interleukin-4 inhibits` -> 2 hits, kept 8543791; `IL-4delta2 antagonistic effects monocytes B cells` -> 9973539 kept.

### IL15 / FGF2 / IL1RN / IL33 / TSLP
- IL15: `secretable and nonsecretable interleukin 15 isoforms...` -> 9405632 kept; `IL-15 isoforms leader peptide secretion Onu 1997` -> 8977197 (both isoforms poorly secreted; cited in notes only).
- FGF2: citation lookups Bugler 1991 (1986249 kept), Florkiewicz 1989 (2726761, not needed); `high molecular weight forms bFGF intracellular signaling...` -> 7698988 kept. Note: FGF2 HMW/LMW are alternative-initiation isoforms.
- IL1RN: 1827201 (Haskill 1991), citation lookups Muzio 1995 (7629520), Malyak 1998 (9712072) kept. A generic query returned 3001 hits (unusable, discarded).
- IL33: `IL-33 splice variant constitutively active OR alternative splicing interleukin-33 asthma exon` -> 3 hits; kept 21454686, 27432971; 28273074 not used.
- TSLP: `short form TSLP sfTSLP...` 4 hits screened (none primary on function); `short form of TSLP constitutively translated keratinocytes antimicrobial` -> 24850429 kept; `Fornasa TSLP isoforms bowel skin` -> 26014813 kept.

### KITLG / CSF1 / TNFSF13B / TNFSF13 (TWE-PRIL) / FLT3LG
- KITLG: `membrane-bound Steel factor more persistent tyrosine kinase activation...` -> 2 hits; kept 7530502 (8630383 is antibody mimicry, not used).
- CSF1: `direct stimulation ... plasma membrane-bound precursor` -> 2145044 kept.
- BAFF: 12867412 and 15972664 kept; Delta4BAFF (Q9Y275-3): UniProt cites only a review (22749832) -> no primary paper found, dropped.
- TWE-PRIL: 12411489 kept.
- FLT3LG: `soluble and membrane-bound isoforms flt3 ligand alternative splicing` (<=2005) -> 7824267 kept (mouse); human soluble isoform P49771-2 not functionally tested in a paper found -> not included.

### CXCL12
- `CXCL12gamma` (26 hits, all titles screened) -> kept 17507482 (all six variants tested), 18648536.

### FGF8
- Title searches -> 8582274 (MacArthur 1995), 16384934 (Olsen 2006) kept.

### NRG1
- Type III: 11042203 (Wang 2000), 16129398 (Taveggia 2005) kept. alpha/beta: 8702572, 7509448 kept.
- Wen 1994 (7509448) also reports that non-TM (juxtamembrane variant 3) pro-NDFs are not secreted, but the isoform could not be pinned to alpha3 vs beta3 from the abstract -> not entered as a separate row.

### GH1 / CSF3 / EDA
- GH1 20K: `"20K-hGH" receptor` -> 19 hits, 15 titles screened; kept 9406855, 9440818. A broader natural-language query returned 0 hits.
- GH1 17.5K: `17.5 kDa growth hormone isoform exon 3 skipping dominant negative ...` -> 5 hits; kept 12720086 (18006625 = RNAi rescue, not needed); `del32-71 growth hormone suppresses secretion` -> 10698162 kept.
- CSF3: UniProt-cited 2423327 (Nagata 1986) checked and kept.
- EDA: `two-amino acid molecular switch epithelial morphogen ...` -> 11039935 kept.

### ANGPT1 / ANGPT2
- `alternatively spliced human angiopoietin-2 Ang2443` -> 10766762 kept; `angiopoietin-1 isoforms ANG-1 0.9 ANG-1 1.3` -> 10706866 kept (two queries with "splice variants ... Tie2" returned 0).

### CCL27 / CCL23 / CLEC2D / LIF / TNFSF14
- `PESKY ESkine CCL27 ...` -> 3 hits; kept 10559234, 12133963.
- `CKbeta8 CKbeta8-1 ...` -> 9558365 kept.
- CLEC2D: UniProt-cited 20843815 kept.
- LIF: `"LIF-T" leukaemia inhibitory factor` -> 5 hits; kept 10202003 (11474186 porcine gene structure, used in notes only). LIF-M: 2119255 kept. NOTE: a citation lookup for a remembered LIF-T paper (Mol Biol Cell 2000) returned an unrelated article (11071922, fission yeast Int6) -> rejected; this is why only abstract-verified PMIDs are used.
- TNFSF14: UniProt-cited 11673523 kept (localisation only -> medium).

### CD274 / CD86 / RAET1E / CD200 / GDNF
- `secreted PD-L1 splice variant covalently dimerizes immunosuppression` -> 30564891 kept.
- `Jeannin soluble CD86 costimulatory Immunity 2000` -> 11021528 kept.
- `RAET1E2 soluble isoform inhibits NKG2D-mediated NK cytotoxicity` -> 2 hits; kept 17470428 (19436053 is about full-length ULBP4/TCRgd).
- `CD200 splice variant CD200tr antagonist CD200R` -> 18946351 kept (mouse).
- GDNF: UniProt-cited 21994944 checked (SorLA paper, not isoform-specific -> not used); `GDNF splice isoforms alpha-pro beta-pro secretion neurite` -> 20739562 kept.

## Families checked with nothing usable (or dropped)
- HLA-G: `"HLA-G5" AND (NK OR ILT2 OR LILRB1 OR KIR2DL4) AND soluble` (<=2010, 31 hits, 15 screened) and `HLA-G5 allograft acceptance ...` -> only reviews / non-isoform-specific papers (17825579, 17689555, 17804694, 15001239, 21079885 checked). HLA-G5 dropped. HLA-G2/-G3/-G4 (11290782) surface isoforms protect from NK/CTL lysis, but the effect may be indirect via HLA-E loading by the shared leader peptide -> not entered.
- TNFSF15 (VEGI-174/192/251): 11923219 checked; isoform naming conflicts with current UniProt (VEGI-251 = canonical TL1A), function attributed to "secretion" of the canonical form -> not entered.
- TNFSF13B Delta4BAFF: UniProt evidence is a review (22749832) -> dropped.
- FLT3LG human soluble isoform (P49771-2): no isoform-specific functional paper found -> not entered (mouse intron-retention isoform entered instead).
- PlGF-4 (P49763-4): expression only (14568677) -> excluded.
- NRG1 non-TM juxtamembrane variant 3 (alpha3/beta3): Wen 1994 (7509448) indicates non-TM pro-NDFs are not secreted, but the abstract does not identify which isoform -> not entered.
- TNFSF10 splice isoforms: screened but not entered in this set.
- Not searched in depth for lack of time / low prior: BDNF, APP, PDGFA/B, FST288/315, NRXN1 SS4, TENM, AGRN z-exons, FN1 EDA/EDB, LAMA/COL, MDK, IL2delta2, IL7delta5, IL37 isoforms, WNT5A-L/S, CALCA (calcitonin/CGRP), TAC1, SPP1, CX3CL1, TNF, EFN/SEMA. These are good candidates for a second pass.

## Conventions / caveats
- Positive controls: 26 `competent` rows (several where UniProt canonical differs from the paper's reference isoform; noted per row).
- Secretion/localisation assays of an expressed isoform (trap rows: IL15-SSP, FGF2 HMW, PESKY, LIF-T, LIGHT deltaTM) are recorded as `signalling_assay` (functional cell assay) because the spec has no localisation token; the notes say so.
- Alternative-initiation (not splicing) isoforms are included but flagged: FGF2 HMW/LMW, icIL-1Ra type 3. They share an mRNA with other isoforms, so transcript-level mapping is impossible; consider excluding them when scoring transcript-based rules.
- Mouse rows (Flt3l, Nrg1, Ccl27a, Lif, Cd200) use the mouse symbols; human orthologues are FLT3LG, NRG1, CCL27, LIF, CD200 in cellchat_roles.tsv.
- CD274 and CD86/CLEC2D/RAET1E are ligands in CellChat; CD274 is ligand;receptor and may also be curated by the receptor curator (dedupe on uniprot_isoform).
- Ambiguous classes are flagged in notes (HGF NK1/NK2 partial agonists; VEGF121b partial agonist; RAET1E2 antagonist vs secreted_only; FGF8a competent vs loss_of_function; ANGPT2-443 mirrors canonical Ang2 antagonism).

## Counts
- Rows kept: 56 (competent 26, ligand_antagonist 10, trap_intracellular 11, membrane_only 5, secreted_only 2, loss_of_function 2).
- Unique primary PMIDs cited in `pmids`: 61; additional PMIDs cited only in notes: 22567098, 8977197, 11474186, 1280830 (all fetched and checked).
- Abstracts fetched and screened in total: ~95.

## Attribution
Literature metadata retrieved from PubMed (NCBI) via the PubMed MCP tools; isoform data from UniProtKB REST. DOIs are resolvable from each PMID (https://pubmed.ncbi.nlm.nih.gov/<PMID>/).
