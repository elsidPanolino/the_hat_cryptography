"""Runs the real cipher on sample inputs and records every stage for the animation."""
import hashlib
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tht import process
from tht.tessellation import AXIS_SHIFTS, rotation_for, shift_for
from tht.tessellator import interior_hats
from tht.utils import binary_to_string, calculate_diffusion, combine_key, string_to_binary, xor_bits

SAMPLES = [("The Hat", "aperiodic-tiling"), ("Hello World", "monotile-secret"), ("PSU 2024-2025", "hat-kite-spiral8")]
NEARBY_HATS = 3000
CANVAS = (1080, 929)  # Must match the canvas in template.html.


def center(kite):
    return kite[0], kite[0] * math.sqrt(3) / 3 + kite[1] * 2 * math.sqrt(3) / 3


def hat_center(hat):
    points = [center(kite) for kite in hat]
    return sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points)


def trace(message, key):
    message_bin = string_to_binary(message).split(" ")
    after_mask = xor_bits(message_bin, process.one_distributor, exclude_last=False)
    key_bin = string_to_binary(key).split(" ")
    after_key = xor_bits(after_mask, key_bin)
    diffuser = calculate_diffusion(after_key)
    combined = combine_key(key_bin)
    basis = xor_bits(combined, diffuser, exclude_last=False)[0]

    digest = hashlib.sha256(key.encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(digest, "big"))
    candidates = interior_hats()
    anchor, turns = int(rng.choice(candidates)), rng.randrange(6)

    tessellation = process.select_tessellation(key, key_bin, "generated")
    moved = tessellation.moved(basis)
    ones = tessellation.write(after_key)
    untrimmed = moved.read(ones)
    cipher = process.encrypt(message, key)
    assert binary_to_string(process.decrypt(cipher, key)) == message
    cipher_bytes = cipher.split(" ")

    write_hats = tessellation.ordered_hats(len(after_key))
    read_hats = moved.ordered_hats(len(cipher_bytes))
    extent = max(math.dist((0, 0), center(kite)) for kite in ones) + 3.2
    extent = max([extent] + [math.dist((0, 0), hat_center(hat)) + 1.5 for hat in read_hats])

    nearby = tessellation.order[:NEARBY_HATS]
    hats = tessellation.array[nearby].tolist()
    moved_hats = moved.array[nearby].tolist()
    # Keep every hat that reaches into the canvas, so the tiling fills the whole box.
    half_height = extent + 0.4
    half_width = half_height * CANVAS[0] / CANVAS[1]
    def visible(hat):
        x, y = hat_center(hat)
        return abs(x) < half_width + 1.5 and abs(y) < half_height + 1.5
    keep = [i for i in range(len(hats)) if visible(hats[i]) or visible(moved_hats[i])]

    return {
        "message": message, "key": key, "messageBytes": message_bin, "afterMask": after_mask, "keyBytes": key_bin,
        "afterKey": after_key, "combined": combined, "ones": "".join(after_key).count("1"), "diffuser": diffuser,
        "basis": basis, "shift": list(shift_for(basis)), "rotation": (rotation_for(basis) + 1) * 60,
        "extent": round(extent, 2), "kitesPerHat": 8, "hats": [hats[i] for i in keep], "movedHats": [moved_hats[i] for i in keep],
        "writeHats": [[list(k) for k in hat] for hat in write_hats], "readHats": [[list(k) for k in hat] for hat in read_hats],
        "cipher": cipher_bytes, "bits": [[*k, 1] for k in sorted(ones)], "hatCount": len(tessellation.array),
        "seed": digest.hex(), "candidates": len(candidates), "anchor": anchor, "turns": turns,
        "axisSteps": [[basis[start:start + 2], list(AXIS_SHIFTS[start][basis[start:start + 2]])] for start in AXIS_SHIFTS],
        "rotationIndex": rotation_for(basis), "trimmed": len(untrimmed) - len(cipher_bytes),
    }


def main():
    traces = [trace(message, key) for message, key in SAMPLES]
    template = (Path(__file__).parent / "template.html").read_text(encoding="utf-8")
    page = template.replace("/*TRACE*/[]", json.dumps(traces, separators=(",", ":")))
    (Path(__file__).parent / "how_it_works.html").write_text(page, encoding="utf-8")
    for t in traces:
        print(t["message"], "basis", t["basis"], "shift", t["shift"], "rot", t["rotation"], "hats", len(t["hats"]), "read hats", len(t["readHats"]), "extent", t["extent"])


if __name__ == "__main__":
    main()
