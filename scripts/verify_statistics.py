#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Recompute the aggregate statistics from both archives with Python 3.8+."""

import csv
import gzip
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "statistics/cc10-statistics.csv"
MARCH = "cc10plus_roots_snapshot_2026-03-19.csv.gz"
PRIMES = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43)
BANDS = [
    (0, 79),
    (80, 84),
    (85, 86),
    (87, 87),
    (88, 88),
    (89, 89),
    (90, 90),
    (91, 99),
    (100, 999),
]


def positions(q, sign):
    # Term j+1 is a multiple of q exactly when C = sign / 2^j modulo q.
    table = [0] * q
    for j in range(q - 1):
        residue = sign * pow(2, -j, q) % q
        if table[residue]:
            raise ValueError(f"2 has a short period modulo {q}")
        table[residue] = j + 1
    return table


class Group:
    def __init__(self, kind, length):
        self.kind = kind
        self.length = length
        self.sign = {1: 1, 2: -1}[kind]
        self.lookups = {q: positions(q, self.sign) for q in (13, 19)}
        self.count = 0
        self.bits = Counter()
        self.digits = Counter()
        self.twos = Counter()
        self.days = Counter()
        self.immune = Counter()
        self.first = {q: Counter() for q in self.lookups}
        self.suffixes = 0

    def add(self, p, digits, day=None):
        c = p + self.sign
        self.count += 1
        self.bits[p.bit_length()] += 1
        self.digits[digits] += 1
        self.twos[(c & -c).bit_length() - 1] += 1
        if day:
            self.days[day] += 1
        for q in PRIMES:
            if c % q == 0:
                self.immune[q] += 1
        for q, table in self.lookups.items():
            self.first[q][table[c % q]] += 1

    def row(self, groups, december, days):
        r = dict(
            dataset="2026-12-maximal" if december else "2026-03-19-starts",
            kind=self.kind,
            length=self.length,
            count=self.count,
        )
        r["at_least_this_length"] = sum(
            g.count
            for g in groups.values()
            if g.kind == self.kind and g.length >= self.length
        )
        for label, h in (
            ("bits", self.bits),
            ("digits", self.digits),
            ("twos", self.twos),
        ):
            r[label + "_min"] = min(h)
            r[label + "_median"] = median(h)
            r[label + "_max"] = max(h)
            r[label + "_mean"] = round(sum(i * n for i, n in h.items()) / self.count, 8)
        for lo, hi in BANDS:
            r[f"bits_{lo}_{hi}"] = sum(n for i, n in self.bits.items() if lo <= i <= hi)
        for i in range(1, 25):
            r[f"twos_{i}"] = self.twos[i]
        r["twos_25plus"] = sum(n for i, n in self.twos.items() if i >= 25)
        for q in PRIMES:
            r[f"divisible_{q}"] = self.immune[q]
        for q, h in self.first.items():
            if h[0] != self.immune[q] or any(0 < j <= self.length for j in h):
                raise ValueError(f"Unexpected multiple of {q} at CC{self.length}")
            for j in range(11, q):
                r[f"first_{q}_term_{j}"] = h[j]
        for day in days:
            r["day_" + day] = self.days[day.encode()] if december else ""
        r["listed_suffixes"] = "" if december else self.suffixes
        return {key: str(value) for key, value in r.items()}


def median(h):
    total = sum(h.values())

    def ranked(index):
        for i, n in sorted(h.items()):
            if index < n:
                return i
            index -= n
        raise ValueError("Empty group")

    return (ranked((total - 1) // 2) + ranked(total // 2)) / 2


def december(manifest):
    groups = {}
    for name in manifest["files"]:
        if name != "CC-2026-12.csv" and not name.endswith(".csv.gz"):
            continue
        print("Reading", name, flush=True)
        opener = gzip.open if name.endswith(".gz") else open
        with opener(DATA / "2026-12" / name, "rb") as f:
            if f.readline().strip() != b"kind,length,starting_prime,digits,found_utc":
                raise ValueError("Unexpected header")
            for line in f:
                k, length, p, digits, day = line.rstrip().split(b",")
                key = (k, length)
                if key not in groups:
                    groups[key] = Group(int(k), int(length))
                groups[key].add(int(p), len(p), day)
    return groups


def march():
    roots = {}
    groups = {}
    print("Reading", MARCH, flush=True)
    with gzip.open(DATA / MARCH, "rt", encoding="ascii") as f:
        for r in csv.DictReader(f):
            p = int(r["root_hex"], 16)
            length = int(r["cc"])
            roots[p] = length
            if length not in groups:
                groups[length] = Group(1, length)
            groups[length].add(p, len(str(p)))
    families = Counter()
    for p, length in roots.items():
        families[(p + 1) << length] += 1
        predecessor = (p - 1) // 2
        if predecessor in roots:
            if roots[predecessor] != length + 1:
                raise ValueError("Inconsistent March suffix")
            groups[length].suffixes += 1
    if Counter(families.values()) != {1: 1547621, 2: 1444, 3: 252, 4: 46, 5: 8}:
        raise ValueError("March endpoint counts changed")
    return groups


def main():
    manifest = json.loads((ROOT / "manifest/december-2026.json").read_text())
    days = sorted(manifest["counts_by_day"])
    computed = {}
    for recent, groups in ((True, december(manifest)), (False, march())):
        for g in groups.values():
            row = g.row(groups, recent, days)
            computed[row["dataset"], str(g.kind), str(g.length)] = row
    with OUT.open(encoding="ascii", newline="") as stream:
        reader = csv.DictReader(stream)
        if len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError("Duplicate column")
        for r in reader:
            expected = computed.pop((r["dataset"], r["kind"], r["length"]), None)
            if r != expected:
                raise ValueError(f"Statistics mismatch at CSV line {reader.line_num}")
    if computed:
        raise ValueError("Missing groups in the aggregate CSV")
    print(
        "Verified 22 December groups, 9 March groups and the March endpoint distribution."
    )


if __name__ == "__main__":
    main()
