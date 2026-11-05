# THT: encryption with hat tilings

THT is a symmetric thesis cipher built on the hat aperiodic monotile. It stores message bits on the kites of a hat
tiling, then reads them back through a moved copy of that tiling. It is a research prototype and should not protect real
data. See `results/SUMMARY.md` for measured results.

Open `animation/how_it_works.html` in a browser to watch encryption and decryption step by step.
Open `animation/how_tessellator_works.html` to watch a hat tiling being generated.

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
| Measure cipher quality | `python -m analysis.metrics_batch --cipher current --seed 1` |
| Measure speed | `python -m analysis.benchmark` |
| Rebuild the cipher animation | `python animation/build_trace.py` |
| Rebuild the tessellator animation | `python animation/build_tessellator_trace.py` |
| Draw generated tilings | `python -m analysis.plot_tessellation` |

`--cipher` accepts `current`, `previous` or `generated`.

## Using generated tilings

Stored tilings are the default, so existing results stay comparable. Pass `source="generated"` to use a tiling built
from the whole key:

```python
from tht.process import encrypt, decrypt

cipher = encrypt("Hello World", "my secret key", source="generated")
plain_bits = decrypt(cipher, "my secret key", source="generated")
```

To generate a tiling directly:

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
| `animation/` | Animated explanation and the script that builds it from real cipher runs |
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
