# Dataset schema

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
