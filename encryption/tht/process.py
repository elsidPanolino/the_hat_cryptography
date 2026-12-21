"""THT encrypt and decrypt. The overview page (index.html) walks through the same steps in plain language."""
import hashlib

from tht.data import data_list
from tht.tessellation import Tessellation, generated_tessellation
from tht.tessellator import MAX_MESSAGE_BYTES
from tht.utils import string_to_binary, xor_bits, remove_trailing_zeros, calculate_diffusion, byte_to_enhanced_int, combine_key

# The "mask" on the pages: XORed into every byte to flip its first 4 bits.
one_distributor = "11110000"
STORED_TESSELLATIONS = [Tessellation(hats) for hats in data_list]


def validate_input(message, key, source):
    if not message or not key:
        raise ValueError("Message and key must not be empty.")
    if source == "generated" and len(message) > MAX_MESSAGE_BYTES:
        raise ValueError(f"Messages can be up to {MAX_MESSAGE_BYTES} characters.")
    if any(ord(char) > 255 for char in message + key):
        raise ValueError("Message and key can only use characters up to code 255.")
    if ord(message[-1]) == int(one_distributor, 2):
        # This last byte becomes 00000000, which decrypt treats as padding.
        raise ValueError(f"A message cannot end with {chr(int(one_distributor, 2))!r}.")


def select_tessellation(key, key_bin, source):
    """Picks the tiling from the key alone: its SHA-256 hash by default, or one of the 5 stored tilings."""
    if source not in ("generated", "stored"):
        raise ValueError(f"Unknown tiling source: {source}")
    if source == "generated":
        return generated_tessellation(int.from_bytes(hashlib.sha256(key.encode("utf-8")).digest(), "big"))
    return STORED_TESSELLATIONS[byte_to_enhanced_int(combine_key(key_bin), len(STORED_TESSELLATIONS))]


def key_basis_for(data, key_bin):
    """Returns the key basis: the folded key XOR the scrambled count of 1s. It decides the move."""
    return xor_bits(combine_key(key_bin), calculate_diffusion(data), exclude_last=False)[0]


def encrypt(message, key, source="generated"):
    """Returns the ciphertext as space-separated binary bytes."""
    validate_input(message, key, source)
    message_bin = xor_bits(string_to_binary(message).split(" "), one_distributor, exclude_last=False)
    key_bin = string_to_binary(key).split(" ")
    xor = xor_bits(message_bin, key_bin)

    tessellation = select_tessellation(key, key_bin, source)
    ones = tessellation.write(xor)
    cipher_text = " ".join(tessellation.moved(key_basis_for(xor, key_bin)).read(ones))

    # Every 1 bit must land on a kite the moved tessellation still covers.
    if cipher_text.count("1") != sum(byte.count("1") for byte in xor):
        raise ValueError("Message is too long for this key.")

    return remove_trailing_zeros(cipher_text)


def decrypt(cipher, key, source="generated"):
    """Returns the message as space-separated binary bytes. Use binary_to_string for text."""
    cipher_bin = cipher.split(" ")
    key_bin = string_to_binary(key).split(" ")

    tessellation = select_tessellation(key, key_bin, source)
    ones = tessellation.moved(key_basis_for(cipher_bin, key_bin)).write(cipher_bin)
    original = remove_trailing_zeros(" ".join(tessellation.read(ones))).split(" ")

    # Padding was removed above. Trimming again here would also drop a message's own trailing \x00 characters.
    xor = xor_bits(xor_bits(original, key_bin), one_distributor, exclude_last=False)
    return " ".join(xor)

