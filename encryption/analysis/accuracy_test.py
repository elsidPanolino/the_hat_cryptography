"""Measures round-trip accuracy on random text and saves every trial and a summary as CSV."""
import argparse
import csv
import random
import string
import time
from collections import defaultdict
from pathlib import Path

from tht import process
from tht.utils import binary_to_string

OUTPUT = Path(__file__).resolve().parent.parent / "results" / "accuracy"
SHORT_LENGTHS = (1, 8, 16, 64, 256, 1000)
LONG_LENGTHS = (5000, 10000)
KEY_LENGTHS = (1, 8, 16, 32, 64)
KEY_ALPHABET = string.ascii_letters + string.digits
WORDS = ("hat tile kite cipher secret message aperiodic pattern never repeats monotile geometry thesis random key "
         "plain text the of and to in a is that for it with on as").split()
TRIAL_FIELDS = ["trial", "source", "text_type", "length", "key_length", "status", "exact_match", "character_accuracy_percent",
                "bit_accuracy_percent", "cipher_bytes", "encrypt_ms", "decrypt_ms", "wrong_key_recovered", "message_start"]
SUMMARY_FIELDS = ["source", "text_type", "length", "trials", "passed", "failed", "rejected", "accuracy_percent",
                  "mean_character_accuracy_percent", "mean_bit_accuracy_percent", "mean_cipher_bytes", "mean_encrypt_ms",
                  "mean_decrypt_ms", "wrong_key_recoveries"]


def random_sentences(rng, length):
    words = []
    while sum(len(word) + 1 for word in words) <= length:
        words.append(rng.choice(WORDS))
    return " ".join(words)[:length]


TEXT_TYPES = {
    "alphanumeric": lambda rng, length: "".join(rng.choices(KEY_ALPHABET, k=length)),
    "printable_ascii": lambda rng, length: "".join(rng.choices(string.printable, k=length)),
    "random_sentences": random_sentences,
    "repeated_character": lambda rng, length: rng.choice(string.printable) * length,
    "all_bytes": lambda rng, length: "".join(map(chr, rng.choices(range(256), k=length))),
}


def bit_accuracy(message, result):
    length = max(len(message), len(result))
    first = message.encode("latin-1").ljust(length, b"\0")
    second = result.encode("latin-1", "replace").ljust(length, b"\0")
    different = sum((a ^ b).bit_count() for a, b in zip(first, second))
    return 100 - different / (length * 8) * 100


def character_accuracy(message, result):
    return sum(a == b for a, b in zip(message, result)) / max(len(message), len(result), 1) * 100


def run_trial(rng, trial, source, text_type, length):
    message = TEXT_TYPES[text_type](rng, length)
    key = "".join(rng.choices(KEY_ALPHABET, k=rng.choice(KEY_LENGTHS)))
    row = dict.fromkeys(TRIAL_FIELDS, "")
    row.update(trial=trial, source=source, text_type=text_type, length=length, key_length=len(key), message_start=ascii(message[:30]))

    start = time.perf_counter()
    try:
        ciphertext = process.encrypt(message, key, source)
    except ValueError:
        row.update(status="rejected", exact_match=False)
        return row
    encrypt_ms = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    result = binary_to_string(process.decrypt(ciphertext, key, source))
    decrypt_ms = (time.perf_counter() - start) * 1000

    position = rng.randrange(len(key))
    wrong_key = key[:position] + chr(ord(key[position]) ^ 1) + key[position + 1:]
    try:
        wrong = binary_to_string(process.decrypt(ciphertext, wrong_key, source))
    except ValueError:
        wrong = None

    row.update(status="pass" if result == message else "fail", exact_match=result == message,
               character_accuracy_percent=round(character_accuracy(message, result), 4), bit_accuracy_percent=round(bit_accuracy(message, result), 4),
               cipher_bytes=len(ciphertext.split()), encrypt_ms=round(encrypt_ms, 3), decrypt_ms=round(decrypt_ms, 3), wrong_key_recovered=wrong == message)
    return row


def mean(rows, field):
    values = [row[field] for row in rows if row[field] != ""]
    return round(sum(values) / len(values), 4) if values else ""


def summarize(rows, source, text_type, length):
    completed = [row for row in rows if row["status"] != "rejected"]
    passed = sum(row["status"] == "pass" for row in rows)
    return {
        "source": source, "text_type": text_type, "length": length, "trials": len(rows), "passed": passed,
        "failed": sum(row["status"] == "fail" for row in rows), "rejected": len(rows) - len(completed),
        "accuracy_percent": round(passed / len(completed) * 100, 4) if completed else "",
        "mean_character_accuracy_percent": mean(completed, "character_accuracy_percent"),
        "mean_bit_accuracy_percent": mean(completed, "bit_accuracy_percent"), "mean_cipher_bytes": mean(completed, "cipher_bytes"),
        "mean_encrypt_ms": mean(completed, "encrypt_ms"), "mean_decrypt_ms": mean(completed, "decrypt_ms"),
        "wrong_key_recoveries": sum(row["wrong_key_recovered"] is True for row in rows),
    }


def plan(short_trials, long_trials):
    for source in ("generated", "stored"):
        for text_type in TEXT_TYPES:
            for length in SHORT_LENGTHS:
                yield source, text_type, length, short_trials
            if source == "generated":
                for length in LONG_LENGTHS:
                    yield source, text_type, length, long_trials


def main():
    parser = argparse.ArgumentParser(description="Test decrypting random text back to the original message.")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--short-trials", type=int, default=100)
    parser.add_argument("--long-trials", type=int, default=20)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    groups, trial = defaultdict(list), 0
    with open(OUTPUT / "accuracy_trials.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=TRIAL_FIELDS)
        writer.writeheader()
        for source, text_type, length, trials in plan(args.short_trials, args.long_trials):
            for _ in range(trials):
                trial += 1
                row = run_trial(rng, trial, source, text_type, length)
                writer.writerow(row)
                groups[source, text_type, length].append(row)
            file.flush()
            print(source, text_type, length, summarize(groups[source, text_type, length], source, text_type, length)["accuracy_percent"], flush=True)

    summary = [summarize(rows, *group) for group, rows in groups.items()]
    for source in ("generated", "stored"):
        rows = [row for group, values in groups.items() if group[0] == source for row in values]
        summary.append(summarize(rows, source, "ALL", "ALL"))
    with open(OUTPUT / "accuracy_summary.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(summary)
    print(f"Saved {trial} trials to {OUTPUT}")


if __name__ == "__main__":
    main()
