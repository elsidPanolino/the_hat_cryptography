import json
import random
import shutil
import string
import subprocess
from pathlib import Path

import pytest

from app.build_app import app_data
from tht import process
from tht.utils import binary_to_string

ROOT = Path(__file__).resolve().parent.parent
ALPHABET = string.ascii_letters + string.digits
HARNESS = """
const fs = require("fs");
const THT = require(process.argv[2]);
const { data, cases } = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const cipher = THT.create(data);
const results = cases.map(({ message, key, source, encrypted }) => {
  const toBits = bytes => bytes.map(THT.bitsOf).join(" ");
  const output = {};
  try { output.cipher = toBits(cipher.encrypt(message, key, source).cipher); } catch (error) { output.error = true; }
  if (encrypted) output.plain = cipher.decrypt(encrypted.split(" ").map(byte => parseInt(byte, 2)), key, source).text;
  return output;
});
fs.writeFileSync(process.argv[4], JSON.stringify(results));
"""


def cases():
    rng = random.Random(404)
    for source in ("stored", "generated"):
        lengths = (1, 2, 16, 64, 143, 200, 300, 450)
        for length in lengths + ((1000, 5000, 10000, 10001) if source == "generated" else ()):
            for _ in range(12 if length <= 1000 else 2):
                message = "".join(rng.choices(ALPHABET, k=length))
                key = "".join(rng.choices(ALPHABET, k=rng.choice((1, 8, 16, 40))))
                try:
                    cipher = process.encrypt(message, key, source)
                except ValueError:
                    cipher = None
                yield {"message": message, "key": key, "source": source, "encrypted": cipher}
        for message in ("end\x00", "\x00", "two\x00\x00"):
            yield {"message": message, "key": "key123", "source": source, "encrypted": process.encrypt(message, "key123", source)}


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")
def test_browser_cipher_matches_python(tmp_path):
    expected = list(cases())
    (tmp_path / "input.json").write_text(json.dumps({"data": app_data(), "cases": expected}), encoding="utf-8")
    (tmp_path / "harness.js").write_text(HARNESS, encoding="utf-8")
    subprocess.run(["node", str(tmp_path / "harness.js"), str(ROOT / "app" / "cipher_core.js"), str(tmp_path / "input.json"), str(tmp_path / "output.json")], check=True, timeout=120)
    results = json.loads((tmp_path / "output.json").read_text(encoding="utf-8"))

    rejected = 0
    for case, result in zip(expected, results):
        if case["encrypted"] is None:
            rejected += 1
            assert result.get("error")
        else:
            assert result["cipher"] == case["encrypted"]
            assert result["plain"] == binary_to_string(process.decrypt(case["encrypted"], case["key"], case["source"]))
    assert rejected and rejected < len(expected)
