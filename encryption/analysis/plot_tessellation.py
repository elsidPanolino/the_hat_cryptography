from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection

from tht.kite import Kite
from tht.tessellator import BASE_HAT, generate

SEEDS = (123, 2025)
HAT_COUNT = 575
OUTPUT = Path(__file__).resolve().parent.parent / "results" / "tessellator" / "generated_tilings.png"
BASE_COLOR = "#cfe0ec"
MIRRORED_COLOR = "#e0703a"
EDGE_COLOR = "#1f3044"


def shape(hat):
    x, y = min(kite[:2] for kite in hat)
    return tuple(sorted((a - x, b - y, c) for a, b, c in hat))


def rotations(hat):
    found = set()
    for _ in range(6):
        found.add(shape(hat))
        hat = [(-y, x + y, (z + 1) % 6) for x, y, z in hat]
    return found


NORMAL_SHAPES = rotations(BASE_HAT)


def outline(hat):
    """Returns the hat's boundary edges, which are the kite edges used only once."""
    edges = Counter()
    for kite in hat:
        corners = [(round(x, 6), round(y, 6)) for x, y in Kite(*kite).get_coordinates()]
        for start, end in zip(corners, corners[1:] + corners[:1]):
            edges[tuple(sorted((start, end)))] += 1
    return [edge for edge, count in edges.items() if count == 1]


def draw(axis, hats, title):
    kites, colors, lines = [], [], []
    for hat in hats:
        color = BASE_COLOR if shape(hat) in NORMAL_SHAPES else MIRRORED_COLOR
        kites += [Kite(*kite).get_coordinates() for kite in hat]
        colors += [color] * len(hat)
        lines += outline(hat)
    axis.add_collection(PolyCollection(kites, facecolors=colors, edgecolors=colors, linewidths=0.2))
    axis.add_collection(LineCollection(lines, colors=EDGE_COLOR, linewidths=0.6))
    axis.autoscale_view()
    axis.set_aspect("equal")
    axis.axis("off")
    axis.set_title(title, fontsize=13)


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    figure, axes = plt.subplots(1, len(SEEDS), figsize=(16, 8.4))
    for axis, seed in zip(axes, SEEDS):
        hats = generate(seed, HAT_COUNT)
        mirrored = sum(shape(hat) not in NORMAL_SHAPES for hat in hats)
        draw(axis, hats, f"Seed {seed}: {len(hats)} hats, {mirrored} mirrored (orange)")
        print(f"Seed {seed}: {len(hats)} hats, {mirrored} mirrored, first hat {hats[0]}")
    figure.tight_layout()
    figure.savefig(OUTPUT, dpi=130)
    print(f"Saved {OUTPUT}")


if __name__ == "__main__":
    main()
