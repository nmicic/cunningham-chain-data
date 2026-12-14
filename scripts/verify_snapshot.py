#!/usr/bin/env python3
# Copyright (c) 2026 Nenad Mićić
# SPDX-License-Identifier: Apache-2.0
"""Verify the archived gzip and the structure of every row in the March 19 CSV."""

import argparse
import csv
import gzip
import hashlib
import json
import sys
import zlib
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HEADER = ["cc", "root_hex", "digits", "bits"]


def verify_file(path, archive):
    size = path.stat().st_size
    if size != archive["compressed_bytes"]:
        raise ValueError(f"{path} has {size} bytes, expected {archive['compressed_bytes']}")
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != archive["sha256"]:
        raise ValueError(f"{path} SHA-256 mismatch: {digest.hexdigest()}")
    print(f"{size:,} compressed bytes, SHA-256 {digest.hexdigest()}")


def verify_rows(path, manifest):
    seen = set()
    counts = Counter()
    lengths = Counter()
    cc18 = set()
    with gzip.open(path, "rt", encoding="ascii", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, None) != HEADER or manifest["format_csv"] != ",".join(HEADER):
            raise ValueError("CSV header and manifest must specify cc,root_hex,digits,bits")
        for line, row in enumerate(rows, start=2):
            if len(row) != 4:
                raise ValueError(f"line {line}: expected four fields")
            cc, hex_root, digits, bits = row
            level = "CC" + cc
            if level not in manifest["counts_by_cc"]:
                raise ValueError(f"line {line}: unexpected chain length {cc}")
            try:
                root = int(hex_root, 16)
            except ValueError:
                raise ValueError(f"line {line}: invalid hexadecimal root {hex_root}") from None
            if root < 1 or hex_root != f"0x{root:X}":
                raise ValueError(f"line {line}: expected a positive root in 0x-prefixed uppercase hex")
            if root in seen:
                raise ValueError(f"line {line}: duplicate root {hex_root}")
            seen.add(root)
            if digits != str(len(str(root))) or bits != str(root.bit_length()):
                raise ValueError(f"line {line}: incorrect digits or bits for {hex_root}")
            counts[level] += 1
            lengths[root.bit_length()] += 1
            if cc == "18":
                cc18.add(hex_root)
        if stream.buffer.tell() != manifest["archive"]["uncompressed_bytes"]:
            raise ValueError("uncompressed byte count differs from the manifest")
    if len(seen) != manifest["total_roots"] or counts != manifest["counts_by_cc"]:
        raise ValueError(f"root counts differ from the manifest: {dict(counts)}")
    limits = manifest["bit_ranges_summary"]
    if (min(lengths), max(lengths)) != (limits["min_bits"], limits["max_bits"]):
        raise ValueError("bit-length range differs from the manifest")
    if cc18 != set(manifest["cc18_roots_hex"]):
        raise ValueError(f"unexpected CC18 roots: {sorted(cc18)}")
    print(f"{len(seen):,} distinct roots, zero duplicates, {min(lengths)}–{max(lengths)} bits")
    overlap = sum((p - 1) // 2 in seen for p in seen)
    print(f"{overlap:,} roots have a predecessor in the file")
    print(", ".join(f"{key} {counts[key]:,}" for key in sorted(counts)))
    for root in sorted(cc18):
        print(f"CC18 {root} = {int(root, 16)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", nargs="?", type=Path, help="another copy of the same .csv.gz")
    args = parser.parse_args()
    try:
        manifest = json.loads((ROOT / "manifest/dataset_manifest.json").read_text(encoding="utf-8"))
        archive = manifest["archive"]
        path = args.snapshot or ROOT / archive["path"]
        verify_file(path, archive)
        verify_rows(path, manifest)
    except (OSError, EOFError, ValueError, KeyError, csv.Error, zlib.error) as error:
        sys.exit(f"Snapshot verification failed: {error}")


if __name__ == "__main__":
    main()
