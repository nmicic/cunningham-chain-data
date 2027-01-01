# Cunningham chains of primes

**Zenodo** · v2026-12-30-archive.1 · [DOI 10.5281/zenodo.25879208](https://doi.org/10.5281/zenodo.25879208) · [All versions](https://doi.org/10.5281/zenodo.25172956)

[Campaign report (PDF)](https://nmicic.github.io/cunningham-chain-data/statistics/Cunningham-chains-2026-12.pdf) · [December data](data/2026-12/) · [Campaign explorer](https://nmicic.github.io/cunningham-chain-data/visualizations/december-2026/) · [Figures and statistics](statistics/README.md) · [March snapshot](MARCH.md) · [Release notes](RELEASES.md) · [Citation](citation.md)

**Nenad Mićić** · [ORCID](https://orcid.org/0009-0005-6816-8621) · [Search software](https://github.com/nmicic/cunningham-chain-search)

| Snapshot | Coverage | Rows | Counting rule |
|---|---|---:|---|
| [30 December 2026](data/2026-12/) | Both kinds, CC10–20 | 33,292,915 | One maximal chain per kind and starting prime |
| [19 March 2026](data/cc10plus_roots_snapshot_2026-03-19.csv.gz) | First kind, CC10–18 | 1,551,489 | One row per distinct start, including some suffixes |

The first kind continues from `p` to `2p + 1`. The second continues to `2p − 1`. Length includes the starting prime. A maximal chain has a composite predecessor and a composite next term. The March archive counts 2,118 starts inside longer listed chains. Keep the two snapshots separate when comparing lengths. [Counting rules](SNAPSHOTS.md)

## December 2026

The search closed at **11:00 UTC on 30 December**. The first observations in the final data are dated 22 December. The starting primes span 54 to 148 bits. Four widths, 87–90 bits, account for 22,490,326 starts (67.55%). The 1,939 chains of length at least 16 include three CC20s and three CC19s.

| Exact length | First kind | Second kind | Both | At least this length |
|---|---:|---:|---:|---:|
| CC10 | 13,987,476 | 12,855,489 | 26,842,965 | 33,292,915 |
| CC11 | 2,713,231 | 2,499,863 | 5,213,094 | 6,449,950 |
| CC12 | 516,683 | 481,673 | 998,356 | 1,236,856 |
| CC13 | 99,986 | 93,256 | 193,242 | 238,500 |
| CC14 | 18,768 | 17,775 | 36,543 | 45,258 |
| CC15 | 3,550 | 3,226 | 6,776 | 8,715 |
| CC16 | 723 | 875 | 1,598 | 1,939 |
| CC17 | 119 | 151 | 270 | 341 |
| CC18 | 34 | 31 | 65 | 71 |
| CC19 | 2 | 1 | 3 | 6 |
| CC20 | 2 | 1 | 3 | 3 |
| **All** | **17,340,574** | **15,952,341** | **33,292,915** | |

### Largest starts at exact length

| Length | First kind · largest start | Second kind · largest start |
|---|---:|---:|
| CC20 | `1199494373571461702091464249` | `890744580686837011279003861` |
| CC19 | `274924283576963923653537929` | `526209635892139185457764151` |
| CC18 | `1170894232307401338879576719` | `2407871392117167756225749161` |
| CC17 | `147600082423396460626209886078919` | `940026086042476512360699157741` |
| CC16 | `79859175116233173916645739743679` | `313357574397904252427232646254209581` |

The [exact highs](data/2026-12/CC-2026-12-highs.csv) cover all 22 groups. For CC16–20, [record comparisons](data/2026-12/CC-2026-12-records.csv) also show the earlier listed highs and what changes if a chain can start inside a longer one. In these ten groups, 43 chains exceeded the respective earlier values recorded for the campaign. These historical comparisons do not establish priority.

## Read the data

All primary CSVs and checksums are included. Keep `starting_prime` as text in spreadsheets. Python's `int` preserves every digit. See the [schema](schema/README.md) and [machine-readable manifest](manifest/december-2026.json).

| Lengths | Files | Chains | Checks performed for the campaign |
|---|---|---:|---|
| CC16–20 | [CSV](data/2026-12/CC-2026-12.csv) | 1,939 | PARI/GP primality proofs |
| CC12–15 | [Gzip CSV](data/2026-12/CC-2026-12-cc12-cc15.csv.gz) | 1,234,917 | PARI/GP primality proofs |
| CC10–11 | [12 gzip parts](data/2026-12/cc10-cc11/) · [part order and hashes](data/2026-12/CC-2026-12-cc10-cc11-files.csv) | 32,056,059 | Baillie–PSW probable-prime checks |

Both ends were checked for each chain. Read the parts once, in manifest order. Each part has its own header. This example streams every December row in descending length order from the repository root.

```python
import csv
import gzip
from pathlib import Path

base = Path("data/2026-12")
paths = [base / "CC-2026-12.csv", base / "CC-2026-12-cc12-cc15.csv.gz"]
with (base / "CC-2026-12-cc10-cc11-files.csv").open() as index:
    paths.extend(base / "cc10-cc11" / part["file"] for part in csv.DictReader(index))

rows = 0
for path in paths:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="ascii", newline="") as stream:
        for record in csv.DictReader(stream):
            rows += 1
print(rows)  # 33292915
```

## Verify locally

The integrity, structure and statistics checks require Python 3.8+ and its standard library. Run them from the repository root. No GPU, network or separate checkout is required.

```sh
python3 scripts/verify_december.py --checksums-only
python3 scripts/verify_december.py
python3 scripts/verify_snapshot.py
python3 scripts/verify_statistics.py
```

The full December check streams the fourteen primary files, checks uniqueness across lengths, verifies ordering, dates and required divisibility, and recomputes counts, maxima and suffix comparisons. The statistics check recomputes all 31 aggregate rows across both archives. These checks do not prove primality.

With PARI/GP (`gp`) on the path, the following commands prove each listed term prime and check both boundaries for all 1,939 December CC16–20 chains and the two March CC18s.

```sh
python3 scripts/verify_december_chains.py data/2026-12/CC-2026-12.csv
python3 scripts/verify_cc18.py data/cc10plus_roots_snapshot_2026-03-19.csv.gz
```

## Scope and exclusions

The December data combine CPU and GPU searches. A repeated observation keeps the earliest UTC day. Some CC10–15 dates are [estimates for runs crossing midnight](schema/README.md#december-2026-csvs). The campaign excluded control runs, tests, training samples, matches credited elsewhere or earlier, and first-kind chains containing any [March snapshot](MARCH.md) start. The comparison used the [Cunningham history and record tables](https://www.pzktupel.de/CC/cc.php) captured on 30 December. Entries already credited to this search were retained.

Search depth, logging threshold and time per interval varied. The counts describe discoveries in these files. They cannot establish unbiased chain densities, exhaustive coverage of a range or relative engine speed.

[December methods and definitions](schema/README.md) · [March data and citations](MARCH.md) · [Apache License 2.0](LICENSE)
