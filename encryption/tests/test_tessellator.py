import numpy as np
import pytest

from tht import tessellator
from tht.data import data_list


def shape(hat):
    x, y = min(kite[:2] for kite in hat)
    return tuple(sorted((a - x, b - y, c) for a, b, c in hat))


STORED_SHAPES = {shape(hat) for hats in data_list for hat in hats}


@pytest.mark.parametrize("level, count", [(2, 25), (3, 169), (4, 1156), (5, 7921)])
def test_level_sizes_have_no_overlapping_kites(level, count):
    hats = tessellator.generate_full(level)
    assert len(hats) == count
    assert len(np.unique(hats.reshape(-1, 3), axis=0)) == count * 8


def test_every_hat_is_one_of_the_12_stored_orientations():
    shapes = {shape(hat) for hat in tessellator.generate_full(5).tolist()}
    assert len(STORED_SHAPES) == 12 and shapes == STORED_SHAPES


def test_mirrored_hats_match_the_golden_ratio():
    hats = tessellator.generate_full(5).tolist()
    counts = sorted(np.unique([str(shape(hat)) for hat in hats], return_counts=True)[1])
    assert sum(counts[6:]) / sum(counts[:6]) == pytest.approx(((1 + 5 ** 0.5) / 2) ** 4, abs=0.01)


def test_patch_is_repeatable_and_depends_on_the_seed():
    assert tessellator.generate(5) == tessellator.generate(5)
    assert tessellator.generate(5) != tessellator.generate(6)


def test_longer_patches_extend_shorter_ones():
    assert tessellator.generate(5, 2000)[:575] == tessellator.generate(5, 575)


@pytest.mark.parametrize("seed", range(5))
def test_patch_has_no_holes_near_the_center(seed):
    kites = {kite for hat in tessellator.generate(seed) for kite in hat}
    assert all((x, y, z) in kites for x in range(-3, 4) for y in range(-3, 4) for z in range(6))
