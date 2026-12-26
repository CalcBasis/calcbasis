"""Chinese spelling correction for search: wrong characters that sound right, and pinyin.

Chinese is mostly typed by sound, so a slip gives other characters with the same sound (``焊逢`` for
``焊缝``), and some people type the pinyin itself (``luoshuan``). Both are led back to terms the
catalog knows. The table of sounds comes from a pack (``Registry.add_search_terms(pinyin=...)``).
"""

from __future__ import annotations

import re
from collections.abc import Callable, Container, Iterable, Sequence
from itertools import islice, product

MIN_TERM, MAX_TERM = 2, 5  # characters of a term that can be the result of a correction
COMMON = 10  # documents that must contain a term of two characters: short terms are easily hit by chance
MIN_LATIN = 5  # letters of pinyin; shorter strings are too often something else
# Everyday words that sound like a term, or have a part that does (办公室 has 公室, like 公式). They are right as
# they stand. Leave out words that may well be a slip themselves, such as 被压 for 背压.
ORDINARY = tuple(
    "办公室 会议室 九十度 八十度 七十度 六十度 五十度 四十度 三十度 二十度 两个 两根 两年 两头 两条 两种 "
    "没标 走到 压住 被压坏 被压瘪 多小 立式 满足 冲量".split()
)
_FOLD = (("zh", "z"), ("ch", "c"), ("sh", "s"))


def _fold(sound: str) -> str:
    """Drop the differences many speakers do not make: zh/z, ch/c, sh/s, ang/an, eng/en, ing/in."""
    for full, short in _FOLD:
        if sound.startswith(full):
            sound = short + sound[2:]
    return re.sub(r"(?<=[aei])ng$", "n", sound)


class Speller:
    """Corrects Chinese terms by their sound. ``frequency`` tells how many documents contain a string."""

    def __init__(self, table: str, terms: Iterable[str], frequency: Callable[[str], int]) -> None:
        self._sounds: dict[str, tuple[str, ...]] = {}
        for line in table.split("\n"):
            sound, _, chars = line.partition(" ")
            if chars:
                for char in chars:
                    self._sounds[char] = (*self._sounds.get(char, ()), sound)
        self._frequency = frequency
        self._terms: dict[str, list[str]] = {}  # folded sounds of a term -> the terms that sound so
        self._latin: dict[str, str] = {}  # pinyin written together -> the most common term
        for term in sorted(terms, key=lambda t: (-frequency(t), t)):
            if not (MIN_TERM <= len(term) <= MAX_TERM) or not frequency(term):
                continue
            for reading in self._readings(term):
                self._latin.setdefault("".join(reading), term)
            for key in dict.fromkeys(self._key(reading) for reading in self._readings(term)):
                self._terms.setdefault(key, []).append(term)

    def _readings(self, text: str) -> list[tuple[str, ...]]:
        if any(char not in self._sounds for char in text):
            return []
        return list(islice(product(*(self._sounds[char] for char in text)), 16))

    @staticmethod
    def _key(reading: Sequence[str]) -> str:
        return " ".join(map(_fold, reading))

    def correct(self, run: str, pieces: Sequence[str], known: Container[str]) -> tuple[str, list[tuple[str, str]]]:
        """Replace wrong characters in a run of Chinese text. Returns the run and the (from, to) pairs.

        ``pieces`` is the run split into known terms and rest. A part is taken for a slip only if it touches
        the rest, does not cut a known term or an ordinary word in two, keeps a character of the term it becomes, and is absent
        from the catalog, or nearly. Two characters must sound exactly the same; in longer terms zh/z,
        ang/an and the like may be mixed up.
        """
        rest = [piece not in known for piece in pieces for _ in piece]
        inside = {0: False, len(run): False}  # position -> is it inside a known term?
        at = 0
        for piece in pieces:
            for offset in range(len(piece)):
                inside[at + offset] = offset > 0 and piece in known
            at += len(piece)
        for word in ORDINARY:
            at = run.find(word)
            while at >= 0:
                rest[at : at + len(word)] = [False] * len(word)
                for offset in range(1, len(word)):
                    inside[at + offset] = True
                at = run.find(word, at + len(word))
        changes: list[tuple[str, str]] = []
        for size in range(min(MAX_TERM, len(run)), MIN_TERM - 1, -1):
            for start in range(len(run) - size + 1):
                window = slice(start, start + size)
                written = run[window]
                if not any(rest[window]) or written in known or inside[start] or inside[start + size]:
                    continue
                seen = self._frequency(written)
                better = self._sounds_like(written)
                if better and seen * 50 <= self._frequency(better) and (size > 2 or seen <= 1):
                    run = run[:start] + better + run[start + size :]
                    rest[window] = [False] * size
                    changes.append((written, better))
        return run, changes

    def _sounds_like(self, written: str) -> str | None:
        """The most common term that sounds like ``written`` and shares a character with it."""
        readings = self._readings(written)
        for key in dict.fromkeys(self._key(reading) for reading in readings):
            for term in self._terms.get(key, ()):
                if not any(a == b for a, b in zip(term, written, strict=True)):
                    continue
                if len(term) > 2 or (
                    self._frequency(term) >= COMMON
                    and all(set(self._sounds[a]) & set(self._sounds[b]) for a, b in zip(term, written, strict=True))
                ):
                    return term
        return None

    def from_pinyin(self, text: str) -> list[str] | None:
        """The terms that a string of letters spells, or None unless all of it is pinyin of known terms."""
        if len(text) < MIN_LATIN:
            return None
        best: list[list[str] | None] = [[]] + [None] * len(text)  # fewest terms for text[:i]
        for end in range(1, len(text) + 1):
            for start in range(end):
                before, term = best[start], self._latin.get(text[start:end])
                if before is not None and term and (best[end] is None or len(before) + 1 < len(best[end] or ())):
                    best[end] = [*before, term]
        return best[-1]
