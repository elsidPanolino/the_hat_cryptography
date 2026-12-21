# Changes from Thesis_clean

The original thesis code was written by the authors. In 2026 the project was rebuilt with the help of
[Claude](https://claude.ai), Anthropic's AI assistant, using [Claude Code](https://claude.com/claude-code). This file
lists what changed in that rebuild.

## Cipher behaviour

| Change | Ciphertext changes? |
|---|---|
| Discarded translations are now applied, so `00` key bits shift the tiling | Yes, for affected keys |
| `encrypt` raises `ValueError` when a 1 bit would be lost | Only for messages that would have failed |
| `encrypt` rejects empty input, characters above 255, and a message ending in `\xf0` | Only for those inputs |
| Removed unused `reverse_transform` and always-true checks | No |
| Rewrote storage and reading around `Tessellation` | No, covered by `tests/fixtures/cipher_output.json` |
| Generated tilings became the default. `source="stored"` keeps the old tilings | Yes, unless `stored` is passed |
| `decrypt` no longer trims zero bytes after removing the mask, so messages ending in `\x00` decrypt fully. Found by `analysis/accuracy_test.py` | No, decryption only |

`tests/fixtures/baseline.json` holds ciphertexts from before the fixes. `process_previous.py` keeps its original logic,
and only its import paths changed.

## Known limitations, left as they are

Fixing these would change the cipher design:

- `reflect()` is a no-op and is no longer called, because its default argument matches no branch. No page shows a reflection step.
- The last message byte skips the key XOR.
- With `source="stored"`, the key collapses to one byte to pick a tiling.
- The number of 1 bits is preserved, so it is visible in the ciphertext.
- The default mode hashes the full key, but only about 26,600 starting tilings exist at level 6 (4,439 centers × 6 turns).
- The move comes from one byte, so there are only 256 moves.

## Data structures and algorithms

- `Tessellation` replaces bare nested lists, and caches its reading order and each key move.
- Written bits are a set of kites holding a 1. Reading a kite is now constant time, replacing a scan through every hat.
- Key moves are table-driven shifts, replacing repeated single-step translations.
- `tessellator.py` stores tilings as NumPy arrays, and picks patch centers with a k-d tree over the tiling's edge.

## Tessellator

`tht/tessellator.py` generates tilings by H, T, P, F metatile substitution, ported from Craig Kaplan's hatviz (BSD
3-Clause, see `licenses/hatviz.txt`). A plain backtracking search was tried first and stalled before 300 hats.

Tests confirm no kite overlaps, the same 12 orientations found in `data.py`, and a normal-to-mirrored hat ratio of
6.85, matching the theoretical golden ratio to the fourth power (6.854).

## Browser app

`app/hat_cipher_app.html` is a single offline page that runs the cipher in JavaScript. `tests/test_app.py` checks that
its encryption, decryption and rejected messages match Python across both tiling modes.

## Tests, metrics and tools

- `tests/` replaces `test.py`, which only tested the previous cipher. Run `python -m pytest tests`.
- `analysis/metrics.py` replaces `metrics.py` and `metrics_for_hex.py`, which crashed.
- Avalanche now flips single bits, separately for key and plaintext. Chi-square now counts every byte value.
- Results are reproducible with `--seed`, and old results moved to `results/legacy`.
- Libraries were updated to current versions.
