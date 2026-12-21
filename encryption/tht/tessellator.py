"""Generates hat tilings by H, T, P, F metatile substitution, in the project's (x, y, z) kite coordinates.

The substitution rules follow Smith, Myers, Kaplan and Goodman-Strauss, "An aperiodic monotile" (2023).
The geometry and rule tables are ported from hatviz, https://github.com/isohedral/hatviz
Copyright (c) 2023, Craig S. Kaplan. BSD 3-Clause License, see licenses/hatviz.txt.
"""
import math
import random
from functools import lru_cache

import numpy as np
from scipy.spatial import cKDTree

from tht.kite import Kite

SQ3 = math.sqrt(3)
HR3 = SQ3 / 2
IDENTITY = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0)
DEFAULT_LEVEL = 6
# Every key's tiling reaches at least this many hats from its center, even after a key move.
MAX_MESSAGE_BYTES = 10000
HAT_AREA = 8 * SQ3 / 9
# The largest key move shifts a tiling by 6 hexagons, about 7 units.
MOVE_MARGIN = 10
# A canonical hat. The other 11 orientations are its rotations and mirror images.
BASE_HAT = ((0, 0, 1), (0, 0, 2), (0, 1, 0), (0, 1, 5), (1, 0, 2), (1, 0, 3), (1, 0, 4), (1, 0, 5))

RULES = [
    ["H"], [0, 0, "P", 2], [1, 0, "H", 2], [2, 0, "P", 2], [3, 0, "H", 2], [4, 4, "P", 2], [0, 4, "F", 3], [2, 4, "F", 3],
    [4, 1, 3, 2, "F", 0], [8, 3, "H", 0], [9, 2, "P", 0], [10, 2, "H", 0], [11, 4, "P", 2], [12, 0, "H", 2], [13, 0, "F", 3],
    [14, 2, "F", 1], [15, 3, "H", 4], [8, 2, "F", 1], [17, 3, "H", 0], [18, 2, "P", 0], [19, 2, "H", 2], [20, 4, "F", 3],
    [20, 0, "P", 2], [22, 0, "H", 2], [23, 4, "F", 3], [23, 0, "F", 3], [16, 0, "P", 2], [9, 4, 0, 2, "T", 2], [4, 0, "F", 3],
]


def hex_point(x, y):
    return x + 0.5 * y, HR3 * y


HAT_OUTLINE = [hex_point(*p) for p in [(0, 0), (-1, -1), (0, -2), (2, -2), (2, -1), (4, -2), (5, -1), (4, 0), (3, 0), (2, 2), (0, 3), (0, 2), (-1, 2)]]


def multiply(a, b):
    return (a[0] * b[0] + a[1] * b[3], a[0] * b[1] + a[1] * b[4], a[0] * b[2] + a[1] * b[5] + a[2],
            a[3] * b[0] + a[4] * b[3], a[3] * b[1] + a[4] * b[4], a[3] * b[2] + a[4] * b[5] + a[5])


def inverse(t):
    det = t[0] * t[4] - t[1] * t[3]
    return (t[4] / det, -t[1] / det, (t[1] * t[5] - t[2] * t[4]) / det,
            -t[3] / det, t[0] / det, (t[2] * t[3] - t[0] * t[5]) / det)


def translation(x, y):
    return (1.0, 0.0, x, 0.0, 1.0, y)


def rotation(angle):
    c, s = math.cos(angle), math.sin(angle)
    return (c, -s, 0.0, s, c, 0.0)


def apply(t, p):
    return t[0] * p[0] + t[1] * p[1] + t[2], t[3] * p[0] + t[4] * p[1] + t[5]


def add(p, q):
    return p[0] + q[0], p[1] + q[1]


def subtract(p, q):
    return p[0] - q[0], p[1] - q[1]


def rotate_about(p, angle):
    return multiply(translation(*p), multiply(rotation(angle), translation(-p[0], -p[1])))


