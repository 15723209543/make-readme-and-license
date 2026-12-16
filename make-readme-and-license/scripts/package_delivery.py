#!/usr/bin/env python3
"""Create a deterministic ZIP with one or more READMEs and exactly one LICENSE."""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import zipfile
from pathlib import Path


SECONDARY_NAMES = {
    "skill": "README_skill.md",
    "program": "README_program.md",
    "website": "README_website.md",
    "education": "README_education.md",
}
ALLOWED = {"README.md", "LICENSE.md", *SECONDARY_NAMES.values()}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("delivery", help="Validated completed folder")
    parser.add_argument("--output", required=True, help="Output ZIP path")
    parser.add_argument(
        "--readme-templates",
        help=(
            "Optional ordered comma-separated keys: skill, program, website. The first "
            "maps to README.md and later keys map to README_<type>.md."
        ),
    )
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def safe_root_name(name: str) -> bool:
    return bool(name) and name not in {".", ".."} and not re.search(r'[<>:"/\\|?*]', name)


def expected_from_selection(raw: str) -> list[str] | None:
    keys = [item.strip().lower() for item in re.split(r"[,，]", raw) if item.strip()]
    if not keys or len(keys) != len(set(keys)) or any(key not in SECONDARY_NAMES for key in keys):
        return None
    return ["README.md", *(SECONDARY_NAMES[key] for key in keys[1:]), "LICENSE.md"]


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
    if "README.md" not in actual:
        print("ERROR: primary README.md is required", file=sys.stderr)
        return 1
    if "LICENSE.md" not in actual:
        print("ERROR: exactly one LICENSE.md is required", file=sys.stderr)
        return 1
    extras = sorted(actual - ALLOWED)
    if extras:
        print(
            "ERROR: unexpected entries or extra license/readme names: " + ", ".join(extras),
            file=sys.stderr,
        )
        return 1

    if args.readme_templates:
        selected_order = expected_from_selection(args.readme_templates)
        if selected_order is None:
            print(
                "ERROR: --readme-templates must be a unique ordered list of skill, "
                "program, website, education",
                file=sys.stderr,
            )
            return 2
        if actual != set(selected_order):
            print(
                "ERROR: delivery filenames do not match --readme-templates selection",
                file=sys.stderr,
            )
            return 1
        ordered = selected_order
    else:
        secondary = [
            SECONDARY_NAMES[key]
            for key in ("skill", "program", "website")
            if SECONDARY_NAMES[key] in actual
        ]
        ordered = ["README.md", *secondary, "LICENSE.md"]

    for name in ordered:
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
        for name in ordered:
            data = (delivery / name).read_bytes()
            info = zipfile.ZipInfo(f"{delivery.name}/{name}", (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.flag_bits |= 0x800
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)

    with zipfile.ZipFile(output) as archive:
        expected = [f"{delivery.name}/{name}" for name in ordered]
        if archive.namelist() != expected:
            print("ERROR: ZIP entry validation failed", file=sys.stderr)
            return 1
        bad = archive.testzip()
        if bad:
            print(f"ERROR: corrupt ZIP entry: {bad}", file=sys.stderr)
            return 1

    print(f"README files: {len(ordered) - 1}")
    print("LICENSE files: 1")
    print(f"ZIP: {output}")
    print(f"SHA-256: {sha256(output)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
