#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check the December 2026 files and recompute their tables without testing primality."""

import argparse
import csv
import gzip
import hashlib
import heapq
import json
import sys
import zlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
HEADER = "kind,length,starting_prime,digits,found_utc"
LONG = "CC-2026-12.csv"
MEDIUM = "CC-2026-12-cc12-cc15.csv.gz"
INDEX = "CC-2026-12-cc10-cc11-files.csv"
RECORDS = "CC-2026-12-records.csv"
HIGHS = "CC-2026-12-highs.csv"
COUNTS = {"CC-2026-12-counts.csv": range(20, 15, -1), "short-counts.csv": range(15, 9, -1)}
GROUPS = [(n, k) for n in range(20, 9, -1) for k in (1, 2)]
DAYS = {f"2026-12-{d}" for d in range(22, 31)}


def parts(length, kind):
    for i in range(1, 6 if length == 10 else 2):
        yield f"cc10-cc11/CC-2026-12-cc{length}-k{kind}-{i:02}.csv.gz"


def check_table(directory, files, name, header, expected):
    with (directory / name).open(encoding="ascii", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, []) != header.split(","):
            raise ValueError(f"{name}: wrong header")
        actual = list(rows)
    if len(actual) != files[name]["rows"] or actual != [list(map(str, row)) for row in expected]:
        raise ValueError(f"{name}: rows disagree with the snapshot")


def check_files(directory, files):
    shards = [(name, k, n) for n, k in GROUPS if n <= 11 for name in parts(n, k)]
    names = {LONG, MEDIUM, INDEX, HIGHS, RECORDS, *COUNTS} | {name for name, _, _ in shards}
    if set(files) != names:
        raise ValueError("unexpected file list in manifest")
    sums = "".join(f"{files[name]['sha256']}  {name}\n" for name in sorted(names))
    if (directory / "SHA256SUMS").read_text(encoding="ascii") != sums:
        raise ValueError("SHA256SUMS disagrees with the manifest")
    for name in sorted(names):
        path = directory / name
        if path.stat().st_size != files[name]["bytes"]:
            raise ValueError(f"{name}: wrong file size")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != files[name]["sha256"]:
            raise ValueError(f"{name}: SHA-256 mismatch")
    index = [(Path(name).name, k, n, files[name]["rows"], files[name]["bytes"],
              files[name]["sha256"]) for name, k, n in shards]
    check_table(directory, files, INDEX, "file,kind,length,rows,bytes,sha256", index)
    print(f"Verified sizes and SHA-256 for {len(files)} CSV files and checked the shard index.")


@dataclass
class Group:
    count: int = 0
    largest: int = 0
    smallest: int = 0
    high_day: str = ""


def read_chains(path, expected_count, allowed, groups, days):
    """Validate the unquoted decimal CSV, retaining group state across shard boundaries."""
    order = {(str(k), str(n)): (i, n, k) for i, (n, k) in enumerate(allowed)}
    previous = -1
    count = 0
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="ascii") as stream:
        if stream.readline().rstrip("\n") != HEADER:
            raise ValueError(f"{path.name}: wrong header")
        for line_num, line in enumerate(stream, 2):
            try:
                kind, length, start, digits, day = line.rstrip("\n").split(",")
                index, n, k = order[kind, length]
                p = int(start)
            except (ValueError, KeyError):
                raise ValueError(f"{path.name}:{line_num}: unexpected fields or group") from None
            if (not start.isdigit() or start.startswith("0") or digits != str(len(start))
                    or day not in DAYS or p <= 19):
                raise ValueError(f"{path.name}:{line_num}: invalid start, digits or UTC day")
            # With starts above 19, the first 10 terms force 2, 3, 5 and 11
            # to divide p ± 1. The periods for 13 and 19 are 12 and 18.
            coefficient = p + (1 if k == 1 else -1)
            if coefficient % 330 or (n >= 12 and coefficient % 13) or (n >= 18 and coefficient % 19):
                raise ValueError(f"{path.name}:{line_num}: impossible residue for this chain")
            group = groups[n, k]
            if index < previous or (group.count and p >= group.smallest):
                raise ValueError(f"{path.name}:{line_num}: duplicate or out of order")
            if not group.count:
                group.largest, group.high_day = p, day
            group.smallest = p
            group.count += 1
            days[day] += 1
            previous = index
            count += 1
            yield n, k, p
    if count != expected_count:
        raise ValueError(f"{path.name}: found {count} rows, expected {expected_count}")


