from functools import cached_property, lru_cache

from tht.hat import rotate
from tht.sort import sort_data
from tht.tessellator import generate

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


@lru_cache(maxsize=64)
def generated_tessellation(seed, hat_count=575):
    return Tessellation(generate(seed, hat_count))
