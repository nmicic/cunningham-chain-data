# Which snapshot should I use?

Use the [December 2026 data](data/2026-12/) for maximal chains of both kinds from CC10 to CC20. Each pair of kind and starting prime occurs once. The first-kind results exclude chains containing a listed March start. Keep the two counting rules separate. The [December schema](schema/README.md#december-2026-csvs) uses decimal starts and a UTC date.

The [19 March data](MARCH.md) contain 1,551,489 distinct starts. Grouping by last prime gives 1,549,371 families. Exactly 2,118 rows begin inside longer listed chains. Within the first kind a start p of length L ends at (p + 1) × 2<sup>L−1</sup> − 1. This expression stays constant if we move forward one term and reduce the length by one. [Statistics and counting rules](statistics/README.md)

## March editions

Use the **[19 March 2026 CSV](data/cc10plus_roots_snapshot_2026-03-19.csv.gz)** for first-kind Cunningham chains, including the two CC18s. The file is byte-for-byte identical to the [19 March GitHub release asset](https://github.com/nmicic/cunningham-chain-data/releases/tag/v2026-03-19-snapshot). The [12 March release](https://github.com/nmicic/cunningham-chain-data/releases/tag/v2026-03-12-snapshot) preserves the earlier campaign data used for the historical analyses.

## What changed between the two files?

I compared the compressed CSVs by converting each hexadecimal root to an integer. This treats different spellings of the same number as one root.

| Measure | 12 March | 19 March |
|---|---:|---:|
| Data rows | 929,574 | 1,551,489 |
| Distinct numeric roots | 929,573 | 1,551,489 |
| Roots found only in this file | 4,353 | 626,269 |
| Roots shared with the other file | 925,220 | 925,220 |
| Rows with incorrect decimal digit count | 929,574 | 0 |

All 925,220 shared roots have the same reported length. The 12 March file lists `0xA7628D571855481EF09303` twice, once in lowercase without the `0x` prefix. For older data, recompute decimal digits with `len(str(int(root_hex, 16)))`. The [samples](sample/) keep the original fields.

The 4,353 roots present only on 12 March split into two groups. PARI/GP checked each recurrence using `isprime` on successive terms and on the next term after the listed length.

| Rule matching the recorded length | Roots | Of which below 64 bits |
|---|---:|---:|
| First kind, double and add one | 39 | 39 |
| Second kind, double and subtract one | 4,314 | 20 |

The 19 March file starts at 64 bits and follows the first-kind rule throughout. The two files overlap. Adding their counts would double-count the shared roots.

## Repeat the comparison

Run these commands from the archive root. The script checks the SHA-256 of both compressed downloads before comparing them. Omit `--prove` to skip the classification and use only Python's standard library. The classification requires PARI/GP (`gp`).

```sh
old=cc10plus_roots_snapshot_2026-03-12.csv.gz
curl -fL "https://github.com/nmicic/cunningham-chain-data/releases/download/v2026-03-12-snapshot/$old" -o "$old"
python3 scripts/compare_snapshots.py "$old" --prove
```

## What does one row count?

The starting prime in each row is distinct in the March 19 file. Follow `2p + 1` from that prime to count its terms. Some rows start inside a longer chain. In 2,118 rows the preceding prime `(p − 1) / 2` also appears in the file. For example, the CC14 starting at `0x7339E8F99BBFDD9334CD6C7` continues at `0xE673D1F3377FBB26699AD8F`, which also appears as a CC13 root. Count rows when analyzing distinct starting primes. To study maximal chains, check whether each predecessor is prime.

## Check the lengths in the 19 March file

The Python check verifies file integrity, counts, root uniqueness and field values. An optional C program checks each first-kind length using GMP. Run the Python check first, then feed the verified CSV to the C program. The build needs a C compiler and GMP development headers.

```sh
python3 scripts/verify_snapshot.py
cc -O3 scripts/verify_lengths.c -lgmp -o verify_lengths
gzip -dc data/cc10plus_roots_snapshot_2026-03-19.csv.gz | ./verify_lengths
```

With Homebrew on macOS, use `cc -O3 -I"$(brew --prefix gmp)/include" scripts/verify_lengths.c -L"$(brew --prefix gmp)/lib" -lgmp -o verify_lengths` for the build.

All 1,551,489 rows passed with GMP 6.3.0. Across the rows, 15,881,871 terms passed `mpz_probab_prime_p(p, 25)` and the term immediately following each recorded chain was composite. Shared terms count once per row. This is a probable-prime check. For the two CC18s, the [separate PARI/GP verification](MARCH.md#verify-the-snapshot) proves all 36 terms prime and checks the four composite boundaries.
