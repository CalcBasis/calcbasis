"""Ranked search over the calculations of a registry (the ``search_calculations`` tool).

How a query is matched:

* The query is split into English words, standard designations (anything with a digit, such as
  ``B31.3``, ``1993-1-8`` or ``RP 14E``) and runs of Chinese characters.
* Standard designations are normalised, so ``B31.3``, ``b31-3``, ``B 31.3`` and ``ASME B31.3`` are the
  same, and ``EN 1993-1-8`` also matches ``1993-1-8``.
* An English word that is not in the vocabulary of the catalog is corrected to a word one letter away
  (``torqe`` -> ``torque``).
* Chinese characters that only sound right (``焊逢`` -> ``焊缝``) and pinyin (``luoshuan`` -> ``螺栓``) are led
  back to terms the catalog knows, see ``spelling_zh``.
* Synonym groups that a pack registers (``water hammer`` / ``surge`` / ``水锤``) let any member find the
  others.
* A Chinese run matches a field that contains it; otherwise it scores by how many of its two-character
  pieces the field has, rare pieces counting more.
* Each part of the query scores by the best field it hits (id, standards, name, keywords, group,
  summary, each with its own weight) times how rare it is in the catalog. A result that matches every
  part of the query ranks above one that matches only some.

* The best results are then compared phrase by phrase: a name or a keyword that says what the query says,
  and little else, moves its calculation up. Words that only happen to stand in different keywords do not.

How it stays fast: an inverted index lists, for every word, two-character piece and designation, the
calculations that contain it. Only calculations that can match a part of the query are scored.

Every result says why it matched, its group, and up to three related calculations that are not
already in the results.
"""

from __future__ import annotations

import math
import re
import sys
import unicodedata
from array import array
from bisect import bisect_left
from collections.abc import Collection, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from .spelling_zh import Speller

# Field weights. Standards and names count most; the summary least.
W_ID = 8.0
W_CODE = 6.0
W_NAME = 4.0
W_KEYWORD = 3.5
W_GROUP = 2.0
W_SOURCE = 1.0
W_SUMMARY = 1.0
W_CODE_WEAK = 2.0

# Quality of a hit, multiplied by the field weight.
Q_EXACT = 1.0
Q_SYNONYM = 0.9
Q_PREFIX = 0.7
# A hit in these fields alone is a weak match: it is counted in total_matches, not in strong_matches.
_WEAK_FIELDS = ("group:", "summary:")
_PASSING_FIELDS = ("summary:", "source:")
Q_BONUS = 0.35
Q_SCATTERED = 0.5
# The first results are ranked again by how well a single name or keyword matches the whole query. The number is
# fixed, not tied to the page size, so that every page comes from the same order.
RERANKED = 30
W_SAME = 0.25  # on top of W_PHRASE, for a name or keyword that is the query letter for letter
W_PHRASE = 0.25  # a phrase that is the query, word for word, raises the score by this share
RECALL_WEIGHT = 4.0  # leaving out a part of the query counts more than saying something extra
MAX_GROUPS = 12  # groups listed in matches_by_group, those with the most matches first

# Organisation prefixes that may be left out of a designation: "EN 1993-1-8" also matches "1993-1-8".
_ORG_PREFIXES = frozenset(
    "en iso asme api din gb gbt jb jbt hg hgt sh sht nb nbt astm aws aisc bs vdi jis nasa dnv dnvgl ansi "
    "mss pfi nfpa ped ad iec abs ul csa awwa tema epri fea pcc bpvc".split()
)
# Short prefixes that are glued to the number after a space: "B 31.3" -> "b31.3", "EN 1993" -> "en1993".
_GLUE = re.compile(
    r"\b(" + "|".join(sorted(_ORG_PREFIXES | {"b", "rp", "std", "sec", "div"}, key=len, reverse=True)) + r")\s+(?=\d)"
)
_TOKEN = re.compile(r"[a-z0-9]+(?:[./\-_][a-z0-9]+)*|[㐀-鿿]+")
_CJK = re.compile(r"[㐀-鿿]")
_SEP = re.compile(r"[./\-_]")
_STOP = frozenset(
    "a an and the of for to in on by with from at or as is are be per vs via into using use what how calc "
    "calculation calculations calculate compute "
    # Words of a question, not of its subject: "how much torque should I tighten an M20 bolt to".
    "i my me we our you your it its this that these those do does did can could should would will shall "
    "must need needs needed want wants get gets got have has there if when where which who why much many "
    "some any so too than then also just only please help find tell give about take takes far apart big "
    "am was were been being am't here out up".split()
)

