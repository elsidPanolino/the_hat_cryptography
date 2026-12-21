# Results summary

Each cipher ran on the 4 thesis plaintexts, 100 runs each, seed 1, with random 16-character keys.
Rerun with `python -m analysis.metrics_batch --cipher <name> --seed 1` from this folder's parent.
Generated results use level 6 tilings (54,289 hats) and were rerun on 2026-12-20. "Previous" is the Phase 1 cipher in
`tht/process_previous.py`.

## Terms

- **Round trip:** encrypting then decrypting gives back the exact message.
- **Entropy:** how unpredictable the output bytes are, in bits per byte. 8 is the maximum for a byte.
- **Avalanche:** the share of ciphertext bits that change when one input bit changes. An ideal cipher changes about 50%.
- **Frequency correlation:** whether common plaintext bytes stay common in the ciphertext. Near 0 means no visible link.
- **Chi-square uniformity:** a test of whether every byte value appears equally often. A p-value near 0 means the output
  is clearly not uniform, so it can be told apart from random data.

| Metric | Previous (Phase 1) | Stored tilings | Generated tilings (default) |
|---|---|---|---|
| Round trips correct | 100% | 100% | 100% |
| Mean ciphertext length, bytes | 516-520 | 14-28 | 13-25 |
| Mean entropy of nonzero bytes, bits per byte | 3.15-3.93 | 3.27-4.16 | 3.26-4.15 |
| Key avalanche, one key bit flipped | 0.8-1.5% | 29.1-31.6% | 30.0-34.1% |
| Plaintext avalanche, one plaintext bit flipped | 0.024% | 29.3-31.5% | 29.9-34.0% |
| Plaintext/ciphertext frequency correlation | 0.01-0.03 | -0.01-0.02 | -0.01-0.01 |
| Chi-square uniformity p-value | 0.000 | 0.000 | 0.000 |

## How to read these numbers

**Avalanche percentages for Previous and the newer ciphers are not directly comparable.** Previous ciphertexts are about 20 times
longer, mostly zeros, which shrinks the percentage. In absolute terms a key flip changes about 47 bits for Previous and
about 50 bits for the newer ciphers, so key sensitivity is similar. The plaintext result is a real difference: in Previous one
flipped plaintext bit changes about 1 ciphertext bit, while the newer ciphers change about 50, thanks to the count of 1s feeding the key basis, which sets the move.

**Avalanche is about 30%, below the ideal 50%.** Ciphertexts are sparse, so even unrelated ciphertexts share many zeros.

**All three ciphers fail the uniformity test.** With all byte values counted, p is effectively 0, so the output bytes are
distinguishable from uniform random data. Any earlier claim of uniform output should be rechecked. The old test counted
only byte values that appeared, which hid this.

**Entropy is limited by message length.** Each value is calculated from about 10-20 bytes, so its maximum is near
log2(length). It should not be compared to the 8 bits of a long uniform sample.

**Generated tilings change the key space, not the statistics.** Results match stored tilings within normal variation.
Generated mode offers about 26,600 starting tilings at level 6 (4,439 centers × 6 turns), compared with 5 stored
tilings.

## Capacity

| Tiling | Lowest | Median | Highest | Basis |
|---|---|---|---|---|
| Stored | 143 bytes | not measured | 511 bytes | Every tiling and move, so 143 is guaranteed |
| Generated | 10,000 bytes | 10,000 bytes | 10,000 bytes | Every center is chosen far enough from the edge that 10,000 bytes fit after any move, so this is guaranteed |

Encryption raises an error if a message does not fit, so an unlucky key cannot silently damage a message.

## Speed

| | Original code (`results/legacy`) | Rewritten, stored | Rewritten, generated |
|---|---|---|---|
| Mean encryption, lengths 1-199 | 39.8 ms | 5.9 ms | 10.2 ms |
| Mean decryption, lengths 1-199 | 52.5 ms | 1.6 ms | 1.9 ms |

These were measured at level 5, before the switch to level 6, and should be rerun with `python -m analysis.benchmark`.
They use one fixed key, so the rewritten code benefits from its cached move after the first call. The legacy figures
came from an earlier run with an older dataset, so treat the comparison as approximate. In a mixed-key test on this
machine, one encrypt plus decrypt dropped from 37 ms to about 8-9 ms, with identical ciphertext.

## Thesis numbers to review

- Phase 2 frequency results in `results/legacy` predate later changes and the shift fix. Use `results/generated` for the default cipher, or `results/stored` for the old tilings.
- Any avalanche, chi-square or key-sensitivity value from the old `metrics_batch.py`, because those calculations changed.
- Any stated capacity. The old note of 230 characters is not guaranteed: only 143 bytes fit every key on stored tilings. Generated tilings now fit 10,000 for every key.
- Any description of the cipher as choosing from 5 fixed tilings, since the default now builds one from the whole key.
- Ciphertexts for keys whose key basis contains `00` in its second or third bit pair (bits 3-4 or 5-6, counting from 1), which changed with the shift fix.
