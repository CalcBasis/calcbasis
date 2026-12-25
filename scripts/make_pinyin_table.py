"""Writes calcbasis_mechanical/pinyin.py: how Chinese characters sound, for spelling correction in search.

    uv run --with pypinyin python scripts/make_pinyin_table.py

Covers the characters of GB 2312 and those the catalog uses. Run it again only to add characters; search
leaves characters that are not in the table alone.
"""

from __future__ import annotations

import re
from pathlib import Path

import calcbasis_mechanical
from calcbasis.registry import default_registry
from pypinyin import Style, lazy_pinyin

TARGET = Path(calcbasis_mechanical.__file__).parent / "pinyin.py"
CJK = re.compile(r"[㐀-鿿]+")


def gb2312() -> list[str]:
    chars = []
    for high in range(0xB0, 0xF8):
        for low in range(0xA1, 0xFF):
            try:
                chars.append(bytes((high, low)).decode("gb2312"))
            except UnicodeDecodeError:
                continue
    return chars


def main() -> None:
    index = default_registry.index()
    terms = {run for term in index.cjk_vocabulary for run in CJK.findall(term)}
    readings: dict[str, set[str]] = {}
    for text in [*gb2312(), *terms]:  # a term gives the reading its characters have there: 效率 is xiao lv
        for char, sound in zip(text, lazy_pinyin(text, style=Style.NORMAL, v_to_u=False), strict=True):
            if sound.isascii() and sound.isalpha():
                readings.setdefault(char, set()).add(sound)
    by_sound: dict[str, list[str]] = {}
    for char, sounds in readings.items():
        for sound in sounds:
            by_sound.setdefault(sound, []).append(char)
    lines = [f"{sound} {''.join(sorted(chars))}" for sound, chars in sorted(by_sound.items())]
    TARGET.write_text(
        '"""How Chinese characters sound (pinyin without tones), one syllable per line.\n\n'
        "Written by scripts/make_pinyin_table.py from the readings of pypinyin (MIT licence). Do not edit.\n"
        '"""\n\nPINYIN = """\n' + "\n".join(lines) + '\n"""\n',
        encoding="utf-8",
    )
    print(f"{TARGET}: {len(readings)} characters, {len(by_sound)} syllables")


if __name__ == "__main__":
    main()
