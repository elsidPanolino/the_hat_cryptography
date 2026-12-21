import json
import random
import string
from pathlib import Path

import pytest

from tht import process
from tht import process_previous
from tht.data import data_list
from tht.tessellation import Tessellation, generated_tessellation
from tht.tessellator import MAX_MESSAGE_BYTES
from tht.utils import binary_to_string, byte_to_enhanced_int, calculate_diffusion, combine_key, string_to_binary, xor_bits

ALPHABET = string.ascii_letters + string.digits
FIXTURES = Path(__file__).parent / "fixtures"
BASELINE = json.loads((FIXTURES / "baseline.json").read_text(encoding="utf-8"))
OUTPUT = json.loads((FIXTURES / "cipher_output.json").read_text(encoding="utf-8"))


def text(rng, length):
    return "".join(rng.choices(ALPHABET, k=length))


def round_trip(cipher, message, key):
    return binary_to_string(cipher.decrypt(cipher.encrypt(message, key), key))


def stored_round_trip(message, key):
    return binary_to_string(process.decrypt(process.encrypt(message, key, "stored"), key, "stored"))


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
        assert stored_round_trip(message, key) == message


@pytest.mark.parametrize("message", ["a\x00b", "\x00z", "\xe9 \xff!", "same same same"])
def test_message_bytes(message):
    assert round_trip(process, message, "cIaAVLfFcfFIQIzq") == message


@pytest.mark.parametrize("source", ["generated", "stored"])
@pytest.mark.parametrize("message", ["end\x00", "\x00", "two\x00\x00", "\x00\x00\x00"])
def test_trailing_null_characters_survive(message, source):
    assert binary_to_string(process.decrypt(process.encrypt(message, "key123", source), "key123", source)) == message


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


def test_every_accepted_long_stored_message_round_trips():
    rng = random.Random(7)
    accepted = rejected = 0
    for length in (160, 230, 300, 400, 500, 600):
        for _ in range(15):
            message, key = text(rng, length), text(rng, 16)
            try:
                ciphertext = process.encrypt(message, key, "stored")
            except ValueError:
                rejected += 1
                continue
            accepted += 1
            assert binary_to_string(process.decrypt(ciphertext, key, "stored")) == message
    assert accepted and rejected


@pytest.mark.parametrize("length", [600, 1000, 5000, MAX_MESSAGE_BYTES])
def test_long_messages_round_trip(length):
    rng = random.Random(length)
    for _ in range(6):
        message, key = text(rng, length), text(rng, 16)
        assert round_trip(process, message, key) == message


def test_messages_over_the_limit_are_rejected():
    with pytest.raises(ValueError):
        process.encrypt("x" * (MAX_MESSAGE_BYTES + 1), "key")


def test_generated_tiling_covers_the_longest_message_after_any_extreme_move():
    tiling = generated_tessellation(1)
    message_kites = {kite for hat in tiling.ordered_hats(MAX_MESSAGE_BYTES) for kite in hat}
    for basis in ("01010100", "11111100", "01011111", "11010111", "01110100", "11011111"):
        covered = {tuple(kite) for kite in tiling.moved(basis).array.reshape(-1, 3).tolist()}
        assert message_kites <= covered


def test_143_bytes_fit_every_tessellation_and_move():
    capacities = []
    for hats in data_list:
        tessellation = Tessellation(hats)
        capacities += [tessellation.covered_hats(tessellation.moved(f"{basis:08b}")) for basis in range(256)]
    assert min(capacities) == 143


def test_rewrite_keeps_ciphertext_identical():
    for case in OUTPUT:
        assert process.encrypt(case["message"], case["key"], "stored") == case["cipher"]


@pytest.mark.parametrize("length", [1, 16, 64, 128])
def test_round_trip_on_generated_tessellations(length):
    rng = random.Random(length)
    for _ in range(25):
        message, key = text(rng, length), text(rng, 16)
        assert binary_to_string(process.decrypt(process.encrypt(message, key, "generated"), key, "generated")) == message


def test_generated_tiling_depends_on_the_key():
    message = "Hello World"
    assert process.encrypt(message, "cIaAVLfFcfFIQIzq", "generated") != process.encrypt(message, "cIaAVLfFcfFIQIzr", "generated")


def test_tessellator_is_the_default():
    assert process.encrypt("Hello World", "key") == process.encrypt("Hello World", "key", "generated")


def test_stored_tilings_still_round_trip():
    ciphertext = process.encrypt("Hello World", "cIaAVLfFcfFIQIzq", "stored")
    assert binary_to_string(process.decrypt(ciphertext, "cIaAVLfFcfFIQIzq", "stored")) == "Hello World"


def test_unknown_source_is_rejected():
    with pytest.raises(ValueError):
        process.encrypt("Hello World", "key", "other")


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
            assert process.encrypt(case["message"], case["key"], "stored") == case["cipher"]
    assert unchanged
