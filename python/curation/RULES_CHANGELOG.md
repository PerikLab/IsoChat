# IsoChat rules — changelog (goes to the Supplement)

Every change to the rules, thresholds, curated exceptions or evaluation is listed with **what informed it**, so a reader
can tell a priori work from fitting:

| tag | meaning |
|---|---|
| `dev` | found on the development (calibration) set |
| `external` | a new external resource or predictor added a priori, the same way for every gene |
| `uniprot-test` | found through the UniProt isoform-location test (that test is then partly used) |
| `post-hoc HO1` | informed by the first held-out set (scored once with v1.0); its HO1 score is post hoc |
| `eval` | evaluation only (mapping, scope); no class changes |

Released versions are archived in `IsoChat/releases/<version>/` (M3, M4, validations, config, gold and held-out files);
class transitions between versions: `isochat.versions.class_transitions(old, new)`.

## v1.0 — frozen 2026-11-13

| change | tag | note |
|---|---|---|
| C1 partial binding interface (0.25) | dev | PRLR deltaS1, IL3RA SP2, FGFR3-deltaTM |
| C2 partial TM helix needs a same-length segment | dev | CRH-R1d |
| C3 homologous exon (0.5) | dev | CLEC2D |
| C4 enzyme cofactors by catalytic core | dev | PORCN (mouse binding queue) |
| C5 cofactor partners = ligand + receptor subunits | dev | LTBP1, IL1RN |
| C6 Ensembl reference fallback for genes without reviewed UniProt | dev | H2-Bl |
| C8 LoF translations read to the first stop | dev | Cd1d2, H2-T10 |
| C9 receptor trap (intact except SP / anchor) | dev | authors' trap definition |
| fix U: UniProt entry by primary gene name | dev (bug) | NRP2 read as NELL2, 19 genes |
| spec: decoy must bind the ligand; trap definition | dev | miss review rounds 3–4 |
| 9 gold relabels (B1–B9) + MOR-1K | dev | new primary evidence per row |
| curated binding residues (BSG, CD74, NPNT, TNC, TNFRSF12A, FREM1, TULP1, FAS, CLEC2D); isoform location H2-Bl | dev | |
| UniProt location test leaves out small-molecule-ligand genes | eval, uniprot-test | GLS, SLC18A1 |
| C10 isoform-level GPI anchors from NetGPI 1.1 | uniprot-test | Ncam2-2 |

Held-out HO1 (scored once): class 0.69, weight 0.72 (n = 39). `releases/v1.0/HELDOUT_REPORT.md`.

## After the v1.0 freeze

| date | change | tag | note |
|---|---|---|---|
| 2026-11-13 | gold rows may name an Ensembl transcript (`ensembl_transcript`) when no UniProt isoform matches; mapped through the DB transcript table | eval | raises the share of curated rows that can be scored; no class changes |
| 2026-11-19 | C11: reference signal peptide (with its initiator Met) kept in frame after an N-terminal extension counts as kept (models annotated from an upstream / CUG start; PMIDs 11731620, 11563986) | known-case review | VEGFA MANE Select and Vegfa canonical were trap_intracellular; also THPO, BDNF-208, C1QL2/4, SEMA5B, Ccl25, Ngf |
| 2026-11-19 | C12: extracellular domains of multi-pass receptors are binding modules (the partner interface decides when known), not 7TM core; GPS / GAIN stay core | known-case review | CD97 (ADGRE5) EGF(1,2,5) / EGF(1,2,3,5) bind CD55 (interface 18/18 kept) but were no_signal; also class B GPCRs, RXFP1/2, GRIK4, GABRG2, ADGRL2/3 (mouse Adgrl3 canonical) |
| 2026-11-19 | curated binding region CD22 (Ig domains 1-2 + R120; PMID 7535343) | known-case review | CD22alpha (domains 3-4 skipped) and the domain-4-less form were no_signal through the all-domains fallback |
| 2026-11-19 | `noncoding_peptide_genes` (MT-RNR2 / humanin): transcripts unresolved (weight 1) instead of non_coding | known-case review | the CellChatDB ligand MT-RNR2 (ANNEXIN pathway) was always weight 0 |
| 2026-11-19 | effect (offline rebuild, all releases): human 122 transcript records / 59 proteins / 25 genes, mouse 42 / 21 / 12, all towards competent (+ MT-RNR2 unresolved); gold standard development and held-out agreement unchanged (human 78/86, 33/38; mouse 19/22, 11/12) | eval | |
| 2026-11-23 | curated binding region IL16 (mature IL-16 = C-terminal 121 residues, 1212-1332 of Q14005; PMIDs 9422780, 9144227) | known-case review | the lymphocyte pro-IL-16 (IL16-203, 631 aa) was no_signal because the 1332-aa neuronal canonical carries four PDZ domains |
| 2026-11-23 | effect of all 2026-11-19/23 changes (offline rebuild, all releases): human 124 transcript records / 60 proteins / 26 genes, mouse 45 / 22 / 13, all towards competent (MT-RNR2 unresolved); gold standard development and held-out agreement unchanged | eval | |

## v1.1 — in development

Development set = v1.0 development set + HO1 (seen, so it becomes calibration). New held-out HO2: new genes only,
≥ 100 scored rows per species if the literature allows, classes balanced, curated blind.

| planned change | tag |
|---|---|
| UniProt mutagenesis features ("loss of binding") as binding residues | external |
| DIGGER (exon-level interaction interfaces) and 3did (domain–domain templates): the binding domain instead of all domains | external |
| DeepLoc 2.1 protein-level localisation as a second opinion (secreted / membrane / intracellular) | external |
| ELM motifs (Box1, ITAM, ITIM ...) for signalling modules; APPRIS functional residues | external |
| AlphaFold2 complexes of the human interactome (Burke et al. 2023, Nat Struct Mol Biol 30:216; high-confidence models only) for pairs without a PDB interface | external |
| transporters of non-protein ligands need their multi-pass core; in-frame insertions / small deletions at domain borders; partial ligand-binding-domain loss | post-hoc HO1 |
