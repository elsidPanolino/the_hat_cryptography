"""Records each stage of the real tessellator for the animation."""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from analysis.plot_tessellation import NORMAL_SHAPES, outline, shape
from tht import tessellator as t

LEVELS = 3
SEED = 123
HAT_COUNT = 575
FINAL_LEVEL = t.DEFAULT_LEVEL


def rounded(values, digits=3):
    return [round(float(value), digits) for value in values]


def polygon(transform, points):
    return [rounded(t.apply(transform, point)) for point in points]


def hats_of(geometry, transform=t.IDENTITY):
    placed = list(geometry.hats(transform))
    return [rounded(hat) for hat in placed]


def level_trace(tiles):
    patch = t.build_patch(tiles)
    next_tiles = t.next_metatiles(patch)
    names = {id(geometry): name for name, geometry in tiles.items()}
    groups = {}
    outlines = {}
    for name, tile in next_tiles.items():
        shift = None
        for transform, geometry in tile.children:
            matches = [i for i, child in enumerate(patch.children) if child[1] is geometry and i not in groups
                       and abs(child[0][0] - transform[0]) < 1e-9 and abs(child[0][1] - transform[1]) < 1e-9
                       and abs(child[0][3] - transform[3]) < 1e-9 and abs(child[0][4] - transform[4]) < 1e-9
                       and (shift is None or (abs(child[0][2] - transform[2] - shift[0]) < 1e-9 and abs(child[0][5] - transform[5] - shift[1]) < 1e-9))]
            index = matches[0]
            shift = (patch.children[index][0][2] - transform[2], patch.children[index][0][5] - transform[5])
            groups[index] = name
        outlines[name] = [rounded((x + shift[0], y + shift[1])) for x, y in tile.shape]

    children = []
    for index, (transform, geometry) in enumerate(patch.children):
        children.append({"type": names[id(geometry)], "group": groups.get(index), "outline": polygon(transform, geometry.shape), "hats": hats_of(geometry, transform)})
    return {"children": children, "outlines": outlines}, next_tiles


def main():
    tiles = t.initial_metatiles()
    starters = {name: {"outline": [rounded(p) for p in tile.shape], "hats": hats_of(tile)} for name, tile in tiles.items()}

    levels = []
    sizes = [sum(1 for _ in tiles["H"].hats())]
    for _ in range(LEVELS):
        trace, tiles = level_trace(tiles)
        levels.append(trace)
        sizes.append(sum(1 for _ in tiles["H"].hats()))
    while len(sizes) < FINAL_LEVEL:
        tiles = t.next_metatiles(t.build_patch(tiles))
        sizes.append(sum(1 for _ in tiles["H"].hats()))

    full = t.generate_full(FINAL_LEVEL)
    centers = t.hat_centers(full)
    interior = t.interior_hats(FINAL_LEVEL, HAT_COUNT)
    rng = random.Random(SEED)
    anchor = int(rng.choice(interior))
    turns = rng.randrange(6)
    interior_set = set(interior)
    dots = [[round(float(c[0]), 1), round(float(c[1]), 1), int(shape(h) not in NORMAL_SHAPES), int(i in interior_set)]
            for i, (c, h) in enumerate(zip(centers, full.tolist()))]

    patch = t.generate(SEED, HAT_COUNT)
    final = [{"mirrored": int(shape(h) not in NORMAL_SHAPES), "edges": [rounded(a + b, 3) for a, b in outline(h)]} for h in patch]
    radius = float(t.np.hypot(*t.hat_centers(t.np.array(patch)).T).max()) + 1

    data = {
        "hatOutline": [rounded(p) for p in t.HAT_OUTLINE], "starters": starters, "levels": levels, "rules": t.RULES, "sizes": sizes,
        "dots": dots, "anchor": rounded(centers[anchor], 1), "turns": turns, "interior": len(interior), "patch": final,
        "seed": SEED, "hatCount": HAT_COUNT, "patchRadius": round(radius, 1),
    }
    template = (Path(__file__).parent / "tessellator_template.html").read_text(encoding="utf-8")
    page = template.replace("/*TRACE*/{}", json.dumps(data, separators=(",", ":")))
    (Path(__file__).parent / "how_tessellator_works.html").write_text(page, encoding="utf-8")
    print("sizes", sizes, "children", [len(level["children"]) for level in levels],
          "used", [sum(c["group"] is not None for c in level["children"]) for level in levels],
          "hats drawn", [sum(len(c["hats"]) for c in level["children"]) for level in levels], "bytes", len(page))


if __name__ == "__main__":
    main()
