from functools import cached_property, lru_cache

import numpy as np

from tht.hat import rotate
from tht.sort import sort_data
from tht.tessellator import center_outward, generate_tiling

# Kites are (x, y, z): x and y name a hexagon on a triangular grid, and z (0-5) names which sixth of it the kite fills.
# Bit pairs 0-1, 2-3 and 4-5 of the key basis each pick a step of 1 or 2 hexagons along one of the grid's 3 axes.
AXIS_SHIFTS = {
    0: {"00": (1, 0), "01": (2, 0), "10": (-1, 0), "11": (-2, 0)},
    2: {"00": (0, 1), "01": (0, 2), "10": (0, -1), "11": (0, -2)},
    4: {"00": (-1, 1), "01": (-2, 2), "10": (1, -1), "11": (2, -2)},
}


def shift_for(key_basis):
    x = sum(AXIS_SHIFTS[start][key_basis[start:start + 2]][0] for start in AXIS_SHIFTS)
    y = sum(AXIS_SHIFTS[start][key_basis[start:start + 2]][1] for start in AXIS_SHIFTS)
    return x, y


def rotation_for(key_basis):
    """Returns 0-4, meaning a rotation of 60 to 300 degrees. A move never rotates by 0 degrees."""
    return (int(key_basis, 2) + int(key_basis[6:8], 2)) % 5


class Tessellation:
    """A set of hats, each a list of 8 (x, y, z) kites, read in center-outward order."""

    def __init__(self, hats):
        self.hats = [[tuple(kite) for kite in hat] for hat in hats]
        self._moved = {}

    @cached_property
    def ordered(self):
        return sort_data(self.hats)

    @cached_property
    def kites(self):
        return [kite for hat in self.ordered for kite in hat]

    @cached_property
    def kite_set(self):
        return set(self.kites)

    def moved(self, key_basis):
        """Returns this tessellation shifted and rotated by a key basis. Each move is computed once."""
        if key_basis not in self._moved:
            x, y = shift_for(key_basis)
            shifted = [[(a + x, b + y, c) for a, b, c in hat] for hat in self.hats]
            self._moved[key_basis] = Tessellation(rotate(shifted, rotation_for(key_basis)))
        return self._moved[key_basis]

    def write(self, data):
        """Stores bytes on the kites and returns the set of kites holding a 1."""
        bits = "".join(data)
        return {kite for kite, bit in zip(self.kites, bits) if bit == "1"}

    def read(self, ones):
        """Reads one byte from each hat, using the set of kites holding a 1."""
        return ["".join("1" if kite in ones else "0" for kite in hat) for hat in self.ordered]

    def covered_hats(self, other):
        """Returns how many hats in reading order have every kite inside the other tessellation."""
        for index, hat in enumerate(self.ordered):
            if not other.kite_set.issuperset(hat):
                return index
        return len(self.ordered)


class OpenTessellation:
    """A whole generated tiling. It stores only as much of a message as it needs, nearest the center first."""

    READ_CHUNK = 1024

    def __init__(self, hats):
        self.array = hats
        self._moved = {}

    @cached_property
    def order(self):
        return center_outward(self.array)

    def ordered_hats(self, count, start=0):
        hats = self.array[self.order[start:start + count]].tolist()
        return [[tuple(kite) for kite in hat] for hat in hats]

    def moved(self, key_basis):
        if key_basis not in self._moved:
            shift_x, shift_y = shift_for(key_basis)
            index = rotation_for(key_basis)
            x, y = self.array[..., 0] + shift_x, self.array[..., 1] + shift_y
            turned = ((-y, x + y), (-x - y, x), (-x, -y), (y, -x - y), (x + y, -x))[index]
            self._moved[key_basis] = OpenTessellation(np.stack((*turned, (self.array[..., 2] + index + 1) % 6), axis=-1))
        return self._moved[key_basis]

    def write(self, data):
        bits = "".join(data)
        kites = (kite for hat in self.ordered_hats(len(data)) for kite in hat)
        return {kite for kite, bit in zip(kites, bits) if bit == "1"}

    def read(self, ones):
        """Reads hats from the center outward, stopping once every 1 has been found."""
        data, found, start = [], 0, 0
        while found < len(ones) and start < len(self.array):
            for hat in self.ordered_hats(self.READ_CHUNK, start):
                data.append("".join("1" if kite in ones else "0" for kite in hat))
                found += data[-1].count("1")
                if found == len(ones):
                    break
            start += self.READ_CHUNK
        return data


@lru_cache(maxsize=16)
def generated_tessellation(seed):
    return OpenTessellation(generate_tiling(seed))
