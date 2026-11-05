from math import log2

import numpy as np
from scipy.stats import chisquare


def cipher_bytes(binary_string, without_zero=False):
    values = [int(byte, 2) for byte in binary_string.split()]
    if without_zero:
        values = [value for value in values if value != 0]
    return values


def byte_counts(values):
    counts = np.zeros(256, dtype=int)
    for value in values:
        counts[value] += 1
    return counts


def entropy(values):
    counts = byte_counts(values)
    probabilities = counts[counts > 0] / len(values)
    return float(-sum(p * log2(p) for p in probabilities))


def chi_square_uniform(values, categories=range(256)):
    # Byte values that never appear must still count, or the output looks more uniform than it is.
    observed = byte_counts(values)[list(categories)]
    statistic, p_value = chisquare(observed)
    return float(statistic), float(p_value)


def bit_difference_percent(first, second):
    # Ciphertexts differ in length once trailing zeros are removed, so the shorter one is padded with zeros.
    length = max(len(first), len(second))
    first = first + [0] * (length - len(first))
    second = second + [0] * (length - len(second))
    different = sum((a ^ b).bit_count() for a, b in zip(first, second))
    return different / (length * 8) * 100


def frequency_correlation(plaintext, values):
    plain_counts = byte_counts(plaintext.encode("latin-1"))
    return float(np.corrcoef(plain_counts, byte_counts(values))[0, 1])


def flip_bit(text, index, bit):
    return text[:index] + chr(ord(text[index]) ^ (1 << bit)) + text[index + 1:]
