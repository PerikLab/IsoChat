# Literature curation batches (secretion / membrane modes)

Paused until the MVP DB is built (classes come from the databases; this table is the exception list + validation).
When resumed: 1-3 genes per agent run, so a rate limit never loses work.

Spec: `SECRETION_MODES_SPEC.md`; candidates: `secretion_candidates_human.tsv`.
appended to `secretion_modes_curated_ligands.tsv` (L*) or `secretion_modes_curated_receptors.tsv` (R*). Re-running a
batch skips genes already in the file, so an interrupted batch simply continues.

| batch | genes | status |
|---|---|---|
| L1 TNF superfamily | CD70, LTB, TNFSF18, TNFSF4, TNFSF8, TNFSF9, CD40LG, EDA, FASLG, LTA, TNF, TNFSF10, TNFSF11, TNFSF12, TNFSF13, TNFSF13B, TNFSF14, TNFSF15 | done (audited 2026-11-04: all PMIDs verified; isoform accessions added) |
| L2 EGF/NRG, hedgehog, peptides | AREG, EGF, BTC, EPGN, EREG, HBEGF, TGFA, NRG1, NRG2, NRG3, NRG4, SHH, IHH, DHH, NPPA, NPPB, GRP, NMB, PTH2, HCRT | done 2026-11-04 (peptides NPPA/GRP/NMB/PTH2/HCRT -> secreted; hedgehogs membrane_and_soluble) |
| L3 IL-1 family, FGF, other leaderless | IL1A, IL1B, IL18, IL33, IL36A, IL36B, IL36G, IL37, IL1F10, IL16, FGF1, FGF2, FGF9, FGF16, FGF20, LGALS9, PPIA, NAMPT, BAG6, CTF1, CNTF, VEGFA, MT-RNR2, TUB, TULP1, TULP2, CCL3L3 | done 2026-11-04 (VEGFA, FGF20 -> secreted; IL16, CNTF, MT-RNR2, TUB, TULP1, IL36A, NAMPT -> secreted_unconventional; TULP2 -> intracellular) |
| L4 contact ligands with soluble / GPI forms | KITLG, CSF1, FLT3LG, CX3CL1, CXCL16, CD274, PDCD1LG2, HLA-E, HLA-G, RAET1E, RAET1G, ULBP2, CD160, CD48, CD55, EFNA1, EFNA4, GPC4, NCAM1, SIGLEC1, CD209, CD8A, CD6, FCER2 | done 2026-11-04 except CD209 |
| L5 adhesion + misc | SLITRK1, SLITRK2, SLITRK3, SLITRK4, SLITRK5, SLITRK6, FLRT1, FLRT3, JAM3, NECTIN1, PCDHA1, PCDHA6, PCDHA10, PVR, SDC1, VCAM1, CEACAM1, PTPRS, BTLA, PSAP, ANGPTL3, ANXA1, APP, C4A, CTSG, GDF5, PDGFC, THBS2, THBS3 | todo |
| R1 cytokine receptors | IL1R1, IL1R2, IL1RAP, IL1RL1, IL17RA, IL17RB, IL17RE, IL6R, IL6ST, IL11RA, LIFR, IL7R, IL9R, IL4R, IL15RA, CRLF2, CSF2RA, CSF3R, EPOR, GHR, PRLR, LEPR, IFNAR2 | done 2026-11-04 (15 membrane -> membrane_and_soluble) |
| R2 receptor tyrosine kinases + co-receptors | EGFR, ERBB3, FGFR2, FGFR3, FGFR4, FLT1, FLT4, KDR, MET, TEK, EPHA3, EPHB6, NRP1, NRP2, TGFBR2 | done 2026-11-04 (12 membrane -> membrane_and_soluble; EPHA3, EPHB6, TGFBR2 stay membrane, soluble route transcript-level only) |
| R3 TNFRSF + immune receptors | CD40, FAS, TNFRSF1A, TNFRSF1B, TNFRSF11B, TNFRSF18, TNFRSF25, ICOS, CD8B, CD200R1, LILRB1, PILRA, TREM2, CD74, CD177, PLAUR | done 2026-11-04 (9 -> membrane_and_soluble; CD177, PLAUR kept membrane_gpi with their soluble forms in soluble_origin / soluble_function) |
| R4 adhesion + other receptors | ADGRB1, ADGRB2, ADGRE5, ADGRG1, ALCAM, AMN, CD44, CD99L2, CFC1, DAG1, DSCAM, ENPP1, GABBR1, GFRA4, GLYCAM1, HHIP, KL, LRP8, NECTIN4, NRCAM, PLXNB1, PTPRZ1, SDC4, SORL1 | done 2026-11-04 |

## Round 2 (2026-11-04): genes the database rules leave open

After UniProt, human orthologs (mouse) and PANTHER paralog consensus (mouse): 40 human genes + 9 mouse-only genes
(`secretion_candidates_round2.tsv`); mouse genes that share a human symbol take the human curation. 3 genes per run.

| batch | genes | status |
|---|---|---|
| R2-1 | SLITRK1, SLITRK2, SLITRK3 | done 2026-11-04 (all membrane; SLITRK1 shed by ADAM17, function untested) |
| R2-2 | SLITRK4, SLITRK5, SLITRK6 | todo |
| R2-3 | PCDHA1, PCDHA6, PCDHA10 | todo |
| R2-4 | FLRT1, FLRT3, JAM3 | todo |
| R2-5 | NECTIN1, PVR, CEACAM1 | todo |
| R2-6 | SDC1, CD209, VCAM1 | todo |
| R2-7 | ANXA1, APP, C4A | todo |
| R2-8 | CTSG, GDF5, PDGFC | todo |
| R2-9 | ANGPTL3, PSAP, GAL | todo |
| R2-10 | CNTFR, DSG2, EPHB2 | done 2026-11-04 (CNTFR membrane_gpi, soluble agonist; DSG2, EPHB2 membrane_and_soluble) |
| R2-11 | SELP, SEMA4D, BTLA | todo |
| R2-12 | MIF, NR3C1, CDH1 | todo |
| R2-13 | PTPRS, THBS2, THBS3 | todo |
| R2-14 | DMP1, Ighm, Psg20 | todo |
| R2-15 | Sirpb1a, Sirpb1b, Sirpb1c | todo |
| R2-16 | Cd209c, H2-T-ps, Ncr3-ps, Gm10499 | todo |
