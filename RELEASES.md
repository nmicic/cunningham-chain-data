# Dataset releases

## 2026-12-30-archive.1

This edition adds the December 2026 results for both kinds. The closing time was 30 December at 11:00 UTC. The snapshot date identifies the data cutoff.

- **33,292,915** maximal chains of exact lengths 10 through 20, including 1,939 CC16+.
- **32,056,059** CC10–11 chains checked with Baillie–PSW and **1,236,856** CC12–20 chains with PARI/GP primality proofs. Both groups had their ends checked.
- The [fourteen primary files](data/2026-12/) contain every December row. For CC10–11 use the twelve parts in [index order](data/2026-12/CC-2026-12-cc10-cc11-files.csv). There is no second copy of the same rows in the archive.
- New [campaign report](https://nmicic.github.io/cunningham-chain-data/statistics/Cunningham-chains-2026-12.pdf), [checksums](data/2026-12/SHA256SUMS), [manifest](manifest/december-2026.json), [exact highs](data/2026-12/CC-2026-12-highs.csv), [comparisons](data/2026-12/CC-2026-12-records.csv), [statistics](statistics/README.md) and [campaign explorer](https://nmicic.github.io/cunningham-chain-data/visualizations/december-2026/).
- [Verification commands](README.md#verify-locally) check both archives locally. December uses decimal starting primes, kind and first recorded day. March retains its original hexadecimal schema.

The March data, manifest and checksums are unchanged. Existing analyses can keep using the [March instructions](MARCH.md).

## 2026-03-19-archive.1

The [archived March edition](https://doi.org/10.5281/zenodo.25172957) preserves the 19 March CSV byte for byte. It contains 1,551,489 distinct first-kind starts, including two CC18s. Some rows begin inside longer listed chains. See [the comparison with 12 March](SNAPSHOTS.md).