def check_records(directory, files, groups, starts):
    # The historical reference starts are inputs. Recompute all comparisons
    # and derive the largest suffix directly from each longer chain.
    with (directory / RECORDS).open(encoding="ascii", newline="") as stream:
        prior = {(int(r["length"]), int(r["kind"])): int(r["previous_listed_start"])
                 for r in csv.DictReader(stream)}
    expected = []
    for (n, k), group in groups.items():
        if n < 16:
            continue
        sign = 1 if k == 1 else -1
        best = max((((p + sign) << (m - n)) - sign, m, p)
                   for m in range(n, 21) for p in starts[m, k])
        high = group.largest
        baseline = prior[n, k]
        above = sum(p > baseline for p in starts[n, k])
        expected.append((n, k, group.count, high, len(str(high)), group.high_day,
                         baseline, above, *best))
    header = ("length,kind,chains,largest_exact_start,digits,found_utc,previous_listed_start,"
              "above_previous,largest_including_suffixes,source_length,source_starting_prime")
    check_table(directory, files, RECORDS, header, expected)


def check_rows(directory, manifest):
    if manifest["format_csv"] != HEADER:
        raise ValueError("unexpected CSV format in manifest")
    files = manifest["files"]
    groups = {pair: Group() for pair in GROUPS}
    days = Counter()

    def rows(name, allowed):
        return read_chains(directory / name, files[name]["rows"], allowed, groups, days)

    def short_starts(n, k):
        for name in parts(n, k):
            for _, _, p in rows(name, [(n, k)]):
                yield p

    # Only buffer CC12 and longer. A merge of descending lists and two live
    # short-chain streams detects equal starts even across different lengths.
    starts = defaultdict(list)
    for name, lengths in ((LONG, range(16, 21)), (MEDIUM, range(12, 16))):
        for n, k, p in rows(name, [(n, k) for n, k in GROUPS if n in lengths]):
            starts[n, k].append(p)
    for k in (1, 2):
        streams = [starts[n, k] for n in range(12, 21)]
        previous = None
        for p in heapq.merge(*streams, short_starts(11, k), short_starts(10, k), reverse=True):
            if p == previous:
                raise ValueError(f"duplicate starting prime {p} for kind {k}")
            previous = p

    counts = {}
    for name, lengths in COUNTS.items():
        table = []
        for n in lengths:
            a, b = groups[n, 1].count, groups[n, 2].count
            counts[str(n)] = dict(first_kind=a, second_kind=b, total=a + b)
            table.append((n, a, b, a + b))
        check_table(directory, files, name, "length,first_kind,second_kind,total", table)
    highs = [(n, k, g.count, g.smallest.bit_length(), g.largest.bit_length(),
              g.largest, len(str(g.largest)), g.high_day) for (n, k), g in groups.items()]
    check_table(directory, files, HIGHS,
                "length,kind,chains,min_bits,max_bits,largest_exact_start,digits,found_utc", highs)
    check_records(directory, files, groups, starts)

    summary = {
        "total_chains": sum(days.values()),
        "first_kind": sum(r["first_kind"] for r in counts.values()),
        "second_kind": sum(r["second_kind"] for r in counts.values()),
        "min_bits": min(g.smallest.bit_length() for g in groups.values()),
        "max_bits": max(g.largest.bit_length() for g in groups.values()),
        "counts_by_length": counts,
        "counts_by_day": dict(days),
        "snapshot_date": max(days),
    }
    for key, value in summary.items():
        if manifest[key] != value:
            raise ValueError(f"manifest disagrees with computed {key}")
    print(f"{summary['total_chains']:,} distinct (kind, starting prime) pairs, "
          f"{summary['min_bits']}–{summary['max_bits']} bits, {min(days)} to {max(days)} UTC.")
    print("Counts, exact highs and CC16–20 record comparisons agree. Primality was not tested.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, help="another copy of data/2026-12")
    parser.add_argument("--checksums-only", action="store_true", help="skip the full row scan")
    args = parser.parse_args()
    try:
        manifest = json.loads((ROOT / "manifest/december-2026.json").read_text(encoding="utf-8"))
        directory = args.directory or ROOT / manifest["directory"]
        check_files(directory, manifest["files"])
        if not args.checksums_only:
            check_rows(directory, manifest)
    except (OSError, EOFError, ValueError, KeyError, csv.Error, zlib.error) as error:
        sys.exit(f"December verification failed: {error}")


if __name__ == "__main__":
    main()
