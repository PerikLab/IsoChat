# Curated binding residues (exceptions to the domain fallback)

`binding_sites_curated.tsv`: for CellChatDB genes **without a PDB interface** whose reference protein carries an
optional domain (present in the canonical, absent in the main isoforms), the binding residues known from experiments.
They enter M2 as an `interface` element (source `curated`), so binding is decided by these residues (kept >= the
`interface_kept` threshold) instead of by all reference domains. The mouse ortholog takes them through the same
alignment as PDB interfaces.

Columns: `gene` (human symbol), `uniprot` (canonical accession; positions refer to its sequence), `partners`
(CellChatDB partner symbols the residues were shown for), `positions` (`P296,G297,P327` = residue + position, checked
against the canonical sequence; or ranges `109-149`), `evidence`, `pmids`, `note`.

Entries are added only with the primary paper (PMID) that maps the binding residues / region. AI-assisted retrieval;
every entry is checked by the authors before submission (disclosed in Methods).
