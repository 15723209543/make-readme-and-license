#!/usr/bin/env python3
"""Create a deterministic ZIP containing only README.md and LICENSE.md."""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import zipfile
from pathlib import Path


REQUIRED = ("README.md", "LICENSE.md")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("delivery", help="Validated completed folder")
    parser.add_argument("--output", required=True, help="Output ZIP path")
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def safe_root_name(name: str) -> bool:
    return bool(name) and name not in {".", ".."} and not re.search(r'[<>:"/\\|?*]', name)


def main() -> int:
    args = parse_args()
    delivery = Path(args.delivery).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    if not delivery.is_dir():
        print(f"ERROR: delivery folder does not exist: {delivery}", file=sys.stderr)
        return 2
    if not safe_root_name(delivery.name):
        print("ERROR: delivery folder name is not ZIP-safe", file=sys.stderr)
        return 2

    actual = {item.name for item in delivery.iterdir()}
    if actual != set(REQUIRED):
        print(
            "ERROR: delivery folder must contain exactly README.md and LICENSE.md",
            file=sys.stderr,
        )
        return 1

    for name in REQUIRED:
        path = delivery / name
        if not path.is_file():
            print(f"ERROR: {name} is not a regular file", file=sys.stderr)
            return 1
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as exc:
            print(f"ERROR: {name} is not readable UTF-8: {exc}", file=sys.stderr)
            return 1
        if not text.strip():
            print(f"ERROR: {name} is empty", file=sys.stderr)
            return 1

    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(
        output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
    ) as archive:
        for name in REQUIRED:
            data = (delivery / name).read_bytes()
            info = zipfile.ZipInfo(f"{delivery.name}/{name}", (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.flag_bits |= 0x800
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)

    with zipfile.ZipFile(output) as archive:
        expected = [f"{delivery.name}/{name}" for name in REQUIRED]
        if archive.namelist() != expected:
            print("ERROR: ZIP entry validation failed", file=sys.stderr)
            return 1
        bad = archive.testzip()
        if bad:
            print(f"ERROR: corrupt ZIP entry: {bad}", file=sys.stderr)
            return 1

    print(f"ZIP: {output}")
    print(f"SHA-256: {sha256(output)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