def match_segment(p, q):
    return (q[0] - p[0], p[1] - q[1], p[0], q[1] - p[1], q[0] - p[0], p[1])


def match_two(p1, q1, p2, q2):
    return multiply(match_segment(p2, q2), inverse(match_segment(p1, q1)))


def intersect(p1, q1, p2, q2):
    d = (q2[1] - p2[1]) * (q1[0] - p1[0]) - (q2[0] - p2[0]) * (q1[1] - p1[1])
    u = ((q2[0] - p2[0]) * (p1[1] - p2[1]) - (q2[1] - p2[1]) * (p1[0] - p2[0])) / d
    return p1[0] + u * (q1[0] - p1[0]), p1[1] + u * (q1[1] - p1[1])


class Metatile:
    """A cluster of transformed children. A child with geometry None is a single hat."""

    def __init__(self, shape):
        self.shape = shape
        self.children = []

    def add(self, transform, geometry):
        self.children.append((transform, geometry))

    def point(self, child, vertex):
        transform, geometry = self.children[child]
        return apply(transform, geometry.shape[vertex])

    def recentre(self):
        cx = sum(p[0] for p in self.shape) / len(self.shape)
        cy = sum(p[1] for p in self.shape) / len(self.shape)
        self.shape = [(x - cx, y - cy) for x, y in self.shape]
        shift = translation(-cx, -cy)
        self.children = [(multiply(shift, t), g) for t, g in self.children]

    def hats(self, transform=IDENTITY):
        for child, geometry in self.children:
            placed = multiply(transform, child)
            if geometry is None:
                yield placed
            else:
                yield from geometry.hats(placed)


def initial_metatiles():
    half = (0.5, 0.0, 0.0, 0.0, 0.5, 0.0)

    h = Metatile([(0, 0), (4, 0), (4.5, HR3), (2.5, 5 * HR3), (1.5, 5 * HR3), (-0.5, HR3)])
    s = h.shape
    h.add(match_two(HAT_OUTLINE[5], HAT_OUTLINE[7], s[5], s[0]), None)
    h.add(match_two(HAT_OUTLINE[9], HAT_OUTLINE[11], s[1], s[2]), None)
    h.add(match_two(HAT_OUTLINE[5], HAT_OUTLINE[7], s[3], s[4]), None)
    h.add(multiply(translation(2.5, HR3), multiply((-0.5, -HR3, 0, HR3, -0.5, 0), (0.5, 0, 0, 0, -0.5, 0))), None)

    t = Metatile([(0, 0), (3, 0), (1.5, 3 * HR3)])
    t.add((0.5, 0, 0.5, 0, 0.5, HR3), None)

    p = Metatile([(0, 0), (4, 0), (3, 2 * HR3), (-1, 2 * HR3)])
    f = Metatile([(0, 0), (3, 0), (3.5, HR3), (3, 2 * HR3), (-1, 2 * HR3)])
    for meta in (p, f):
        meta.add((0.5, 0, 1.5, 0, 0.5, HR3), None)
        meta.add(multiply(translation(0, 2 * HR3), multiply((0.5, HR3, 0, -HR3, 0.5, 0), half)), None)

    return {"H": h, "T": t, "P": p, "F": f}


def build_patch(shapes):
    patch = Metatile([])
    for rule in RULES:
        if len(rule) == 1:
            patch.add(IDENTITY, shapes[rule[0]])
            continue
        if len(rule) == 4:
            transform, geometry = patch.children[rule[0]]
            polygon = geometry.shape
            first = apply(transform, polygon[(rule[1] + 1) % len(polygon)])
            second = apply(transform, polygon[rule[1]])
        else:
            first = patch.point(rule[2], rule[3])
            second = patch.point(rule[0], rule[1])
        new_shape = shapes[rule[-2]]
        polygon = new_shape.shape
        edge = rule[-1]
        patch.add(match_two(polygon[edge], polygon[(edge + 1) % len(polygon)], first, second), new_shape)
    return patch


