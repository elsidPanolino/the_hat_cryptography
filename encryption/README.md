# THT: encryption with hat tilings

THT, the Tessellated Hat Transform, is a thesis cipher. It turns a message into bits (0s and 1s), writes them onto a floor covered with "hat" tiles,
then reads them back through a shifted and rotated copy of that floor. The secret key decides the floor and the move.
The same key encrypts and decrypts, which makes THT a *symmetric* cipher.

It is a research prototype with known weaknesses, and it should not protect real data. See `results/SUMMARY.md` for
measured results.

## The thesis

J. M. D. Serencio, H. E. A. Cabrera, E. R. L. Panolino, V. B. E. Espina and J. C. N. Blas. *The Hat: Aperiodic Einstein Monotile as Basis for Cryptography.* Undergraduate thesis, BS Computer Science, College of Sciences, Palawan State University, May 2025.
A public copy is in `docs/thesis.pdf`. It leaves out the signed university forms, the authors' curricula vitae and the source code listings in Appendices A and B.
The code here has been improved since the thesis; `CHANGES.md` lists what changed.

## Start here

Open `index.html` in a browser. It explains the idea without assuming any background, shows the full encryption and
decryption flow, and has a glossary. Every page runs offline.

| Page | What it shows |
|---|---|
| `index.html` | Overview, process flow and glossary |
| `docs/thesis.pdf` | The original thesis, public copy |
| `app/hat_cipher_app.html` | Encrypt and decrypt your own message, drawn step by step |
| `animation/how_it_works.html` | A 16-step animated walkthrough of the cipher |
| `animation/how_tessellator_works.html` | How the hat tiling is built |

To use the app: type a message and a key, press **Encrypt and show**, then press **Decrypt** with the same key.

## Key ideas

- **Bit and byte.** A bit is a 0 or a 1. A byte is 8 bits and stores one character.
- **Hat and kite.** The hat, found in 2023, is a single tile shape that covers a flat surface without gaps, yet never
  forms a repeating pattern. This is called *aperiodic*. Each hat is made of 8 kites, so one hat holds one byte, one bit
  per kite.
- **Why hats.** Because the pattern never repeats, no shift or turn lines the moved copy back up with the original. Each
  moved hat covers kites from several original hats, which scrambles the bytes.
- **XOR.** Combines two bits: 1 when they differ, 0 when they match. Doing it twice undoes it, which is how decryption
  removes the key.

The tiling is built at level 6, which has 54,289 hats. The key's SHA-256 hash picks one of 4,439 hats far enough from
the edge as the center, and one of 6 starting rotations. Every key fits messages up to 10,000 characters.

## Setup

Run these from the repository root:

```bash
python -m venv env
.\env\Scripts\activate
pip install -r encryption\requirements.txt
cd encryption
```

Run every command below from this `encryption` folder.

## Commands

| Task | Command |
|---|---|
| Run the demo | `python -m demo.main` |
| Open the desktop app | `python -m demo.ui` |
| Run the tests | `python -m pytest tests` |
| Measure cipher quality | `python -m analysis.metrics_batch --cipher generated --seed 1` |
| Measure speed | `python -m analysis.benchmark` |
| Rebuild the app | `python app/build_app.py` |
| Rebuild the cipher animation | `python animation/build_trace.py` |
| Rebuild the tessellator animation | `python animation/build_tessellator_trace.py` |
| Draw generated tilings | `python -m analysis.plot_tessellation` |

`--cipher` accepts `generated`, `stored` or `previous`.

## Choosing a tiling

The cipher builds a tiling from the whole key by default. Pass `source="stored"` to use the 5 stored tilings, which
reproduces the earlier results. Encrypt and decrypt must use the same source.
Stored tilings always fit 143 bytes and some keys fit up to 511.

```python
from tht.process import encrypt, decrypt

from tht.utils import binary_to_string

cipher = encrypt("Hello World", "my secret key")  # space-separated bytes in binary
plain_bits = decrypt(cipher, "my secret key")
print(binary_to_string(plain_bits))  # Hello World

stored_cipher = encrypt("Hello World", "my secret key", source="stored")
```

