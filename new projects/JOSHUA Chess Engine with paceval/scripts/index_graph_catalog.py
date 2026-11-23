#!/usr/bin/env python3
"""Add stable input-formula hashes and execution tags to an SDK graph catalog."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("catalog", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.catalog.open(newline="") as raw, args.output.open("w", newline="") as out:
        rows = csv.DictReader(raw)
        columns = [*rows.fieldnames, "graph_points_status", "variables_formula_sha256"]
        writer = csv.DictWriter(out, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            identity = (row["variables"] + "\n" + row["paceval_expression"]).encode("utf-8")
            writer.writerow({
                **row,
                "graph_points_status": "EXECUTED" if int(row["evaluated_points"]) else "REGISTERED_ONLY",
                "variables_formula_sha256": sha256(identity).hexdigest(),
            })


if __name__ == "__main__":
    main()