def next_metatiles(patch):
    bps1 = patch.point(8, 2)
    bps2 = patch.point(21, 2)
    rbps = apply(rotate_about(bps1, -2 * math.pi / 3), bps2)
    p72 = patch.point(7, 2)
    p252 = patch.point(25, 2)
    llc = intersect(bps1, rbps, patch.point(6, 2), p72)
    w = subtract(patch.point(6, 2), llc)

    h_outline = [llc, bps1]
    w = apply(rotation(-math.pi / 3), w)
    h_outline.append(add(h_outline[1], w))
    h_outline.append(patch.point(14, 2))
    w = apply(rotation(-math.pi / 3), w)
    h_outline.append(subtract(h_outline[3], w))
    h_outline.append(patch.point(6, 2))

    p_outline = [p72, add(p72, subtract(bps1, llc)), bps1, llc]
    f_outline = [bps2, patch.point(24, 2), patch.point(25, 0), p252, add(p252, subtract(llc, bps1))]
    aaa = h_outline[2]
    bbb = add(h_outline[1], subtract(h_outline[4], h_outline[5]))
    ccc = apply(rotate_about(bbb, -math.pi / 3), aaa)

    members = {
        "H": (h_outline, [0, 9, 16, 27, 26, 6, 1, 8, 10, 15]),
        "T": ([bbb, ccc, aaa], [11]),
        "P": (p_outline, [7, 2, 3, 4, 28]),
        "F": (f_outline, [21, 20, 22, 23, 24, 25]),
    }
    result = {}
    for name, (outline, children) in members.items():
        meta = Metatile(outline)
        for child in children:
            meta.add(*patch.children[child])
        meta.recentre()
        result[name] = meta
    return result


def kite_centroid(kite):
    points = Kite(*kite).get_coordinates()
    return sum(p[0] for p in points) / 4, sum(p[1] for p in points) / 4


KITE_OFFSETS = [kite_centroid((0, 0, z)) for z in range(6)]


