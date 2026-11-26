"""
python -m isochat <command>   (run from the IsoChat/ tool folder, or with it on PYTHONPATH)

  download        --refs Human_GRCh38_e113 Mouse_GRCm39_e115 [--kinds cdna ncrna pep gtf dna]
                  (any Ensembl release by name, e.g. Human_GRCh38_e113; DB-only releases need --kinds pep gtf)
  prepare         --ref Human_GRCh38_e113 [--decoys] [--annotation-only]
  annotate        --species homo_sapiens [--refs ...] [--max-minutes 120] [--no-scan] [--no-uniprot]
  build-db        --species homo_sapiens [--refs ...]     (one table over all releases + release bits)
  detect          --features features.txt [--species homo_sapiens]
  detect-release  --ids ids.txt --gtf a.gtf.gz b.gtf.gz
  diff            --a Mouse_GRCm39_e115 --b Mouse_GRCm39_e116
"""
import argparse
import json

from .annotate import annotate_proteins
from .db import build_db, release_diff
from .detect import detect_reference
from .refs import detect_release, download_reference, load_config, prepare_reference


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m isochat", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=None)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("download")
    d.add_argument("--refs", nargs="+", required=True)
    d.add_argument("--kinds", nargs="+", default=["cdna", "ncrna", "pep", "gtf"])
    d.add_argument("--no-verify", action="store_true")
    p = sub.add_parser("prepare")
    p.add_argument("--ref", required=True)
    p.add_argument("--decoys", action="store_true")
    p.add_argument("--annotation-only", action="store_true", help="GTF + pep only (no transcriptome)")
    for name in ("annotate", "build-db"):
        x = sub.add_parser(name)
        x.add_argument("--species", required=True, choices=["homo_sapiens", "mus_musculus"])
        x.add_argument("--refs", nargs="*", default=None)
        if name == "annotate":
            x.add_argument("--max-minutes", type=float, default=None)
            x.add_argument("--no-scan", action="store_true")
            x.add_argument("--no-uniprot", action="store_true")
    t = sub.add_parser("detect")
    t.add_argument("--features", required=True, help="text file, one feature ID or name per line")
    t.add_argument("--species", default=None)
    r = sub.add_parser("detect-release")
    r.add_argument("--ids", required=True, help="text file, one versioned transcript ID per line")
    r.add_argument("--gtf", nargs="+", required=True)
    f = sub.add_parser("diff")
    f.add_argument("--a", required=True)
    f.add_argument("--b", required=True)
    a = ap.parse_args()
    cfg = load_config(a.config)
    if a.cmd == "download":
        for ref in a.refs:
            download_reference(ref, a.kinds, cfg, verify_checksums=not a.no_verify)
    elif a.cmd == "prepare":
        prepare_reference(a.ref, cfg, decoys=a.decoys, transcriptome=not a.annotation_only)
    elif a.cmd == "annotate":
        st = annotate_proteins(a.species, a.refs, cfg, max_minutes=a.max_minutes, scan_misses=not a.no_scan,
                      uniprot=not a.no_uniprot)
        print(json.dumps(st, indent=2, default=str))
    elif a.cmd == "build-db":
        build_db(a.species, a.refs, cfg)
    elif a.cmd == "detect":
        feats = [l.strip() for l in open(a.features) if l.strip()]
        print(detect_reference(feats, cfg, a.species).head(10).to_string(index=False))
    elif a.cmd == "diff":
        print(json.dumps(release_diff(a.a, a.b, cfg), indent=2))
    else:
        ids = [l.strip() for l in open(a.ids) if l.strip()]
        print(detect_release(ids, a.gtf).to_string(index=False))


if __name__ == "__main__":
    main()