# A number with its unit is a value of the problem, not something to search for: "200 Nm", "40 bar",
# "5 m3/h", "50kN". Single letters that are also part of designations (L of API 5L, K of 2-K) are left out.
_UNITS = (
    "mm2 mm cm m2 m3 km m inches inch in ft nm kn mn n gpa mpa kpa pa barg bara bar psig psi ksi degc degf "
    "deg c f kg g tonnes tonne tons ton t lbf lbs lb kip kw mw w kj j sec s min hr h ml gpm rpm hz percent "
    "litres litre liters liter gallons gallon metres metre meters meter"
)
_QUANTITY = re.compile(
    r"(?<![a-z0-9.\-_/])\d+(?:[.,]\d+)?\s*°?(?:"
    + "|".join(sorted(_UNITS.split(), key=len, reverse=True))
    + r"|%)(?:/[a-z]+\d?)?(?![a-z0-9])"
)
_CJK_UNITS = (
    "牛米 牛顿米 千牛 牛顿 牛 兆帕 千帕 帕 公斤 千克 克 吨 毫米 厘米 米 公里 英寸 寸 摄氏度 度 立方米 立方 方 升 "
    "千瓦 瓦 小时 分钟 秒 磅 级 个 根 条 层 号"
)
_CJK_QUANTITY = re.compile(
    r"\d+(?:[.,]\d+)?\s*(?:" + "|".join(sorted(_CJK_UNITS.split(), key=len, reverse=True)) + r")(?:每[㐀-鿿]{1,2})?"
)
# How a question is phrased in Chinese. The first table keeps the meaning ("多厚" asks for a thickness);
# the second is dropped.
_CJK_REWRITE = (
    ("多厚", "厚度"),
    ("多重", "重量"),
    ("多久", "时间"),
    ("多长时间", "时间"),
    ("多长", "长度"),
    ("多深", "深度"),
    ("多高", "高度"),
    ("多粗", "管径"),
    ("多远", "间距"),
)
_CJK_FILLER = re.compile(
    "怎么算|怎么选|怎么取|怎么办|怎么|如何|是多少|有多大|多大的|多大|多少|够不够|会不会|要不要|能不能|可不可以|行不行|"
    "是否|合适|一下|取多少|取多大|取多厚|帮我|请问|请|我想|想要|需要|应该|可以|这个|那个|什么|哪个|出来|还能|才不会|才能|能承受|承受|"
    "计算|校核|验算|核算|[的了吗呢吧啊]"
)