To generate a tiling directly, here the 575 hats nearest the center chosen by seed 123:

```python
from tht.tessellator import generate

hats = generate(seed=123, hat_count=575)
```

## Folders

| Folder | Contents |
|---|---|
| `tht/` | Cipher, tiling generator, tile geometry and stored tile data |
| `analysis/` | Quality metrics and speed benchmark |
| `demo/` | Command-line demo and desktop app |
| `tests/` | Test suite and recorded ciphertexts |
| `app/` | Interactive browser app, its JavaScript cipher and build script |
| `animation/` | Animated explanations and the scripts that build them from real runs |
| `results/` | Current results, with older results in `results/legacy` |
| `tools/tile_generator/` | Original manual hat editor. Run it from inside its own folder |
| `licenses/` | Licence for the ported tiling rules |

## Main files in `tht/`

| File | Purpose |
|---|---|
| `process.py` | Current encrypt and decrypt |
| `process_previous.py` | Phase 1 cipher, kept to reproduce earlier results |
| `tessellation.py` | `Tessellation` class: reading order, key moves, writing and reading bits |
| `tessellator.py` | Generates hat tilings by metatile substitution |
| `hat.py`, `kite.py` | Hat transformations and kite geometry |
| `sort.py` | Center-outward hat order |
| `utils.py` | Binary and XOR helpers |
| `data.py`, `all_data.py` | Stored tilings |
| `graph.py` | Plotting helpers |

See `CHANGES.md` for what changed from the original project.

## References

### Tilings

1. D. Smith, J. S. Myers, C. S. Kaplan and C. Goodman-Strauss. "An aperiodic monotile." *Combinatorial Theory* 4(1), 2024. Preprint [arXiv:2303.10798](https://arxiv.org/abs/2303.10798), 2023.
2. D. Smith, J. S. Myers, C. S. Kaplan and C. Goodman-Strauss. "A chiral aperiodic monotile." Preprint [arXiv:2305.17743](https://arxiv.org/abs/2305.17743), 2023.
3. C. S. Kaplan. *hatviz*, software, 2023. [github.com/isohedral/hatviz](https://github.com/isohedral/hatviz). BSD 3-Clause licence, see `licenses/hatviz.txt`.
4. B. Grünbaum and G. C. Shephard. *Tilings and Patterns.* W. H. Freeman, 1987.
5. R. Berger. "The undecidability of the domino problem." *Memoirs of the American Mathematical Society* 66, 1966.
6. R. Penrose. "The role of aesthetics in pure and applied mathematical research." *Bulletin of the Institute of Mathematics and its Applications* 10, 1974.
7. J. E. S. Socolar and J. M. Taylor. "An aperiodic hexagonal tile." *Journal of Combinatorial Theory, Series A* 118(8), 2011.
8. M. Baake and U. Grimm. *Aperiodic Order, Volume 1: A Mathematical Invitation.* Cambridge University Press, 2013.

### Cryptography and testing

9. C. E. Shannon. "Communication theory of secrecy systems." *Bell System Technical Journal* 28(4), 1949. [doi:10.1002/j.1538-7305.1949.tb00928.x](https://doi.org/10.1002/j.1538-7305.1949.tb00928.x)
10. National Institute of Standards and Technology. *Secure Hash Standard (SHS)*, FIPS PUB 180-4, 2015. [doi:10.6028/NIST.FIPS.180-4](https://doi.org/10.6028/NIST.FIPS.180-4)
11. A. F. Webster and S. E. Tavares. "On the design of S-boxes." *Advances in Cryptology, CRYPTO '85*, LNCS 218, Springer, 1986.
12. A. Rukhin et al. *A Statistical Test Suite for Random and Pseudorandom Number Generators for Cryptographic Applications*, NIST SP 800-22 Rev. 1a, 2010. [doi:10.6028/NIST.SP.800-22r1a](https://doi.org/10.6028/NIST.SP.800-22r1a)
