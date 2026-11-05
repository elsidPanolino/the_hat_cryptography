import json
import random
import string
from pathlib import Path

import pytest

from tht import process
from tht import process_previous
from tht.data import data_list
from tht.sort import sort_data
from tht.utils import binary_to_string, byte_to_enhanced_int, calculate_diffusion, combine_key, string_to_binary, xor_bits

ALPHABET = string.ascii_letters + string.digits
BASELINE = json.loads((Path(__file__).parent / "fixtures" / "baseline.json").read_text(encoding="utf-8"))


def text(rng, length):
    return "".join(rng.choices(ALPHABET, k=length))


def round_trip(cipher, message, key):
    return binary_to_string(cipher.decrypt(cipher.encrypt(message, key), key))


def key_for_tessellation(rng, index):
    while True:
        key = text(rng, 16)
        if byte_to_enhanced_int(combine_key(string_to_binary(key).split(" ")), len(data_list)) == index:
            return key


@pytest.mark.parametrize("cipher", [process, process_previous], ids=["current", "previous"])
@pytest.mark.parametrize("length", [1, 2, 8, 16, 64, 128, 143])
def test_round_trip(cipher, length):
    rng = random.Random(length)
    for _ in range(10):
        message, key = text(rng, length), text(rng, 16)
        assert round_trip(cipher, message, key) == message


@pytest.mark.parametrize("index", range(len(data_list)))
def test_round_trip_on_every_tessellation(index):
    rng = random.Random(index)
    for _ in range(5):
        message, key = text(rng, 64), key_for_tessellation(rng, index)
        assert round_trip(process, message, key) == message


@pytest.mark.parametrize("message", ["a\x00b", "\x00z", "\xe9 \xff!", "same same same"])
def test_message_bytes(message):
    assert round_trip(process, message, "cIaAVLfFcfFIQIzq") == message


@pytest.mark.parametrize("key", ["k", "ab", "\x00key", "a" * 64])
def test_key_lengths(key):
    assert round_trip(process, "Hello World", key) == "Hello World"


def test_decrypting_with_wrong_key_does_not_recover_message():
    ciphertext = process.encrypt("Hello World", "cIaAVLfFcfFIQIzq")
    assert binary_to_string(process.decrypt(ciphertext, "cIaAVLfFcfFIQIzr")) != "Hello World"


@pytest.mark.parametrize("message, key", [("", "key"), ("message", ""), ("€", "key"), ("message", "€"), ("end\xf0", "key")])
def test_rejected_input(message, key):
    with pytest.raises(ValueError):
        process.encrypt(message, key)


def test_every_accepted_long_message_round_trips():
    rng = random.Random(7)
    accepted = rejected = 0
    for length in (160, 230, 300, 400, 500, 600):
        for _ in range(15):
            message, key = text(rng, length), text(rng, 16)
            try:
                ciphertext = process.encrypt(message, key)
            except ValueError:
                rejected += 1
                continue
            accepted += 1
            assert binary_to_string(process.decrypt(ciphertext, key)) == message
    assert accepted and rejected


def test_143_bytes_fit_every_tessellation_and_move():
    capacities = []
    for data in data_list:
        hats = sort_data(data)
        for basis in range(256):
            covered = {kite for hat in process.transform(f"{basis:08b}", data) for kite in hat}
            capacity = next((i for i, hat in enumerate(hats) if not all(kite in covered for kite in hat)), len(hats))
            capacities.append(capacity)
    assert min(capacities) == 143


def test_previous_cipher_matches_baseline():
    for case in BASELINE["previous"]:
        assert process_previous.encrypt(case["message"], case["key"]) == case["cipher"]


def test_current_cipher_changes_only_for_keys_with_dropped_shifts():
    unchanged = 0
    for case in BASELINE["current"]:
        key_bin = string_to_binary(case["key"]).split(" ")
        mask = xor_bits(string_to_binary(case["message"]).split(" "), process.one_distributor, exclude_last=False)
        diffuser = calculate_diffusion(xor_bits(mask, key_bin))
        basis = xor_bits(combine_key(key_bin), diffuser, exclude_last=False)[0]
        if "00" not in (basis[2:4], basis[4:6]):
            unchanged += 1
            assert process.encrypt(case["message"], case["key"]) == case["cipher"]
    assert unchanged
