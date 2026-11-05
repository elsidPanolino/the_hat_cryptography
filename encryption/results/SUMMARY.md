# Results summary

Each cipher ran on the 4 thesis plaintexts, 100 runs each, seed 1, with random 16-character keys.
Rerun with `python -m analysis.metrics_batch --cipher <name> --seed 1` from this folder's parent.

| Metric | Previous (Phase 1) | Stored tilings | Generated tilings (default) |
|---|---|---|---|
| Round trips correct | 100% | 100% | 100% |
| Mean ciphertext length, bytes | 516-520 | 14-28 | 14-28 |
| Mean entropy of nonzero bytes, bits per byte | 3.15-3.93 | 3.27-4.16 | 3.27-4.12 |
| Key avalanche, one key bit flipped | 0.8-1.5% | 29.1-31.6% | 30.5-32.3% |
| Plaintext avalanche, one plaintext bit flipped | 0.024% | 29.3-31.5% | 29.7-31.4% |
| Plaintext/ciphertext frequency correlation | 0.01-0.03 | -0.01-0.02 | -0.01-0.03 |
| Chi-square uniformity p-value | 0.000 | 0.000 | 0.000 |

## How to read these numbers

**Avalanche percentages for Previous and the newer ciphers are not directly comparable.** Previous ciphertexts are about 20 times
longer, mostly zeros, which shrinks the percentage. In absolute terms a key flip changes about 47 bits for Previous and
about 50 bits for the newer ciphers, so key sensitivity is similar. The plaintext result is a real difference: in Previous one
flipped plaintext bit changes about 1 ciphertext bit, while the newer ciphers change about 50, thanks to the count-of-1s step.

**Avalanche is about 30%, below the ideal 50%.** Ciphertexts are sparse, so even unrelated ciphertexts share many zeros.

**All three ciphers fail the uniformity test.** With all byte values counted, p is effectively 0, so the output bytes are
distinguishable from uniform random data. Any earlier claim of uniform output should be rechecked. The old test counted
only byte values that appeared, which hid this.

**Entropy is limited by message length.** Each value is calculated from about 10-20 bytes, so its maximum is near
log2(length). It should not be compared to the 8 bits of a long uniform sample.

**Generated tilings change the key space, not the statistics.** Results match stored tilings within normal variation.
Generated mode offers about 6,200 tilings at level 5, compared with 5 stored tilings.

## Capacity

| Tiling | Lowest | Median | Highest | Basis |
|---|---|---|---|---|
| Stored | 143 bytes | not measured | 511 bytes | Every tiling and move, so 143 is guaranteed |
| Generated | 209 bytes | 341 bytes | 556 bytes | 60 random tilings with all 256 moves, so 209 is observed, not guaranteed |

Encryption raises an error if a message does not fit, so an unlucky key cannot silently damage a message.

## Speed

| | Original code (`results/legacy`) | Rewritten, stored | Rewritten, generated |
|---|---|---|---|
| Mean encryption, lengths 1-199 | 39.8 ms | 5.9 ms | 10.2 ms |
| Mean decryption, lengths 1-199 | 52.5 ms | 1.6 ms | 1.9 ms |

These use one fixed key, so the rewritten code benefits from its cached move after the first call. The legacy figures
came from an earlier run with an older dataset, so treat the comparison as approximate. In a mixed-key test on this
machine, one encrypt plus decrypt dropped from 37 ms to about 8-9 ms, with identical ciphertext.

## Thesis numbers to review

- Phase 2 frequency results in `results/legacy` predate later changes and the shift fix. Use `results/generated` for the default cipher, or `results/stored` for the old tilings.
- Any avalanche, chi-square or key-sensitivity value from the old `metrics_batch.py`, because those calculations changed.
- Any stated capacity. The old note of 230 characters is not guaranteed: only 143 bytes fit every key on stored tilings.
- Any description of the cipher as choosing from 5 fixed tilings, since the default now builds one from the whole key.
- Ciphertexts for keys whose basis contains `00` in bits 2-3 or 4-5, which changed with the shift fix.
