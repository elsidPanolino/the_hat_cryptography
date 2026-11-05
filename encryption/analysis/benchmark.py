import csv
import random
import string
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from numpy.polynomial.polynomial import Polynomial

from tht.process import encrypt, decrypt

KEY = "nUv2pkXTvBbJevEW"
MAX_LENGTH = 199
OUTPUT = Path(__file__).resolve().parent.parent / "results" / "generated"


def test_speed(plaintext):
    lengths, encryption_times, decryption_times = [], [], []

    for length in range(1, MAX_LENGTH + 1):
        message = plaintext[:length]
        start_time = time.perf_counter()
        ciphertext = encrypt(message, KEY)
        encryption_time = time.perf_counter() - start_time

        start_time = time.perf_counter()
        decrypt(ciphertext, KEY)
        decryption_time = time.perf_counter() - start_time

        lengths.append(length)
        encryption_times.append(encryption_time)
        decryption_times.append(decryption_time)
        print(f"Length: {length}, Encryption Time: {encryption_time:.6f}s, Decryption Time: {decryption_time:.6f}s", end="\r")

    print()
    return lengths, encryption_times, decryption_times


def smooth_curve(x, y, degree=5):
    curve = Polynomial.fit(x, y, degree)
    smooth_x = np.linspace(min(x), max(x), 500)
    return smooth_x, curve(smooth_x)


def save_csv(lengths, encryption_times, decryption_times):
    with open(OUTPUT / "encryption_decryption_speeds.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Plaintext Length", "Encryption Time", "Decryption Time"])
        writer.writerows(zip(lengths, encryption_times, decryption_times))


def save_plot(lengths, encryption_times, decryption_times):
    plt.figure(figsize=(12, 6))
    plt.plot(lengths, encryption_times, label="Encryption", linestyle="--", color="blue", alpha=0.5)
    plt.plot(lengths, decryption_times, label="Decryption", linestyle="--", color="orange", alpha=0.5)
    plt.plot(*smooth_curve(lengths, encryption_times), label="Encryption, smoothed", color="blue")
    plt.plot(*smooth_curve(lengths, decryption_times), label="Decryption, smoothed", color="orange")
    plt.xlabel("Plaintext length")
    plt.ylabel("Time (seconds)")
    plt.title("Encryption and decryption speed")
    plt.legend()
    plt.grid(True)
    plt.savefig(OUTPUT / "encryption_decryption_speeds.png", dpi=120)
    plt.close()


def main():
    random.seed(1)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    plaintext = "".join(random.choices(string.ascii_letters + string.digits, k=MAX_LENGTH))
    results = test_speed(plaintext)
    save_csv(*results)
    save_plot(*results)
    print(f"Results saved to {OUTPUT}")


if __name__ == "__main__":
    main()
