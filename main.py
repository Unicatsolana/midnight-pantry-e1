#!/usr/bin/env python3
"""Write the midnight pantry rescue recipe card to entry.txt.

The card is validated against the bounty brief (600-950 characters,
strict cap 1000, several lines, ingredients / method / pro tip present)
before anything is written, so a bad edit fails loudly instead of
producing an entry the gate would reject.

Usage: python3 main.py [output_dir]
Writes entry.txt into output_dir (default: /output), creating it if needed.
"""

import sys
import unicodedata
from pathlib import Path

ENTRY = """STALE-CHIP TORTILLA — rescues the last crisps
Serves 1 hungry (2 snacking) · 15 min · 1 20cm nonstick pan
Ratio: 1 egg : 15g crisps, so it scales to whatever is left.

INGREDIENTS
4 large eggs · 60g plain salted crisps · 1 tbsp olive oil
1/2 tsp smoked paprika · 1/4 tsp garlic powder · black pepper · hot sauce

METHOD
1. Whisk eggs, paprika, garlic powder and pepper 20 seconds. Add NO salt — the crisps season it all. Fold crisps in, crushing only big shards; rest 5 min until they bend, not snap.
2. Heat oil on medium-low 1 min. Pour in, level it, lid on. Cook 4-5 min until edges set, centre still glossy and wobbling.
3. Plate over pan, flip once, slide it back; cook 1-2 min more. Rest 2 min so the centre finishes and wedges cut clean.
4. Wedge it, dot with hot sauce, eat warm.

PRO TIP
Crisps gone soft? Toast them 2 min in the dry pan first, shaking once. The stale taste cooks off, then they soften evenly in the egg, not to paste."""

MIN_CHARS = 600
MAX_CHARS = 950
HARD_CAP = 1000
REQUIRED_SECTIONS = ("INGREDIENTS", "METHOD", "PRO TIP")


def validate_entry(entry: str) -> None:
    """Raise ValueError unless entry is a valid multi-line recipe card."""
    if not entry.strip():
        raise ValueError("entry must not be empty or only whitespace")
    if len(entry) > HARD_CAP:
        raise ValueError(f"entry is {len(entry)} characters; cap is {HARD_CAP}")
    if not MIN_CHARS <= len(entry) <= MAX_CHARS:
        raise ValueError(
            f"entry is {len(entry)} characters; brief asks {MIN_CHARS}-{MAX_CHARS}"
        )
    if entry != entry.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if entry.count("\n") < 5:
        raise ValueError("entry must be laid out across several lines")
    lines = entry.split("\n")
    positions = []
    for section in REQUIRED_SECTIONS:
        if section not in lines:
            raise ValueError(f"entry is missing the {section} section heading line")
        positions.append(lines.index(section))
    if positions != sorted(positions):
        raise ValueError(
            "sections must appear in order: " + ", ".join(REQUIRED_SECTIONS)
        )
    if any(not line.strip() and line for line in lines):
        raise ValueError("blank lines must not contain spaces")
    if "\n\n\n" in entry:
        raise ValueError("entry must not contain consecutive blank lines")
    for char in entry:
        if char in "\r\t":
            raise ValueError("entry must use plain newlines, no tabs or CR")
        if unicodedata.category(char) == "Cc" and char != "\n":
            raise ValueError(f"entry contains a control character: U+{ord(char):04X}")
    entry.encode("utf-8")


def write_entry(entry: str, output_dir: Path) -> Path:
    """Validate entry and write it, plus a trailing newline, to output_dir."""
    validate_entry(entry)
    if output_dir.exists() and not output_dir.is_dir():
        raise ValueError(f"output_dir exists but is not a directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "entry.txt"
    path.write_text(entry + "\n", encoding="utf-8")
    return path


def main(argv: list[str]) -> int:
    if len(argv) > 2:
        print("usage: python3 main.py [output_dir]", file=sys.stderr)
        return 2
    output_dir = Path(argv[1]) if len(argv) > 1 else Path("/output")
    try:
        path = write_entry(ENTRY, output_dir)
    except (ValueError, OSError) as exc:
        print(f"error: cannot write entry to {output_dir}: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {path} ({len(ENTRY)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
