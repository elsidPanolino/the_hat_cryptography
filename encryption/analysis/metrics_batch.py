import argparse
import csv
import random
import string
from functools import partial
from pathlib import Path
from types import SimpleNamespace

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from tht import process
from tht import process_previous
from analysis.metrics import bit_difference_percent, byte_counts, chi_square_uniform, cipher_bytes, entropy, flip_bit, frequency_correlation
from tht.utils import binary_to_string

GENERATED = SimpleNamespace(encrypt=partial(process.encrypt, source="generated"), decrypt=partial(process.decrypt, source="generated"))
CIPHERS = {"current": process, "previous": process_previous, "generated": GENERATED}
PLAINTEXTS = ["Hello World", "Hello Maverick", "PSU 2024-2025", "The Hat"]
ALPHABET = string.ascii_letters + string.digits
KEY_LENGTH = 16
ROOT = Path(__file__).resolve().parent.parent
SUMMARY_FIELDS = ["test", "plaintext", "runs", "round_trip_percent", "mean_entropy", "mean_cipher_bytes", "mean_nonzero_bytes",
                  "key_avalanche_percent", "plaintext_avalanche_percent", "mean_correlation",
                  "chi_square_all_bytes", "p_all_bytes", "chi_square_nonzero", "p_nonzero"]


def random_key():
    return "".join(random.choices(ALPHABET, k=KEY_LENGTH))


def run_test(cipher, number, plaintext, runs):
    entropies, sizes, nonzero_sizes, key_avalanche, plaintext_avalanche, correlations = [], [], [], [], [], []
    passed = 0
    all_bytes, nonzero_bytes = [], []

    for _ in range(runs):
        key = random_key()
        ciphertext = cipher.encrypt(plaintext, key)
        values = cipher_bytes(ciphertext)
        nonzero = cipher_bytes(ciphertext, without_zero=True)

        passed += binary_to_string(cipher.decrypt(ciphertext, key)) == plaintext
        entropies.append(entropy(nonzero))
        sizes.append(len(values))
        nonzero_sizes.append(len(nonzero))
        correlations.append(frequency_correlation(plaintext, nonzero))
        all_bytes += values
        nonzero_bytes += nonzero

        other_key = flip_bit(key, random.randrange(KEY_LENGTH), random.randrange(7))
        key_avalanche.append(bit_difference_percent(values, cipher_bytes(cipher.encrypt(plaintext, other_key))))

        other_text = flip_bit(plaintext, random.randrange(len(plaintext)), random.randrange(7))
        plaintext_avalanche.append(bit_difference_percent(values, cipher_bytes(cipher.encrypt(other_text, key))))

    chi_all, p_all = chi_square_uniform(all_bytes)
    chi_nonzero, p_nonzero = chi_square_uniform(nonzero_bytes, range(1, 256))
    summary = {
        "test": number, "plaintext": plaintext, "runs": runs, "round_trip_percent": passed / runs * 100,
        "mean_entropy": np.mean(entropies), "mean_cipher_bytes": np.mean(sizes), "mean_nonzero_bytes": np.mean(nonzero_sizes),
        "key_avalanche_percent": np.mean(key_avalanche), "plaintext_avalanche_percent": np.mean(plaintext_avalanche),
        "mean_correlation": np.mean(correlations), "chi_square_all_bytes": chi_all, "p_all_bytes": p_all,
        "chi_square_nonzero": chi_nonzero, "p_nonzero": p_nonzero,
    }
    return summary, byte_counts(nonzero_bytes)


def save_frequency(folder, number, counts):
    frequency = counts / counts.sum()
    with open(folder / f"test_{number}_frequency.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Byte", "Normalized Frequency"])
        for value, share in enumerate(frequency):
            writer.writerow([f"{value:02X}", f"{share:.6f}"])

    plt.figure(figsize=(12, 5))
    plt.bar(range(256), frequency, width=1)
    plt.xlabel("Byte value")
    plt.ylabel("Normalized frequency")
    plt.title(f"Ciphertext byte frequency, zero bytes removed, test {number}")
    plt.tight_layout()
    plt.savefig(folder / f"test_{number}_frequency.png", dpi=120, metadata={"Software": None})
    plt.close()


def main():
    parser = argparse.ArgumentParser(description="Measure cipher quality on the thesis test plaintexts.")
    parser.add_argument("--cipher", choices=CIPHERS, default="current")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--runs", type=int, default=100)
    args = parser.parse_args()

    random.seed(args.seed)
    folder = ROOT / "results" / args.cipher
    folder.mkdir(parents=True, exist_ok=True)

    rows = []
    for number, plaintext in enumerate(PLAINTEXTS, 1):
        summary, counts = run_test(CIPHERS[args.cipher], number, plaintext, args.runs)
        save_frequency(folder, number, counts)
        rows.append({field: f"{value:.6f}" if isinstance(value, (float, np.floating)) else value for field, value in summary.items()})
        print(rows[-1])

    with open(folder / "summary.csv", "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved results to {folder}")


if __name__ == "__main__":
    main()
