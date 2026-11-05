import pytest

from tht import process
from tht.data import data_list
from tht.hat import rotate, translate
from tht.utils import remove_trailing_zeros, xor_bits

SAMPLE = data_list[0][:5]
OPPOSITE = {1: 4, 2: 5, 3: 6}


@pytest.mark.parametrize("position", OPPOSITE)
def test_translate_then_opposite_returns_original(position):
    assert translate(translate(SAMPLE, position), OPPOSITE[position]) == [[tuple(k) for k in hat] for hat in SAMPLE]


def test_six_rotations_return_original():
    rotated = SAMPLE
    for _ in range(6):
        rotated = rotate(rotated, 0)
    assert rotated == [[tuple(k) for k in hat] for hat in SAMPLE]


def test_xor_is_its_own_inverse():
    message, key = ["01000001", "11110000", "00001111"], ["10101010", "01010101"]
    assert xor_bits(xor_bits(message, key, exclude_last=False), key, exclude_last=False) == message


def test_xor_skips_last_byte_by_default():
    assert xor_bits(["00000000", "00000000"], ["11111111"]) == ["11111111", "00000000"]


def test_write_then_read_keeps_every_bit():
    message = ["01000001", "11110000", "00001111", "10000001"]
    written = process.write(data_list[0], message)
    assert remove_trailing_zeros(process.read(data_list[0], written)) == " ".join(message)
