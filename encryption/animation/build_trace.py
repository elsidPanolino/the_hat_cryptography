"""Runs the real cipher on sample inputs and records every stage for the animation."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tht import process
from tht.data import data_list
from tht.sort import sort_data
from tht.utils import binary_to_string, calculate_diffusion, byte_to_enhanced_int, combine_key, string_to_binary, xor_bits

SAMPLES = [("The Hat", "aperiodic-tiling"), ("Hello World", "monotile-secret"), ("PSU 2024-2025", "hat-kite-spiral8")]
MOVES = {1: (1, 0), 2: (0, 1), 3: (-1, 1), 4: (-1, 0), 5: (0, -1), 6: (1, -1)}
DIRECTIONS = {"00": (1, 1), "01": (1, 2), "10": (4, 1), "11": (4, 2)}
AXES = {0: (1, 4), 2: (2, 5), 4: (3, 6)}


def center(kite):
    return kite[0], kite[0] * math.sqrt(3) / 3 + kite[1] * 2 * math.sqrt(3) / 3


def hat_center(hat):
    points = [center(kite) for kite in hat]
    return sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points)


def shift_for(basis):
    x, y = 0, 0
    for offset, (low, high) in AXES.items():
        bits = basis[offset:offset + 2]
        direction = low if bits[0] == "0" else high
        steps = 1 if bits[1] == "0" else 2
        x += MOVES[direction][0] * steps
        y += MOVES[direction][1] * steps
    return x, y


def trace(message, key):
    message_bin = string_to_binary(message).split(" ")
    after_mask = xor_bits(message_bin, process.one_distributor, exclude_last=False)
    key_bin = string_to_binary(key).split(" ")
    after_key = xor_bits(after_mask, key_bin)
    diffuser = calculate_diffusion(after_key)
    combined = combine_key(key_bin)
    basis = xor_bits(combined, diffuser, exclude_last=False)[0]
    index = byte_to_enhanced_int(combined, len(data_list))
    data = data_list[index]

    written = process.write(data, after_key)
    moved = process.transform(basis, data)
    cipher = process.encrypt(message, key)
    assert binary_to_string(process.decrypt(cipher, key)) == message
    cipher_bytes = cipher.split(" ")

    bits = {kite: bit for hat in written for kite, bit in hat.items()}
    extent = max(math.dist((0, 0), center(kite)) for kite, bit in bits.items() if bit == "1") + 3.2

    positions = {frozenset(tuple(k) for k in hat): i for i, hat in enumerate(data)}
    moved_positions = {frozenset(tuple(k) for k in hat): i for i, hat in enumerate(moved)}
    read_order = [moved_positions[frozenset(tuple(k) for k in hat)] for hat in sort_data(moved)][:len(cipher_bytes)]
    write_order = [positions[frozenset(tuple(k) for k in hat)] for hat in sort_data(data)][:len(after_key)]
    read_hats = [[list(k) for k in moved[i]] for i in read_order]
    write_hats = [[list(k) for k in data[i]] for i in write_order]
    extent = max([extent] + [math.dist((0, 0), hat_center(hat)) + 1.5 for hat in read_hats])

    keep = [i for i in range(len(data)) if math.dist((0, 0), hat_center(data[i])) < extent or math.dist((0, 0), hat_center(moved[i])) < extent]
    shift = shift_for(basis)
    rotation = (int(basis, 2) + int(basis[6:8], 2)) % 5

    return {
        "message": message, "key": key, "messageBytes": message_bin, "afterMask": after_mask, "keyBytes": key_bin,
        "afterKey": after_key, "combined": combined, "ones": "".join(after_key).count("1"), "diffuser": diffuser,
        "basis": basis, "tessellation": index, "shift": list(shift), "rotation": (rotation + 1) * 60,
        "extent": round(extent, 2), "kitesPerHat": 8, "hats": [[list(k) for k in data[i]] for i in keep],
        "movedHats": [[list(k) for k in moved[i]] for i in keep], "writeHats": write_hats, "readHats": read_hats,
        "cipher": cipher_bytes, "bits": [[*k, 1] for k, b in bits.items() if b == "1"],
        "hatCount": len(data), "kitesCovered": len({tuple(k) for h in moved for k in h} & {tuple(k) for h in data for k in h}),
        "kitesTotal": sum(len(h) for h in data),
    }


def main():
    traces = [trace(message, key) for message, key in SAMPLES]
    template = (Path(__file__).parent / "template.html").read_text(encoding="utf-8")
    page = template.replace("/*TRACE*/[]", json.dumps(traces, separators=(",", ":")))
    (Path(__file__).parent / "how_it_works.html").write_text(page, encoding="utf-8")
    for t in traces:
        print(t["message"], "tess", t["tessellation"], "basis", t["basis"], "shift", t["shift"], "rot", t["rotation"], "hats", len(t["hats"]), "readhats", len(t["readHats"]), "extent", t["extent"], "cover", t["kitesCovered"], "/", t["kitesTotal"])


if __name__ == "__main__":
    main()
