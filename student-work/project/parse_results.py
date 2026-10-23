"""Collect results/<CONFIG>__<bench>.txt into results/all_results.csv.

Usage (host or container):  python parse_results.py
"""
import csv
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")


def parse(path):
    rows, header, checksum = [], None, None
    with open(path, errors="replace") as f:
        for line in f:
            parts = line.split()
            if not parts:
                continue
            if parts[0] == "phase":
                header = parts
            elif line.startswith("CHECKSUM,"):
                checksum = line.strip().split(",", 1)[1]
            elif header and len(parts) == len(header) and \
                    all(p.isdigit() for p in parts[1:]):
                rows.append(dict(zip(header, [parts[0]] +
                                     [int(p) for p in parts[1:]])))
    return rows, checksum


def main():
    out = []
    for path in sorted(glob.glob(os.path.join(RES, "*__*.txt"))):
        cfg, bench = re.match(r"(.+)__(.+)\.txt$",
                              os.path.basename(path)).groups()
        rows, ck = parse(path)
        for r in rows:
            r.update(config=cfg, bench=bench, checksum=ck)
            out.append(r)
    if not out:
        print("no results")
        return
    cols = ["config", "bench", "phase", "cycles", "instret", "branch", "load",
            "mul", "bp_dir_ms", "bp_tgt_ms", "md_stall", "ic_miss", "dc_miss",
            "checksum"]
    with open(os.path.join(RES, "all_results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} rows -> results/all_results.csv")


if __name__ == "__main__":
    main()
