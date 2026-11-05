"""Records ciphertexts for fixed inputs, so later changes to the ciphers can be detected."""
import json
import random
import string
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import process
import process_previous

ALPHABET = string.ascii_letters + string.digits
OUTPUT = Path(__file__).parent / "fixtures" / "baseline.json"


def cases():
    rng = random.Random(20261105)
    for length in (1, 2, 8, 16, 32, 64, 128, 199):
        for _ in range(5):
            yield "".join(rng.choices(ALPHABET, k=length)), "".join(rng.choices(ALPHABET, k=16))


def main():
    baseline = {"current": [], "previous": []}
    for message, key in cases():
        baseline["current"].append({"message": message, "key": key, "cipher": process.encrypt(message, key)})
        baseline["previous"].append({"message": message, "key": key, "cipher": process_previous.encrypt(message, key)})
    OUTPUT.write_text(json.dumps(baseline, indent=1), encoding="utf-8")
    print(f"Saved {len(baseline['current'])} cases to {OUTPUT}")


if __name__ == "__main__":
    main()