def inside(point, polygon):
    x, y = point
    crossing = False
    for (x1, y1), (x2, y2) in zip(polygon, polygon[1:] + polygon[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            crossing = not crossing
    return crossing


def to_project_frame():
    """Finds the similarity placing HAT_OUTLINE exactly over BASE_HAT."""
    centroids = [kite_centroid(k) for k in BASE_HAT]
    corners = [p for k in BASE_HAT for p in Kite(*k).get_coordinates()]
    for step in range(12):
        for mirror in (1, -1):
            turn = multiply(rotation(step * math.pi / 6), (1 / 3, 0, 0, 0, mirror / 3, 0))
            turned = [apply(turn, p) for p in HAT_OUTLINE]
            for corner in corners:
                shift = subtract(corner, turned[0])
                outline = [add(p, shift) for p in turned]
                on_corners = all(min(math.dist(p, c) for c in corners) < 1e-9 for p in outline)
                if on_corners and all(inside(c, outline) for c in centroids):
                    return multiply(translation(*shift), turn)
    raise RuntimeError("Could not align the hat outline with BASE_HAT.")


def snap(point, tolerance=1e-6):
    """Converts a point at a kite's centroid into that kite's (x, y, z)."""
    for z, (offset_x, offset_y) in enumerate(KITE_OFFSETS):
        px, py = point[0] - offset_x, point[1] - offset_y
        x, y = round(px), round((py - px / SQ3) * SQ3 / 2)
        if abs(px - x) < tolerance and abs(py - (x / SQ3 + 2 * y / SQ3)) < tolerance:
            return x, y, z
    raise ValueError(f"Point {point} is not on the kite grid.")


@lru_cache(maxsize=4)
def generate_full(level=DEFAULT_LEVEL):
    """Returns every hat of a level-N H metatile as an array of shape (hats, 8, 3)."""
    tiles = initial_metatiles()
    for _ in range(level - 1):
        tiles = next_metatiles(build_patch(tiles))

    from_outline = to_project_frame()
    to_outline = inverse(from_outline)
    centroids = [kite_centroid(k) for k in BASE_HAT]
    # Hats sit at half scale in the metatiles, so a scale of 2 brings them back to BASE_HAT's size.
    frame = (2 * from_outline[0], 2 * from_outline[1], 0.0, 2 * from_outline[3], 2 * from_outline[4], 0.0)
    placements = [multiply(multiply(frame, t), to_outline) for t in tiles["H"].hats()]

    shift = grid_shift(placements[0], centroids)
    return np.array([[snap(add(apply(placement, c), shift)) for c in centroids] for placement in placements], dtype=np.int32)


def grid_shift(placement, centroids):
    """Finds a shift that puts every kite of one placed hat onto the kite grid."""
    points = [apply(placement, c) for c in centroids]
    px, py = points[0]
    x, y = round(px), round((py - px / SQ3) * SQ3 / 2)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for z in range(6):
                shift = subtract(kite_centroid((x + dx, y + dy, z)), points[0])
                if all(is_on_grid(add(p, shift)) for p in points):
                    return shift
    raise ValueError("Tiling could not be aligned with the kite grid.")


def is_on_grid(point):
    try:
        snap(point)
    except ValueError:
        return False
    return True


def hat_centers(hats):
    """Returns the Cartesian center of each hat, for an array of shape (hats, 8, 3)."""
    offsets = np.array(KITE_OFFSETS)[hats[..., 2]]
    x = hats[..., 0] + offsets[..., 0]
    y = hats[..., 0] / SQ3 + hats[..., 1] * 2 / SQ3 + offsets[..., 1]
    return np.stack((x.mean(axis=1), y.mean(axis=1)), axis=1)


def recenter(hats, anchor, turns):
    """Moves anchor's hexagon to the origin, then rotates the tiling by turns of 60 degrees."""
    x = hats[..., 0] - hats[anchor, 0, 0]
    y = hats[..., 1] - hats[anchor, 0, 1]
    z = hats[..., 2]
    for _ in range(turns):
        x, y = -y, x + y
    return np.stack((x, y, (z + turns) % 6), axis=-1)


@lru_cache(maxsize=8)
def interior_hats(level=DEFAULT_LEVEL, hat_count=MAX_MESSAGE_BYTES):
    """Returns the hats far enough from the tiling's edge for a full patch to stay inside, even after a key move."""
    full = generate_full(level)
    cells, kites_in_cell = np.unique(full[..., :2].reshape(-1, 2), axis=0, return_counts=True)
    open_cells = cells[kites_in_cell < 6]
    edge = np.stack((open_cells[:, 0], open_cells[:, 0] / SQ3 + open_cells[:, 1] * 2 / SQ3), axis=1)
    patch_radius = math.sqrt(hat_count * HAT_AREA / math.pi)
    clearance = cKDTree(edge).query(hat_centers(full))[0]
    interior = np.flatnonzero(clearance > patch_radius + MOVE_MARGIN)
    if not len(interior):
        raise ValueError(f"A level {level} tiling is too small for a patch of {hat_count} hats.")
    return interior.tolist()


def center_outward(hats):
    """Returns hat indexes from nearest the origin to farthest."""
    # Rounding keeps tied distances in the same order in the browser app.
    return np.argsort(np.round(np.hypot(*hat_centers(hats).T), 6), kind="stable")


def generate_tiling(seed, level=DEFAULT_LEVEL):
    """Returns the whole tiling centered on a hat chosen by seed. The same seed gives the same tiling."""
    rng = random.Random(seed)
    return recenter(generate_full(level), int(rng.choice(interior_hats(level))), rng.randrange(6))


def generate(seed, hat_count=575, level=DEFAULT_LEVEL):
    """Returns the hat_count hats nearest the center of the tiling chosen by seed."""
    hats = generate_tiling(seed, level)
    return [[tuple(kite) for kite in hat] for hat in hats[center_outward(hats)[:hat_count]].tolist()]