def _norm(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower()
    text = text.replace("–", "-").replace("—", "-").replace("gb/t", "gbt").replace("jb/t", "jbt")
    text = text.replace("hg/t", "hgt").replace("sh/t", "sht").replace("nb/t", "nbt")
    return _GLUE.sub(r"\1", text)


def strip_question(text: str, hints: Sequence[tuple[re.Pattern[str], str]] = ()) -> str:
    """Normalise a query and take out what is not its subject: values with units and question words.

    ``hints`` replace a size or designation by the word it implies ("M16" -> "bolt"); a pack gives them.
    """
    text = _norm(text)
    for pattern, word in hints:
        text = pattern.sub(f" {word} ", text)
    text = _QUANTITY.sub(" ", text)
    text = _CJK_QUANTITY.sub(" ", text)
    for asked, meaning in _CJK_REWRITE:
        text = text.replace(asked, f" {meaning} ")
    return _CJK_FILLER.sub(" ", text)


def _same_words(query: str | None) -> set[str]:
    """The query as written and without its question words, to compare with a whole name or keyword."""
    text = " ".join((query or "").lower().split())
    return {text, " ".join(strip_question(text).split())} - {""}


def stem(word: str) -> str:
    """Very light English stemming: plurals only (bolts -> bolt, stresses -> stress)."""
    if len(word) <= 3 or not word.isalpha():
        return word
    if word.endswith("sses"):
        return word[:-2]
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def code_keys(token: str) -> set[str]:
    """Normalised forms of a designation token: ``EN1993-1-8`` -> {``en1993.1.8``, ``1993.1.8``}."""
    base = _SEP.sub(".", token).strip(".")
    keys = {base}
    match = re.match(r"^([a-z]+)\.?(\d.*)$", base)
    if match and match.group(1) in _ORG_PREFIXES:
        keys.add(match.group(2))
        keys.add(match.group(1) + match.group(2))
    return keys


@dataclass
class Tokens:
    words: list[str] = field(default_factory=list)  # stemmed English words, in order
    raw: list[str] = field(default_factory=list)  # the same words as written
    codes: set[str] = field(default_factory=set)  # normalised designations
    code_groups: list[tuple[str, set[str]]] = field(default_factory=list)  # (as written, its keys)
    cjk: str = ""  # Chinese text, runs joined by a space
    orgs: set[str] = field(default_factory=set)  # organisation prefixes of designations: "vdi" of "VDI 2230"


def tokenize(text: str) -> Tokens:
    out = Tokens()
    cjk_runs: list[str] = []
    for token in _TOKEN.findall(_norm(text)):
        if _CJK.match(token):
            cjk_runs.append(token)
            continue
        if (
            any(ch.isdigit() for ch in token)
            and any(ch.isalpha() for ch in token)
            or (token.replace(".", "").replace("-", "").isdigit() and _SEP.search(token))
            or (token.isdigit() and len(token) >= 3)
        ):
            keys = code_keys(token)
            out.codes |= keys
            out.code_groups.append((token, keys))
            prefix = re.match(r"^([a-z]+)[./\-_]?\d", token)
            if prefix and prefix.group(1) in _ORG_PREFIXES:
                out.orgs.add(prefix.group(1))
        for part in _SEP.split(token):
            if part and part.isalpha():
                out.words.append(stem(part))
                out.raw.append(part)
        if _SEP.search(token) and not any(ch.isdigit() for ch in token):
            out.words.append(_SEP.sub("", token))  # "t-joint" also as "tjoint"
            out.raw.append(token)
    out.cjk = " ".join(cjk_runs)
    return out


def _bigrams(text: str) -> set[str]:
    grams: set[str] = set()
    for run in text.split():
        if len(run) == 1:
            grams.add(run)
        grams.update(run[i : i + 2] for i in range(len(run) - 1))
    return grams


def _add(postings: dict[str, array[int]], keys: Iterable[str], position: int, typecode: str) -> None:
    for key in keys:
        held = postings.get(key)
        if held is None:
            postings[key] = array(typecode, (position,))
        else:
            held.append(position)


def _starting_with(ordered: Sequence[str], prefix: str) -> Iterator[str]:
    """The entries of a sorted sequence that start with ``prefix``."""
    for i in range(bisect_left(ordered, prefix), len(ordered)):
        if not ordered[i].startswith(prefix):
            return
        yield ordered[i]


def within_one_edit(a: str, b: str) -> bool:
    """True if ``a`` and ``b`` differ by one insertion, deletion, substitution or swap of neighbours."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        diff = [i for i in range(la) if a[i] != b[i]]
        if len(diff) == 1:
            return True
        return len(diff) == 2 and diff[1] == diff[0] + 1 and a[diff[0]] == b[diff[1]] and a[diff[1]] == b[diff[0]]
    if la > lb:
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1 :]


@dataclass(slots=True)
class _Field:
    """The text of one field, as plain strings.

    There are five fields per calculation, and the hosted engine has to fit into the memory snapshot of its
    Worker, so a set or a list of words per field is not affordable. Words stand between single spaces, with a
    space at both ends: a whole word is found as " word ", the start of a word as " word".
    """

    name: str
    weight: float
    words: str  # every different word once
    cjk: str  # Chinese runs, joined by a space
    sequence: str  # the words in order, without stop words; empty if that is less than two words


def _spaced(words: Iterable[str]) -> str:
    joined = " ".join(words)
    return f" {joined} " if joined else ""


@dataclass(slots=True)
class Document:
    """One searchable calculation."""

    id: str
    entry: Any  # Calculation or PlannedCalculation
    group: str | None
    related: tuple[str, ...]
    fields: list[_Field]
    codes: dict[str, float]  # designation -> field weight
    short_id: str
    phrases: tuple[str, ...] = ()  # the names and each keyword, as written


def _field(name: str, weight: float, texts: Iterable[str]) -> _Field:
    words: list[str] = []
    cjk: list[str] = []
    for text in texts:
        toks = tokenize(text)
        words += toks.words
        # In a document "VDI 2230" is one designation; the organisation alone ("VDI") must find it too.
        words += sorted(toks.orgs - set(toks.words))
        if toks.cjk:
            cjk.append(toks.cjk)
    joined = " ".join(cjk)
    sequence = [w for w in words if w not in _STOP]
    return _Field(name, weight, _spaced(dict.fromkeys(words)), joined, _spaced(sequence) if len(sequence) > 1 else "")


@dataclass
class _Unit:
    """One part of the query."""

    label: str  # as written in the query
    kind: str  # "word", "code", "cjk", "gram", "phrase", "bonus"
    alternatives: list[tuple[str, tuple[str, ...], str, float]]  # (label, words, cjk, quality)
    codes: set[str] = field(default_factory=set)
    corrected_from: str | None = None
    uncited: bool = False  # a designation that no calculation cites

    @property
    def weight(self) -> float:
        """How much the part counts when asking whether a result matches the whole query."""
        return 0.5 if self.kind == "gram" else 1.0


@dataclass
class SearchIndex:
    documents: list[Document]
    groups: Mapping[str, Mapping[str, str]]
    synonyms: Sequence[Sequence[str]]
    hints: Sequence[tuple[str, str]] = ()  # (regular expression on the normalised query, word it implies)
    pinyin: str = ""  # table of sounds: a syllable and its characters on each line

    def __post_init__(self) -> None:
        self._hints = [(re.compile(pattern), word) for pattern, word in self.hints]
        self._strong_codes: set[str] = set()
        # Which documents contain a word, a two-character piece or a designation, as positions in
        # ``documents``. Arrays, not lists or sets: the index has to fit into the snapshot of the Worker.
        self._word_docs: dict[str, array[int]] = {}
        self._gram_docs: dict[str, array[int]] = {}
        self._code_docs: dict[str, array[int]] = {}
        typecode = "H" if len(self.documents) < 65536 else "L"
        for position, doc in enumerate(self.documents):
            self._strong_codes |= {key for key, weight in doc.codes.items() if weight >= W_CODE}
            words: set[str] = set()
            grams: set[str] = set()
            for fld in doc.fields:
                words.update(fld.words.split())
                grams |= _bigrams(fld.cjk)
            _add(self._word_docs, words, position, typecode)
            _add(self._gram_docs, grams, position, typecode)
            _add(self._code_docs, doc.codes, position, typecode)
        self._sorted_words = sorted(self._word_docs)
        self._sorted_codes = sorted(self._code_docs)
        n = max(1, len(self.documents))
        self._gram_idf = {gram: math.log(1.0 + n / len(found)) for gram, found in self._gram_docs.items()}
        self.vocabulary: dict[str, int] = {word: len(found) for word, found in self._word_docs.items()}
        for group in self.synonyms:
            for phrase in group:
                for word in tokenize(phrase).words:
                    self.vocabulary.setdefault(word, 0)
        self._words_by_length: dict[int, list[str]] = {}
        for word in self.vocabulary:
            self._words_by_length.setdefault(len(word), []).append(word)
        self._by_id = {doc.id: doc for doc in self.documents}
        self._id_of: dict[str, str] = {}  # id in lower case, with and without the pack -> id
        for doc in self.documents:
            self._id_of.setdefault(doc.id.lower(), doc.id)
            self._id_of.setdefault(doc.short_id.lower(), doc.id)
        self._syn = [[(phrase, tokenize(phrase)) for phrase in group] for group in self.synonyms]
        self._latin_phrases = sorted(
            (
                (len(pwords), gi, phrase, pwords)
                for gi, group in enumerate(self._syn)
                for phrase, ptoks in group
                if not ptoks.cjk and (pwords := tuple(w for w in ptoks.words if w not in _STOP))
            ),
            key=lambda item: (-item[0], item[1]),
        )
        self._group_of = {id(group): gi for gi, group in enumerate(self._syn)}
        self._cjk_synonyms: dict[str, list[tuple[str, Tokens]]] = {}
        self.cjk_vocabulary: set[str] = set()
        for group in self._syn:
            for _, ptoks in group:
                if ptoks.cjk and " " not in ptoks.cjk:
                    self._cjk_synonyms.setdefault(ptoks.cjk, group)
                    self.cjk_vocabulary.add(ptoks.cjk)
        for doc in self.documents:
            for fld in doc.fields:
                if fld.name in ("keyword", "group"):
                    self.cjk_vocabulary.update(fld.cjk.split())
        self._speller = Speller(self.pinyin, self.cjk_vocabulary, self._cjk_frequency) if self.pinyin else None

    def _cjk_frequency(self, text: str) -> int:
        """In how many documents a Chinese string can be at most: those of its rarest two-character piece."""
        return min((len(self._gram_docs.get(gram, ())) for gram in _bigrams(text)), default=0)

    # -- query parsing -------------------------------------------------------------------------------

    def _synonym_unit(self, group: list[tuple[str, Tokens]], phrase: str) -> _Unit:
        alternatives = [
            (other, tuple(otoks.words), otoks.cjk, Q_EXACT if other == phrase else Q_SYNONYM) for other, otoks in group
        ]
        return _Unit(phrase, "phrase", alternatives)

    def _segment(self, run: str) -> list[str]:
        """Split a Chinese run into known terms, covering as many characters as possible with few pieces.

        Characters no known term covers stay together as one piece.
        """
        n = len(run)
        # best[i] = (covered characters, -pieces, pieces) for run[:i]
        best: list[tuple[int, int, list[str]]] = [(0, 0, [])] + [(-1, 0, [])] * n
        for i in range(n):
            covered, neg, pieces = best[i]
            if covered < 0:
                continue
            for j in range(i + 1, n + 1):
                piece = run[i:j]
                # The whole run is matched as a bonus; split it into smaller known terms if possible.
                known = piece in self.cjk_vocabulary and (piece != run or n <= 2)
                gain = len(piece) if known else 0
                if not known and j > i + 1:
                    continue
                if not known:  # one unknown character, glued to an unknown piece before it
                    if pieces and pieces[-1] not in self.cjk_vocabulary:
                        candidate = (covered, neg, pieces[:-1] + [pieces[-1] + piece])
                    else:
                        candidate = (covered, neg - 1, pieces + [piece])
                else:
                    candidate = (covered + gain, neg - 1, pieces + [piece])
                if candidate[:2] > best[j][:2]:
                    best[j] = candidate
        return best[n][2] or [run]

    def _correct(self, word: str) -> str | None:
        """The most common vocabulary word one edit away (also trying the word before plural stemming)."""
        if word in self.vocabulary or len(word) < 4 or not word.isalpha():
            return None
        forms = (word, word + "s")
        best: tuple[int, int, str] | None = None
        for length in range(max(4, len(word) - 2), len(word) + 3):
            for candidate in self._words_by_length.get(length, ()):
                if any(within_one_edit(form, candidate) for form in forms):
                    key = (int(candidate[0] == word[0]), self.vocabulary[candidate], candidate)
                    if best is None or key > best:
                        best = key
        return best[2] if best else None

    def _code_role(self, written: str, keys: set[str]) -> str:
        """What a token with digits is.

        "code": search for it. "uncited": a designation that no calculation cites in its name, keywords
        or sources (searched for and reported). "value": a number of the problem, left out.
        """
        if written.replace(".", "").isdigit() and written.count(".") <= 1:
            return "code" if keys & self._strong_codes else "value"
        if keys & self._strong_codes or any(k.startswith(key + ".") for key in keys for k in self._strong_codes):
            return "code"
        prefix = re.match(r"^([a-z]+)[./\-_]?\d", written)
        designation = "/" not in written and (
            bool(prefix and prefix.group(1) in _ORG_PREFIXES)
            or bool(re.search(r"\d{4}", written))
            or bool(re.match(r"^[a-z]{1,4}\d+[.\-]\d+", written))  # B31.12
            or (len(_SEP.findall(written)) >= 2 and not any(ch.isalpha() for ch in written))  # 1993-1-8
        )
        if designation:
            return "uncited"
        return "code" if keys & self._code_docs.keys() else "value"

    def _read_pinyin(self, toks: Tokens, corrections: list[dict[str, str]]) -> None:
        """Turn pinyin among the words of the query into Chinese terms."""
        if not self._speller:
            return
        words, raw = toks.words, toks.raw
        written = [(w, w) for word, w in zip(words, raw, strict=True) if word not in self.vocabulary]
        if written and len(raw) > 1 and self._speller.from_pinyin("".join(raw)):  # "luo shuan niu ju"
            written = [(" ".join(raw), "".join(raw))]
        for shown, text in written:
            terms = self._speller.from_pinyin(text)
            if terms:
                corrections.append({"from": shown, "to": " ".join(terms)})
                toks.cjk = " ".join([toks.cjk, *terms]).strip()
                gone = set(shown.split())
                kept = [(word, w) for word, w in zip(toks.words, toks.raw, strict=True) if w not in gone]
                toks.words, toks.raw = [word for word, _ in kept], [w for _, w in kept]

    def parse(self, query: str) -> tuple[list[_Unit], list[dict[str, str]]]:
        toks = tokenize(strip_question(query, self._hints))
        corrections: list[dict[str, str]] = []
        self._read_pinyin(toks, corrections)
        words: list[str] = []
        fixed: dict[int, str] = {}
        for word, written in zip(toks.words, toks.raw, strict=True):
            if word in _STOP:
                continue
            better = self._correct(word)
            if better:
                corrections.append({"from": written, "to": better})
                fixed[len(words)] = written
                words.append(better)
            else:
                words.append(word)
        units: list[_Unit] = []
        covered: set[int] = set()
        used_groups: set[int] = set()
        for n, gi, phrase, pwords in self._latin_phrases:  # longest phrases first
            if gi in used_groups or n > len(words):
                continue
            for start in range(len(words) - n + 1):
                span = set(range(start, start + n))
                if tuple(words[start : start + n]) == pwords and not covered & span:
                    covered |= span
                    used_groups.add(gi)
                    units.append(self._synonym_unit(self._syn[gi], phrase))
                    break
        in_phrases = {alt[1][0] for unit in units for alt in unit.alternatives if len(alt[1]) == 1}
        for i, word in enumerate(words):
            if i in covered or word in in_phrases:  # said twice, or already part of a synonym group
                continue
            in_phrases.add(word)
            units.append(_Unit(word, "word", [(word, (word,), "", Q_EXACT)], corrected_from=fixed.get(i)))
        for run in toks.cjk.split():
            pieces = [run] if run in self._cjk_synonyms else self._segment(run)
            if self._speller:
                run, changes = self._speller.correct(run, pieces, self.cjk_vocabulary)
                if changes:
                    corrections += [{"from": written, "to": better} for written, better in changes]
                    pieces = [run] if run in self._cjk_synonyms else self._segment(run)
            for piece in pieces:
                group = self._cjk_synonyms.get(piece)
                if group is not None:
                    if self._group_of[id(group)] in used_groups:  # "M16 螺栓": the bolt is already there
                        continue
                    used_groups.add(self._group_of[id(group)])
                    units.append(self._synonym_unit(group, piece))
                elif len(piece) >= 2 and (piece in self.cjk_vocabulary or len(piece) == 2):
                    units.append(_Unit(piece, "cjk", [(piece, (), piece, Q_EXACT)]))
                elif len(piece) > 2:
                    # Text no known term covers ("弯曲后外侧减薄"): its two-character pieces that occur in the
                    # catalog are searched one by one, each counting half, so that "减薄" still finds its
                    # calculation. Pieces that occur nowhere are dropped.
                    for gram in dict.fromkeys(piece[i : i + 2] for i in range(len(piece) - 1)):
                        if gram in self._gram_docs:
                            units.append(_Unit(gram, "gram", [(gram, (), gram, Q_EXACT)]))
            if len(pieces) > 1:
                units.append(_Unit(run, "bonus", [(run, (), run, Q_EXACT)]))
        seen: set[tuple[str, str]] = set()  # the same Chinese term twice counts once
        units = [
            u
            for u in units
            if u.kind not in ("cjk", "gram") or ((u.label, "") not in seen and not seen.add((u.label, "")))
        ]
        for written, keys in toks.code_groups:
            if any(keys & u.codes for u in units):
                continue
            role = self._code_role(written, keys)
            if role == "value":
                continue
            units.append(_Unit(written.upper(), "code", [], codes=set(keys), uncited=role == "uncited"))
        return units, corrections

    # -- scoring ---------------------------------------------------------------------------------------

    def _word_hit(self, word: str, fld: _Field) -> float:
        if f" {word} " in fld.words:
            return Q_EXACT
        if len(word) >= 4 and f" {word}" in fld.words:
            return Q_PREFIX
        return 0.0

    def _cjk_hit(self, run: str, grams: Sequence[tuple[str, float]], fld: _Field) -> float:
        if not fld.cjk:
            return 0.0
        if run in fld.cjk:
            return Q_EXACT
        if len(grams) < 2:  # its only piece is the run itself
            return 0.0
        total = sum(idf for _, idf in grams)
        hit = sum(idf for gram, idf in grams if gram in fld.cjk)
        share = hit / total if total else 0.0
        return 0.8 * share if share >= 0.5 else 0.0

    def _alt_hit(self, words: tuple[str, ...], cjk: str, grams: Sequence[tuple[str, float]], fld: _Field) -> float:
        if cjk:
            return self._cjk_hit(cjk, grams, fld)
        if not words:
            return 0.0
        if len(words) == 1:
            return self._word_hit(words[0], fld)
        if not all(f" {w} " in fld.words for w in words):
            return 0.0
        # The words next to each other, in order, are the phrase; scattered over the field they are not.
        if _spaced(words) in fld.sequence:
            return Q_EXACT
        return Q_SCATTERED

    def _weighted_grams(self, cjk: str) -> list[tuple[str, float]]:
        """The two-character pieces of a Chinese term with their rarity, always in the same order."""
        return [(gram, self._gram_idf.get(gram, 1.0)) for gram in sorted(_bigrams(cjk))]

    def _citing(self, codes: Iterable[str]) -> Collection[int]:
        """Positions of the documents with one of these designations, or a longer one that starts with it."""
        found: set[int] = set()
        for key in codes:
            found.update(self._code_docs.get(key, ()))
            for longer in _starting_with(self._sorted_codes, key + "."):
                found.update(self._code_docs[longer])
        return found

    def _holding(self, words: tuple[str, ...], cjk: str) -> Collection[int]:
        """Positions of the documents that can match one wording: all that do, and some that do not."""
        found: set[int] = set()
        if cjk:
            grams = _bigrams(cjk)
            if any(len(gram) == 1 for gram in grams):  # a single character can be inside any piece
                return range(len(self.documents))
            for gram in grams:
                found.update(self._gram_docs.get(gram, ()))
        elif len(words) == 1:
            found.update(self._word_docs.get(words[0], ()))
            if len(words[0]) >= 4:
                for longer in _starting_with(self._sorted_words, words[0]):
                    found.update(self._word_docs[longer])
        elif words:
            found.update(set.intersection(*(set(self._word_docs.get(w, ())) for w in words)))
        return found

    def _unit_hits(self, unit: _Unit, allowed: Collection[int]) -> dict[int, tuple[float, str]]:
        """Best weighted hit of a query part, and a short reason, for each allowed document it matches."""
        # For each document only the wordings it can have, in their order: a synonym group has up to a dozen.
        possible: dict[int, list[tuple[str, tuple[str, ...], str, float, Sequence[tuple[str, float]]]]] = {}
        if unit.kind == "code":
            possible = {position: [] for position in self._citing(unit.codes) if position in allowed}
        for alternative in unit.alternatives:
            _, words, cjk, _ = alternative
            weighted = (*alternative, self._weighted_grams(cjk))
            for position in self._holding(words, cjk):
                if position in allowed:
                    possible.setdefault(position, []).append(weighted)
        hits = {}
        for position, alternatives in possible.items():
            hit = self._unit_hit(unit, alternatives, self.documents[position])
            if hit[0] > 0:
                hits[position] = hit
        return hits

    def _unit_hit(
        self,
        unit: _Unit,
        alternatives: Sequence[tuple[str, tuple[str, ...], str, float, Sequence[tuple[str, float]]]],
        doc: Document,
    ) -> tuple[float, str]:
        best, reason = 0.0, ""
        if unit.kind == "code":
            keys = sorted(unit.codes)
            for key in keys:
                weight = doc.codes.get(key, 0.0)
                if weight > best:
                    best, reason = weight, "id" if weight == W_ID else f"standard {unit.label}"
            if best == 0.0:  # "B31" also finds "B31.3", at a lower score
                for key in keys:
                    for have, weight in doc.codes.items():
                        if have.startswith(key + ".") and weight * Q_PREFIX > best:
                            best, reason = weight * Q_PREFIX, f"standard {have.upper()} (from {unit.label})"
            return best, reason
        for fld in doc.fields:
            for label, words, cjk, quality, grams in alternatives:
                if fld.weight * quality <= best:  # even an exact hit would not be better
                    continue
                score = fld.weight * quality * self._alt_hit(words, cjk, grams, fld)
                if score > best:
                    via = f" (synonym of {unit.label})" if label != unit.label else ""
                    spelled = f" (spelling: {unit.corrected_from} -> {label})" if unit.corrected_from else ""
                    best, reason = score, f"{fld.name}: {label}{via}{spelled}"
        return best, reason

    def search(
        self,
        query: str,
        limit: int = 10,
        pack: str | None = None,
        group: str | None = None,
        standard: str | None = None,
        offset: int = 0,
    ) -> dict[str, Any]:
        allowed = {i for i, d in enumerate(self.documents) if not pack or d.id.split("/", 1)[0] == pack}
        if group:
            key = self.group_key(group)
            allowed = {i for i in allowed if self.documents[i].group == key}
        if standard:
            wanted, _ = self.parse(standard)
            for unit in wanted:
                allowed = allowed & self._unit_hits(unit, allowed).keys()
            if not wanted:
                allowed = set()
        exact = self._exact_id(query)
        units, corrections = self.parse(query or "")
        if not units and not exact:
            listed = sorted((self.documents[i] for i in allowed), key=lambda d: d.id)
            return self._result([(0.0, d, []) for d in listed], limit, corrections, units, offset)
        n = max(1, len(self.documents))
        scored: list[tuple[float, Document, list[str]]] = []
        strong = 0  # matches of every query term in the id, the standard, the name or a keyword
        hits_per_unit = [self._unit_hits(unit, allowed) for unit in units]
        counted = sum(u.weight for u in units if u.kind != "bonus")
        found = set().union(*hits_per_unit)
        if exact:
            found |= {i for i in allowed if self.documents[i].id == exact}
        for position in found:
            doc = self.documents[position]
            total, reasons, matched = 0.0, [], 0.0
            for unit, hits in zip(units, hits_per_unit, strict=True):
                if position in hits:
                    df = len(hits)
                    rarity = math.log(1.0 + n / df)
                    score, reason = hits[position]
                    if unit.kind == "bonus":  # the whole Chinese run, on top of its pieces
                        total += Q_BONUS * score * rarity
                        continue
                    total += score * rarity
                    reasons.append(reason)
                    # A term found only in the summary or the sources is half a match: those texts mention
                    # many things in passing.
                    matched += unit.weight * (0.5 if reason.startswith(_PASSING_FIELDS) else 1)
            if exact and doc.id == exact:
                total += 100.0
                reasons.insert(0, "id")
            if total <= 0:
                continue
            if counted:
                coverage = min(1.0, matched / counted)
                total *= 0.4 + 0.6 * coverage**2
            named = doc.id == exact  # the query is its id, of which the letter alone matches nothing
            if named or ((not counted or matched >= counted) and not any(r.startswith(_WEAK_FIELDS) for r in reasons)):
                strong += 1
            scored.append((total, doc, reasons))
        scored.sort(key=lambda item: (-round(item[0], 9), item[1].id))
        self._rerank(
            scored, _same_words(query), units, [math.log(1.0 + n / max(1, len(hits))) for hits in hits_per_unit]
        )
        return self._result(scored, limit, corrections, units, offset, strong)

    def _rerank(
        self,
        scored: list[tuple[float, Document, list[str]]],
        asked: set[str],
        units: Sequence[_Unit],
        rarity: Sequence[float],
    ) -> None:
        """Raise the first results whose name or one keyword matches the query as a whole.

        A word such as "wind load" is in hundreds of calculations. One that has it as a keyword is ranked again
        with the first results, however far down it starts.
        """
        same = {doc.id for _, doc, _ in scored if any(phrase.lower() in asked for phrase in doc.phrases)}
        parts = [
            (unit, weight * unit.weight) for unit, weight in zip(units, rarity, strict=True) if unit.kind != "bonus"
        ]
        traces = [(self._traces(unit), weight) for unit, weight in parts]
        for i, (total, doc, why) in enumerate(scored):
            share = 0.0
            if i < RERANKED or doc.id in same:
                share = W_PHRASE * self._best_phrase(parts, traces, doc)
            if doc.id in same:
                share += W_SAME
            if share:
                scored[i] = (total * (1.0 + share), doc, why)
        scored.sort(key=lambda item: (-round(item[0], 9), item[1].id))

    @staticmethod
    def _traces(unit: _Unit) -> tuple[str, ...]:
        """Strings of which a phrase has at least one, in lower case, if it has this part of the query."""
        found: set[str] = set()
        for key in unit.codes:
            found.add(max(re.findall(r"\d+", key), key=len, default=key))
        for _, words, cjk, _ in unit.alternatives:
            if cjk:
                found |= _bigrams(cjk)
            elif words:
                longest = max(words, key=len)
                found.add(longest[:-1] if len(longest) > 3 else longest)  # "body" is in "bodies" as "bod"
        return tuple(found)

    def _best_phrase(
        self, parts: Sequence[tuple[_Unit, float]], traces: Sequence[tuple[tuple[str, ...], float]], doc: Document
    ) -> float:
        """The best match among the phrases of a calculation.

        Taking a phrase apart is slow, so the phrases that can match best come first, and those that cannot
        beat the best one found are left out.
        """
        asked = sum(weight for _, weight in parts)
        bounds: list[tuple[float, str]] = []
        for phrase in doc.phrases:
            text = phrase.lower()
            if "-" in text:
                text += " " + text.replace("-", "")
            said = sum(weight for strings, weight in traces if any(s in text for s in strings))
            if said:
                recall = said / asked
                bounds.append(((1.0 + RECALL_WEIGHT) * recall / (RECALL_WEIGHT + recall), phrase))
        bounds.sort(reverse=True)
        best = 0.0
        for bound, phrase in bounds:
            if bound <= best:
                break
            best = max(best, self._phrase_match(parts, phrase))
        return best

    def _phrase_match(self, parts: Sequence[tuple[_Unit, float]], phrase: str) -> float:
        """0 to 1: how much of the query a phrase says, and how much of the phrase the query says."""
        toks = tokenize(phrase)
        words = {word for word in toks.words if word not in _STOP}
        grams = _bigrams(toks.cjk)
        asked = said = 0.0
        used_words: set[str] = set()
        used_grams: set[str] = set()
        for unit, weight in parts:
            asked += weight
            share, unit_words, unit_grams = self._part_in_phrase(unit, words, toks, grams)
            said += share * weight
            used_words |= unit_words
            used_grams |= unit_grams
        if not said:
            return 0.0
        recall = said / asked
        n = max(1, len(self.documents))
        # Summed in a fixed order, so that the same query always gives the same score.
        sizes = [(math.log(1.0 + n / max(1, len(self._word_docs.get(w, ())))), w in used_words) for w in sorted(words)]
        sizes += [(self._gram_idf.get(g, 1.0), g in used_grams) for g in sorted(grams)]
        whole = sum(size for size, _ in sizes)
        precision = sum(size for size, used in sizes if used) / whole if whole else 1.0
        if not precision:
            return 0.0
        return (1.0 + RECALL_WEIGHT) * precision * recall / (RECALL_WEIGHT * precision + recall)

    @staticmethod
    def _part_in_phrase(
        unit: _Unit, words: set[str], toks: Tokens, grams: set[str]
    ) -> tuple[float, set[str], set[str]]:
        """How well a phrase has one part of the query, with the words and two-character pieces that match."""
        best: tuple[float, set[str], set[str]] = (0.0, set(), set())
        if unit.kind == "code":
            return (1.0, set(), set()) if unit.codes & toks.codes else best
        for _, wanted, cjk, quality in unit.alternatives:
            if quality <= best[0]:
                continue
            if cjk:
                pieces = _bigrams(cjk)
                if cjk in toks.cjk:
                    best = (quality, set(), pieces)
                elif len(shared := pieces & grams) * 2 >= len(pieces):
                    share = Q_PREFIX * quality * len(shared) / len(pieces)
                    if share > best[0]:
                        best = (share, set(), shared)
            elif wanted and words.issuperset(wanted):
                best = (quality, set(wanted), set())
            elif len(wanted) == 1 and len(wanted[0]) >= 4 and Q_PREFIX * quality > best[0]:
                longer = {word for word in words if word.startswith(wanted[0])}
                if longer:
                    best = (Q_PREFIX * quality, longer, set())
        return best

    def _exact_id(self, query: str) -> str | None:
        return self._id_of.get((query or "").strip().lower())

    def group_key(self, value: str) -> str | None:
        lowered = value.strip().lower()
        for key, info in self.groups.items():
            names = {key.lower(), str(info.get("name", "")).lower(), str(info.get("name_zh", "")).lower()}
            if lowered in names:
                return key
        return lowered

    def _result(
        self,
        scored: list[tuple[float, Document, list[str]]],
        limit: int,
        corrections: list[dict[str, str]],
        units: list[_Unit],
        offset: int = 0,
        strong: int | None = None,
    ) -> dict[str, Any]:
        limit = max(1, limit)
        offset = max(0, offset)
        top = scored[offset : offset + limit]
        shown = {doc.id for _, doc, _ in top}
        items = []
        for score, doc, reasons in top:
            item = dict(doc.entry.summary_dict())
            if item.get("availability") == "hosted":
                item["note"] = "Runs on the hosted CalcBasis service only (closed-source implementation)."
            if doc.entry.old_edition:
                item["old_edition"] = doc.entry.old_edition
            if doc.group:
                item["group"] = doc.group
            if units:
                item["score"] = round(score, 2)
                item["matched"] = reasons
            related = self._related(doc, shown)
            if related:
                item["related"] = related
            items.append(item)
        groups: dict[str, int] = {}
        for _, doc, _ in scored:
            if doc.group:
                groups[doc.group] = groups.get(doc.group, 0) + 1
        return {
            "calculations": items,
            "total_matches": len(scored),
            "strong_matches": len(scored) if strong is None else strong,
            "offset": offset,
            "next_offset": offset + len(top) if offset + len(top) < len(scored) else None,
            "matches_by_group": dict(sorted(groups.items(), key=lambda kv: (-kv[1], kv[0]))[:MAX_GROUPS]),
            "spelling_corrections": corrections,
            # Designations in the query that no calculation cites ("EN 13445"): the results follow others.
            "standards_not_found": [u.label for u in units if u.uncited],
        }

    def _related(self, doc: Document, shown: set[str]) -> list[dict[str, str]]:
        """Up to three calculations the entry itself names as related and that are not already listed."""
        out: list[dict[str, str]] = []
        for calc_id in dict.fromkeys(doc.related):
            other = self._by_id.get(calc_id)
            if other and calc_id != doc.id and calc_id not in shown:
                out.append({"id": calc_id, "name": other.entry.name})
            if len(out) >= 3:
                break
        return out


def build_index(
    entries: Iterable[Any],
    groups: Mapping[str, Mapping[str, str]] | None = None,
    calc_groups: Mapping[str, str] | None = None,
    extra_keywords: Mapping[str, Sequence[str]] | None = None,
    synonyms: Sequence[Sequence[str]] = (),
    names_zh: Mapping[str, str] | None = None,
    hints: Sequence[tuple[str, str]] = (),
    pinyin: str = "",
) -> SearchIndex:
    """Index calculations (or planned entries). ``calc_groups`` maps id to a key of ``groups``."""
    groups = groups or {}
    calc_groups = calc_groups or {}
    extra_keywords = extra_keywords or {}
    names_zh = names_zh or {}
    documents = []
    for entry in entries:
        calc_id = entry.id
        short_id = calc_id.split("/", 1)[-1]
        keywords = list(entry.keywords) + list(extra_keywords.get(calc_id, ()))
        group = calc_groups.get(calc_id)
        info = groups.get(group, {}) if group else {}
        sources = [s.title for s in getattr(entry, "sources", ())] + list(getattr(entry, "methods", ()))
        fields = [
            _field("name", W_NAME, [entry.name, names_zh.get(calc_id, "")]),
            _field("keyword", W_KEYWORD, keywords),
            _field("group", W_GROUP, [info.get("name", ""), info.get("name_zh", "")]),
            _field("source", W_SOURCE, sources),
            _field("summary", W_SUMMARY, [entry.summary]),
        ]
        codes: dict[str, float] = {}
        for weight, texts in (
            (W_CODE_WEAK, [entry.summary]),
            (W_CODE, [entry.name, *keywords, *sources]),
        ):
            for text in texts:
                for key in tokenize(text).codes:
                    codes[sys.intern(key)] = max(codes.get(key, 0.0), weight)
        id_key = _SEP.sub(".", short_id.lower())
        parts = id_key.split(".")
        for i in range(2, len(parts) + 1):  # "b.02.long" is also found as "b.02"
            codes[".".join(parts[:i])] = W_ID
        phrases = tuple(filter(None, (entry.name, names_zh.get(calc_id), *keywords)))
        related = tuple(getattr(entry, "related", ()))
        documents.append(Document(calc_id, entry, group, related, fields, codes, short_id, phrases))
    return SearchIndex(documents, groups, synonyms, tuple(hints), pinyin)
