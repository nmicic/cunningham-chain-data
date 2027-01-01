# Dataset schema

## December 2026 CSVs

The [December directory](../data/2026-12/) has 14 primary files. Use the plain CC16–20 CSV first, followed by the CC12–15 gzip, then the 12 CC10–11 gzip files in [part index order](../data/2026-12/CC-2026-12-cc10-cc11-files.csv). Every file has one header and five comma-separated ASCII fields. Rows are ordered by length descending, kind ascending and starting prime descending. A new part can continue a group from the preceding file.

| Column | Type | Meaning |
|---|---|---|
| `kind` | 1 or 2 | For a term x, the next term is 2x + 1 for kind 1 and 2x − 1 for kind 2 |
| `length` | Integer | Exact number of prime terms, including the first, from 10 to 20 |
| `starting_prime` | Decimal integer | First term p of a maximal chain, stored without a prefix |
| `digits` | Integer | Number of decimal digits in p |
| `found_utc` | YYYY-MM-DD | Earliest recorded UTC day for that kind and starting prime |

For some CC10–15 runs that crossed midnight without per-record timestamps, the campaign estimated the day from the record’s position and the run’s output rate. The estimate was bounded by the next run or the last file update. Treat the day as approximate for those records. The CSV has no per-row estimate flag.

A row is identified by the pair (`kind`, `starting_prime`). Use arbitrary precision. The largest starting prime needs 148 bits. The predecessor is (p − 1)/2 for kind 1 and (p + 1)/2 for kind 2. A prime predecessor would put p inside a longer chain. The term after the listed length must also be composite. [Verification levels](../README.md#read-the-data) differ by length.

### Summary files

- [CC10–15 counts](../data/2026-12/short-counts.csv) and [CC16–20 counts](../data/2026-12/CC-2026-12-counts.csv) give exact lengths by kind. For a threshold such as CC16+ sum the counts from 16 through 20.
- [Highs](../data/2026-12/CC-2026-12-highs.csv) gives the count, minimum and maximum starting width, largest exact start, its digit count and day of discovery for each of the 22 groups.
- [Comparisons](../data/2026-12/CC-2026-12-records.csv) compares `largest_exact_start` with `previous_listed_start` for each CC16–20 group. `above_previous` counts starts strictly above that historical value. `largest_including_suffixes` also considers starts in longer chains of the same kind. `source_length` and `source_starting_prime` identify the parent chain. For example, the second term of a CC17 starts a suffix of length 16 but adds no maximal CC16.
- [Part index](../data/2026-12/CC-2026-12-cc10-cc11-files.csv) gives the file, kind, length, row count, byte count and SHA-256 for each part. [Checksums](../data/2026-12/SHA256SUMS) cover all 19 data and summary files, including the index. Hash compressed files before decompressing.
- The [statistics table](../statistics/cc10-statistics.csv) adds bit widths, days, powers of two and small-prime residues. [Field definitions](../statistics/README.md#reading-the-csv)

## 19 March 2026 CSV

The [complete snapshot](../data/cc10plus_roots_snapshot_2026-03-19.csv.gz) is a gzip-compressed, comma-separated ASCII file. The first line holds the column names. Each following line describes one first-kind chain. The root is the first prime counted in that row. It can also occur inside a longer chain. [Example](../SNAPSHOTS.md#what-does-one-row-count) For every subsequent term, multiply the previous term by two and add one.

| Column | Type | Meaning |
|---|---|---|
| `cc` | Integer | Number of prime terms, including the root, from 10 through 18 |
| `root_hex` | String | Unique positive root in hexadecimal, prefixed with `0x` and using uppercase digits A–F |
| `digits` | Integer | Number of base-10 digits in the root |
| `bits` | Integer | Bit length of the root, from 64 through 153 |

The first two rows are the CC18 roots.

```csv
cc,root_hex,digits,bits
18,0xB149165114F43BF4F72249,27,88
18,0x57C4647809417BF1819285,27,87
```

Read `root_hex` as text and convert with arbitrary-precision integers. Some roots need up to 153 bits. In Python, use `root = int(root_hex, 16)`, `len(str(root))` for the decimal count and `root.bit_length()` for the bit count. The [manifest](../manifest/dataset_manifest.json) records the source release, SHA-256 of the gzip, byte counts and totals by chain length.

## Historical raw text and 12 March CSV

The [raw text sample](../sample/cc10plus_roots_sample_1000.txt) keeps the original three fields separated by spaces. The fields give the recorded chain length, root and reported digit count. The [CSV sample](../sample/cc10plus_roots_sample_1000.csv) adds the bit length. The [converter](../scripts/make_snapshot_csv.py) copies the reported digit count.

```text
CC10 0x100000088F309C70F2AEE1F 25
```

The example shows the first raw sample line as published. Its root has 27 decimal digits. The 12 March CSV undercounts decimal digits on every row. Recompute the count from the root when using those historical files. The [snapshot comparison](../SNAPSHOTS.md) also explains the duplicate root and the differences in chain coverage.
