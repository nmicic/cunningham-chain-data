#!/usr/bin/env python3
# Copyright (c) 2026 Nenad Mićić
# SPDX-License-Identifier: Apache-2.0
"""Compare the published 12 and 19 March 2026 CSVs by integer root."""

import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import subprocess
import sys
import zlib

from verify_snapshot import ROOT, verify_file

MARCH12 = {
    "compressed_bytes": 12096745,
    "sha256": "fad0710c143d3bce278a3e55914057e988afd9a22e17efcfe18c4474001bfae4",
}


def rows(path):
    # The two checksum-pinned CSVs contain four unquoted fields per row.
    with gzip.open(path, "rb") as stream:
        if next(stream, b"").strip() != b"cc,root_hex,digits,bits":
            raise ValueError(f"{path}: unexpected CSV header")
        for line in stream:
            cc, text, digits, bits = line.split(b",")
            root = int(text, 16)  # March 12 uses both prefixed and bare hex.
            if root.bit_length() != int(bits):
                raise ValueError(f"Incorrect bit count for {root}")
            yield root, int(cc), int(digits)


def compare(old, new):
    remaining = {}
    undercounts = repeated = 0
    for root, length, digits in rows(old):
        if root in remaining:
            if remaining[root] != length:
                raise ValueError(f"Conflicting lengths for {root}")
            repeated += 1
        remaining[root] = length
        undercounts += digits < len(str(root))
    print(f"March 12: {len(remaining):,} distinct roots, duplicate rows: {repeated:,}")
    print(f"March 12: {undercounts:,} rows understate decimal digits")
    shared = new_only = changed = 0
    for root, length, _ in rows(new):
        previous = remaining.pop(root, None)
        if previous is None:
            new_only += 1
        else:
            shared += 1
            changed += previous != length
    print(f"Shared: {shared:,} roots, {changed:,} changed lengths")
    print(f"March 12 only: {len(remaining):,} roots")
    print(f"March 19 only: {new_only:,} roots")
    return remaining


def classify(remaining):
    # Check every reported term and the next term for each recurrence.
    # GP receives only integers parsed above. Disable local startup scripts.
    program = """fits(p,n,d)={for(j=1,n,if(!isprime(p),return(0));p=2*p+d);return(!isprime(p))};
"""
    program += "".join(
        f'print(fits({p},{n},1)," ",fits({p},{n},-1))\n'
        for p, n in remaining.items()
    )
    result = subprocess.run(
        ["gp", "-fq"], input=program, text=True, capture_output=True, timeout=300
    )
    answers = result.stdout.splitlines()
    if result.returncode or result.stderr.strip() or len(answers) != len(remaining):
        raise ValueError(f"Unexpected GP response: {result.stderr[:300]}")
    kinds = {"1 0": "first", "0 1": "second"}
    counts = Counter()
    for root, answer in zip(remaining, answers):
        if answer not in kinds:
            raise ValueError(f"Ambiguous result for {root}: {answer!r}")
        counts[kinds[answer], root.bit_length() < 64] += 1
    for kind in ("first", "second"):
        small, large = counts[kind, True], counts[kind, False]
        print(f"March 12 only, {kind} kind: {small+large:,} ({small:,} below 64 bits)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("march12", type=Path, help="original March 12 .csv.gz")
    parser.add_argument("--prove", action="store_true",
                        help="use PARI/GP to classify March 12 roots absent on March 19")
    args = parser.parse_args()
    archive = json.loads((ROOT / "manifest/dataset_manifest.json").read_text(
        encoding="utf-8"))["archive"]
    new = ROOT / archive["path"]
    verify_file(args.march12, MARCH12)
    verify_file(new, archive)
    remaining = compare(args.march12, new)
    if args.prove:
        classify(remaining)


if __name__ == "__main__":
    try:
        main()
    except (OSError, EOFError, ValueError, zlib.error, subprocess.TimeoutExpired) as error:
        sys.exit(f"Comparison failed: {error}")
