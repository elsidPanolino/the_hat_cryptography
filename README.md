# THT: encryption with hat tilings

THT, the Tessellated Hat Transform, is a symmetric cipher built on the *hat*, the aperiodic monotile found in 2023.
It writes a message's bits onto a hat tiling, one byte per hat, and reads them back through a copy of the tiling that
the key has shifted and rotated. Because the hat pattern never repeats, each moved hat collects bits from several
original hats, which scrambles the bytes.

**Live site: [tht.elsidpanolino.com](https://tht.elsidpanolino.com)**

| Page | What it shows |
|---|---|
| [Overview](https://tht.elsidpanolino.com/) | The idea in plain language, the full process flow and a glossary |
| [Cipher app](https://tht.elsidpanolino.com/app/hat_cipher_app.html) | Encrypt and decrypt your own message, drawn step by step |
| [How the cipher works](https://tht.elsidpanolino.com/animation/how_it_works.html) | A 16-step animated walkthrough using real cipher values |
| [How the tiling grows](https://tht.elsidpanolino.com/animation/how_tessellator_works.html) | How a 54,289-hat tiling is built by substitution |
| [Thesis (PDF)](https://tht.elsidpanolino.com/docs/thesis.pdf) | The original thesis, public copy |

Every page runs offline in the browser. Nothing you type leaves your computer.

THT is a research prototype with known weaknesses. Do not use it to protect real data.
Measured results are in [`encryption/results/SUMMARY.md`](encryption/results/SUMMARY.md).

## The thesis

J. M. D. Serencio, H. E. A. Cabrera, E. R. L. Panolino, V. B. E. Espina and J. C. N. Blas. *The Hat: Aperiodic
Einstein Monotile as Basis for Cryptography.* Undergraduate thesis, BS Computer Science, College of Sciences, Palawan
State University, May 2025.

The code has been improved since the thesis was submitted. [`encryption/CHANGES.md`](encryption/CHANGES.md) lists what changed.

## Built with Claude

The original thesis code was written by the authors. In 2026 I rebuilt the project with the help of
[Claude](https://claude.ai), Anthropic's AI assistant, using [Claude Code](https://claude.com/claude-code). Together we
reviewed and fixed the cipher, corrected the metrics and tests, wrote the hat tiling generator, and built the browser
app, the animations and this website.

## Quick start

Requires Python 3.12 or later.

```bash
python -m venv env
.\env\Scripts\activate          # macOS or Linux: source env/bin/activate
pip install -r encryption/requirements.txt
cd encryption
python -m demo.main             # command-line demo
python -m pytest tests          # run the tests
```

```python
from tht.process import encrypt, decrypt
from tht.utils import binary_to_string

cipher = encrypt("Hello World", "my secret key")
print(binary_to_string(decrypt(cipher, "my secret key")))  # Hello World
```

All commands, the folder layout and the references are in [`encryption/README.md`](encryption/README.md).

## Repository layout

| Path | Contents |
|---|---|
| `encryption/` | The cipher, tiling generator, tests, analysis, browser app and animations. This folder is the website. |
| `.github/workflows/pages.yml` | Publishes `encryption/` to GitHub Pages on every push to `main` |

## Contact

Questions or feedback: Elsid Rick Panolino, [elsidpanolino.com](https://elsidpanolino.com).
You can also open an issue on this repository.

## Credits

The hat geometry and substitution rules in `encryption/tht/tessellator.py` are ported from C. S. Kaplan's
[hatviz](https://github.com/isohedral/hatviz), BSD 3-Clause licence, see
[`encryption/licenses/hatviz.txt`](encryption/licenses/hatviz.txt). The hat tiling itself is from D. Smith,
J. S. Myers, C. S. Kaplan and C. Goodman-Strauss, ["An aperiodic monotile"](https://arxiv.org/abs/2303.10798), 2023.
