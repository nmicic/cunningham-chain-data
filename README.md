# First-kind Cunningham chain roots, CC10–CC18

[Dataset DOI (v2026-03-19-archive.1)](https://doi.org/10.5281/zenodo.25172957) · [Software DOI (v1.0.0)](https://doi.org/10.5281/zenodo.25173020)

The **19 March 2026 snapshot** contains **1,551,489 distinct starting primes** from my search for first-kind Cunningham chains. Two start chains of length 18. For a first-kind chain the term after a prime `p` is `2p + 1`. The length counts the starting prime. Some rows start inside longer chains. [What one row counts](SNAPSHOTS.md#what-does-one-row-count)

Archive `v2026-03-19-archive.1` includes the full compressed CSV in the source tree. It preserves the exact bytes of the 19 March release asset. This packaging update adds no search results. [Download the CSV.gz](https://github.com/nmicic/cunningham-chain-data/releases/download/v2026-03-19-snapshot/cc10plus_roots_snapshot_2026-03-19.csv.gz) · [Archived copy](data/cc10plus_roots_snapshot_2026-03-19.csv.gz) · [Verify the snapshot](#verify-the-snapshot) · [Cite this dataset](citation.md)

**Nenad Mićić, Belgium** · [ORCID](https://orcid.org/0009-0005-6816-8621) · [LinkedIn](https://be.linkedin.com/in/nenadmicic) · [Search software](https://github.com/nmicic/cunningham-chain-search)

## The two CC18 chains

| Discovery | Starting prime in decimal | Starting prime in hexadecimal |
|---|---:|---|
| 14 March 2026 | `106103983461039119546815109` | `0x57C4647809417BF1819285` |
| 16 March 2026 | `214325014495971624590189129` | `0xB149165114F43BF4F72249` |

On 14 December 2026 the public tables listed the 16 March root as the largest starting prime for a first-kind chain of length 18. The history credits Nenad Mićić with both March discoveries and John Armitage with an earlier first-kind CC18 in 2021. Longer chains exist. [Record table](https://www.pzktupel.de/CC/cc.php) · [CC18 history](https://www.pzktupel.de/CC/HCC18.php)

## Verify the snapshot

Run this command from the dataset repository with Python 3.8 or later. It uses only the standard library.

```sh
python3 scripts/verify_snapshot.py
```

The verifier checks the gzip's SHA-256, both file sizes, the CSV header, every root's decimal digit count and bit length, duplicate roots, counts by chain length and both CC18 roots. To check a separate download, pass its path as the first argument. [Manifest](manifest/dataset_manifest.json) · [SHA-256](data/SHA256SUMS) · [CSV schema](schema/README.md)

All 1,551,489 recorded lengths passed a [separate GMP probable-prime check](SNAPSHOTS.md#check-the-lengths-in-the-19-march-file). The verifier in the search repository uses PARI/GP's `isprime` to prove primality for all 36 terms in the two CC18 chains and check that each predecessor and next term is composite. With both repositories side by side and `gp` on your path, run this from the dataset repository. [Search software and verification instructions](https://github.com/nmicic/cunningham-chain-search)

```sh
python3 ../cunningham-chain-search/tools/verify_cc18.py data/cc10plus_roots_snapshot_2026-03-19.csv.gz
```

## Contents of the 19 March CSV

Each row gives a chain length, a hexadecimal starting prime, its decimal digit count and its bit length. The file occupies 19,218,777 bytes compressed and 54,916,745 bytes uncompressed. Roots range from 64 to 153 bits, with 1,290,848 in the 87–90 bit band.

| Chain length | Distinct roots |
|---|---:|
| CC10 | 1,262,271 |
| CC11 | 225,422 |
| CC12 | 52,296 |
| CC13 | 9,467 |
| CC14 | 1,674 |
| CC15 | 295 |
| CC16 | 55 |
| CC17 | 7 |
| CC18 | 2 |
| **Total** | **1,551,489** |

## Earlier data and overlap

The search repository contains the original 11 March analysis. The data repository preserves two separately downloadable snapshots. The 12 March release also includes the earlier raw text file. [11 March baseline](https://github.com/nmicic/cunningham-chain-search/tree/0a24e8b60b82cba7806e91d7423144b867db44a6/data) · [12 March snapshot](https://github.com/nmicic/cunningham-chain-data/releases/tag/v2026-03-12-snapshot) · [19 March snapshot](https://github.com/nmicic/cunningham-chain-data/releases/tag/v2026-03-19-snapshot)

The 19 March aggregate overlaps the earlier CSV. When comparing the two, match rows by the integer value of `root_hex`. Adding the row counts would count shared roots twice.

| Distinct roots | Count |
|---|---:|
| In both snapshots, with the same chain length | 925,220 |
| Only in the 12 March CSV | 4,353 |
| Only in the 19 March CSV | 626,269 |

Of the 4,353 roots unique to the earlier CSV, 4,314 follow the second-kind rule `2p − 1` for the recorded length. The other 39 start first-kind chains below 64 bits. To reproduce the overlap counts, download the 12 March CSV gzip and pass its path to the comparison script. [Snapshot comparison and chain checks](SNAPSHOTS.md)

```sh
python3 scripts/compare_snapshots.py /path/to/cc10plus_roots_snapshot_2026-03-12.csv.gz
```

The 12 March CSV contains 929,574 rows and 929,573 distinct roots. Its reported digit count is too small on every row. The [historical samples](sample/) preserve that field, and the [raw text converter](scripts/make_snapshot_csv.py) copies it as supplied. For historical rows, compute the decimal length with `len(str(int(root_hex, 16)))`. The 19 March CSV passes this check on every row.

## Citation and license

Cite dataset version `2026-03-19-archive.1` for the full 19 March CSV. Cite the search software separately when using its algorithms or analysis. [Citation and BibTeX](citation.md) · [Machine-readable metadata](CITATION.cff) · [Apache License 2.0](LICENSE)
