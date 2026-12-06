#!/usr/bin/env python3
"""The Book One item files must match the approved catalog (design/rules/book-one-items-equipment.md).

Runs tools/book_one_items.py --check on the repo, then on temp copies with one approved field changed in content
(which must be reported as drift) and one provisional field changed (which must not).

Usage:  python tests/validator/test_item_catalog.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def check(base):
    r = subprocess.run([sys.executable, str(base / "tools" / "book_one_items.py"), "--check"], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def copy(td, name):
    base = Path(td) / name
    for sub in ("tools", "content/items", "design/rules"):
        shutil.copytree(ROOT / sub, base / sub)
    return base


def edit(path, fn):
    d = json.loads(path.read_text(encoding="utf-8"))
    fn(d)
    path.write_text(json.dumps(d, indent=1), encoding="utf-8")


CASES = [  # name, file, mutation, should drift
    ("changed approved bonus", "content/items/drafting_pencils.item.json", lambda d: d["equip"]["stats"].__setitem__("dexterity", 4), True),
    ("changed eligibility", "content/items/reinforced_hoodie.item.json", lambda d: d["equip"]["who"].append("sophetia"), True),
    ("changed valuable sale price", "content/items/scrap_metal.item.json", lambda d: d.__setitem__("sell", 3), True),
    ("changed consumable price", "content/items/medical_kit.item.json", lambda d: d.__setitem__("price", 30), True),
    ("tuned provisional gear price", "content/items/athletic_jacket.item.json", lambda d: d.__setitem__("price", 33), False),
    ("tuned provisional buff value", "content/items/coffee.item.json", lambda d: d["use"]["buff"].__setitem__("duration_s", 90), False),
]


def main():
    fails = 0
    code, out = check(ROOT)
    print(("PASS" if code == 0 else "FAIL") + "  content matches the approved catalog" + ("" if code == 0 else "\n" + out))
    fails += code != 0
    with tempfile.TemporaryDirectory() as td:
        for name, rel, fn, drift in CASES:
            base = copy(td, name.replace(" ", "_"))
            edit(base / rel, fn)
            code, out = check(base)
            ok = (code != 0) == drift
            fails += not ok
            print(("PASS" if ok else "FAIL") + f"  {'reports' if drift else 'ignores'}: {name}" + ("" if ok else "\n" + out))
    print("OK" if not fails else f"{fails} failure(s)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
