"""Packs the stored tilings and generated tiling data into the single-file app."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tht.data import data_list
from tht.sort import BASIS_FOR_10_LAYERS
from tht.tessellator import DEFAULT_LEVEL, generate_full, interior_hats

HAT_COUNT = 575


def app_data():
    shapes, full = {}, []
    for hat in generate_full(DEFAULT_LEVEL).tolist():
        x, y = hat[0][:2]
        relative = tuple((a - x, b - y, c) for a, b, c in hat)
        full += [x, y, shapes.setdefault(relative, len(shapes))]
    return {
        "tessellations": data_list,
        "basis": [value for kite in BASIS_FOR_10_LAYERS for value in kite],
        "shapes": list(shapes),
        "full": full,
        "interior": interior_hats(DEFAULT_LEVEL, HAT_COUNT),
        "hatCount": HAT_COUNT,
    }


def main():
    folder = Path(__file__).parent
    page = (folder / "app_template.html").read_text(encoding="utf-8")
    page = page.replace("/*CORE*/", (folder / "cipher_core.js").read_text(encoding="utf-8"))
    page = page.replace("/*DATA*/{}", json.dumps(app_data(), separators=(",", ":")))
    (folder / "hat_cipher_app.html").write_text(page, encoding="utf-8")
    print(f"Built hat_cipher_app.html, {len(page) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
