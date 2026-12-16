"""Ranked search over the calculations of a registry (the ``search_calculations`` tool).

How a query is matched:

* The query is split into English words, standard designations (anything with a digit, such as
  ``B31.3``, ``1993-1-8`` or ``RP 14E``) and runs of Chinese characters.
* Standard designations are normalised, so ``B31.3``, ``b31-3``, ``B 31.3`` and ``ASME B31.3`` are the
  same, and ``EN 1993-1-8`` also matches ``1993-1-8``.
* An English word that is not in the vocabulary of the catalog is corrected to a word one letter away
  (``torqe`` -> ``torque``).
* Synonym groups that a pack registers (``water hammer`` / ``surge`` / ``水锤``) let any member find the
  others.
* A Chinese run matches a field that contains it; otherwise it scores by how many of its two-character
  pieces the field has, rare pieces counting more.
* Each part of the query scores by the best field it hits (id, standards, name, keywords, group,
  summary, each with its own weight) times how rare it is in the catalog. A result that matches every
  part of the query ranks above one that matches only some.

Every result says why it matched, its group, and related calculations.
"""

from __future__ import annotations

import math
import re
import unicodedata
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

# Field weights. Standards and names count most; the summary least.
W_ID = 8.0
W_CODE = 6.0
W_NAME = 4.0
W_KEYWORD = 3.0
W_GROUP = 1.5
W_SOURCE = 1.0
W_SUMMARY = 1.0
W_CODE_WEAK = 2.0

# Quality of a hit, multiplied by the field weight.
Q_EXACT = 1.0
Q_SYNONYM = 0.85
Q_PREFIX = 0.7
# A hit in these fields alone is a weak match: it is counted in total_matches, not in strong_matches.
_WEAK_FIELDS = ("group:", "summary:")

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
    "calculation calculations calculate compute".split()
)


def _norm(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower()
    text = text.replace("–", "-").replace("—", "-").replace("gb/t", "gbt").replace("jb/t", "jbt")
    text = text.replace("hg/t", "hgt").replace("sh/t", "sht").replace("nb/t", "nbt")
    return _GLUE.sub(r"\1", text)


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


@dataclass
class _Field:
    name: str
    weight: float
    words: set[str]
    cjk: str
    bigrams: set[str]
    sequence: tuple[str, ...]


@dataclass
class Document:
    """One searchable calculation."""

    id: str
    entry: Any  # Calculation or PlannedCalculation
    group: str | None
    related: tuple[str, ...]
    fields: list[_Field]
    codes: dict[str, float]  # designation -> field weight
    short_id: str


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
    return _Field(name, weight, set(words), joined, _bigrams(joined), tuple(words))


@dataclass
class _Unit:
    """One part of the query."""

    label: str  # as written in the query
    kind: str  # "word", "code", "cjk", "phrase"
    alternatives: list[tuple[str, tuple[str, ...], str, float]]  # (label, words, cjk, quality)
    codes: set[str] = field(default_factory=set)
    corrected_from: str | None = None


@dataclass
class SearchIndex:
    documents: list[Document]
    groups: Mapping[str, Mapping[str, str]]
    synonyms: Sequence[Sequence[str]]

    def __post_init__(self) -> None:
        self.vocabulary: dict[str, int] = {}
        for doc in self.documents:
            seen: set[str] = set()
            for fld in doc.fields:
                seen |= fld.words
            for word in seen:
                self.vocabulary[word] = self.vocabulary.get(word, 0) + 1
        for group in self.synonyms:
            for phrase in group:
                for word in tokenize(phrase).words:
                    self.vocabulary.setdefault(word, 0)
        self._by_id = {doc.id: doc for doc in self.documents}
        self._syn = [[(phrase, tokenize(phrase)) for phrase in group] for group in self.synonyms]
        self._latin_phrases = sorted(
            (
                (len(ptoks.words), gi, phrase, tuple(ptoks.words))
                for gi, group in enumerate(self._syn)
                for phrase, ptoks in group
                if ptoks.words and not ptoks.cjk
            ),
            key=lambda item: (-item[0], item[1]),
        )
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
        for candidate, count in self.vocabulary.items():
            if len(candidate) < 4 or abs(len(candidate) - len(word)) > 2:
                continue
            if any(within_one_edit(form, candidate) for form in forms):
                key = (int(candidate[0] == word[0]), count, candidate)
                if best is None or key > best:
                    best = key
        return best[2] if best else None

    def parse(self, query: str) -> tuple[list[_Unit], list[dict[str, str]]]:
        toks = tokenize(query)
        corrections: list[dict[str, str]] = []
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
        for i, word in enumerate(words):
            if i in covered:
                continue
            units.append(_Unit(word, "word", [(word, (word,), "", Q_EXACT)], corrected_from=fixed.get(i)))
        for run in toks.cjk.split():
            pieces = [run] if run in self._cjk_synonyms else self._segment(run)
            for piece in pieces:
                group = self._cjk_synonyms.get(piece)
                if group is not None:
                    units.append(self._synonym_unit(group, piece))
                elif len(piece) >= 2:
                    units.append(_Unit(piece, "cjk", [(piece, (), piece, Q_EXACT)]))
            if len(pieces) > 1:
                units.append(_Unit(run, "bonus", [(run, (), run, Q_EXACT)]))
        for written, keys in toks.code_groups:
            if any(keys & u.codes for u in units):
                continue
            units.append(_Unit(written.upper(), "code", [], codes=set(keys)))
        return units, corrections

    # -- scoring ---------------------------------------------------------------------------------------

    def _word_hit(self, word: str, fld: _Field) -> float:
        if word in fld.words:
            return Q_EXACT
        if len(word) >= 4 and any(w.startswith(word) for w in fld.words):
            return Q_PREFIX
        return 0.0

    def _cjk_hit(self, run: str, fld: _Field, idf: Mapping[str, float]) -> float:
        if not fld.cjk:
            return 0.0
        if run in fld.cjk:
            return Q_EXACT
        grams = _bigrams(run)
        total = sum(idf.get(g, 1.0) for g in grams)
        hit = sum(idf.get(g, 1.0) for g in grams if g in fld.bigrams)
        share = hit / total if total else 0.0
        return 0.8 * share if share >= 0.5 else 0.0

    def _alt_hit(self, words: tuple[str, ...], cjk: str, fld: _Field, idf: Mapping[str, float]) -> float:
        if cjk:
            return self._cjk_hit(cjk, fld, idf)
        if not words:
            return 0.0
        if len(words) == 1:
            return self._word_hit(words[0], fld)
        if all(w in fld.words for w in words):
            return Q_EXACT
        return 0.0

    def _unit_hit(self, unit: _Unit, doc: Document, idf: Mapping[str, float]) -> tuple[float, str]:
        """Best weighted hit of a query part in a document, and a short reason."""
        best, reason = 0.0, ""
        if unit.kind == "code":
            for key in unit.codes:
                weight = doc.codes.get(key, 0.0)
                if weight > best:
                    best, reason = weight, "id" if weight == W_ID else f"standard {unit.label}"
            if best == 0.0:  # "B31" also finds "B31.3", at a lower score
                for key in unit.codes:
                    for have, weight in doc.codes.items():
                        if have.startswith(key + ".") and weight * Q_PREFIX > best:
                            best, reason = weight * Q_PREFIX, f"standard {have.upper()} (from {unit.label})"
            return best, reason
        for fld in doc.fields:
            for label, words, cjk, quality in unit.alternatives:
                score = fld.weight * quality * self._alt_hit(words, cjk, fld, idf)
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
        docs = [d for d in self.documents if not pack or d.id.split("/", 1)[0] == pack]
        if group:
            key = self.group_key(group)
            docs = [d for d in docs if d.group == key]
        if standard:
            wanted, _ = self.parse(standard)
            idf0 = self._bigram_idf()
            docs = [d for d in docs if wanted and all(self._unit_hit(u, d, idf0)[0] > 0 for u in wanted)]
        exact = self._exact_id(query)
        units, corrections = self.parse(query or "")
        if not units and not exact:
            ranked = [(0.0, d, []) for d in sorted(docs, key=lambda d: d.id)]
            return self._result(ranked, limit, corrections, units, offset)
        idf_bigram = self._bigram_idf()
        n = max(1, len(self.documents))
        scored: list[tuple[float, Document, list[str]]] = []
        strong = 0  # matches of every query term in the id, the standard, the name or a keyword
        hits_per_unit: list[dict[str, tuple[float, str]]] = []
        for unit in units:
            hits = {}
            for doc in docs:
                score, reason = self._unit_hit(unit, doc, idf_bigram)
                if score > 0:
                    hits[doc.id] = (score, reason)
            hits_per_unit.append(hits)
        for doc in docs:
            total, reasons, matched = 0.0, [], 0
            for unit, hits in zip(units, hits_per_unit, strict=True):
                if doc.id in hits:
                    df = len(hits)
                    rarity = math.log(1.0 + n / df)
                    score, reason = hits[doc.id]
                    total += score * rarity
                    reasons.append(reason)
                    if unit.kind != "bonus":
                        matched += 1
            if exact and doc.id == exact:
                total += 100.0
                reasons.insert(0, "id")
            if total <= 0:
                continue
            counted = [u for u in units if u.kind != "bonus"]
            if counted:
                coverage = min(1.0, matched / len(counted))
                total *= 0.4 + 0.6 * coverage**2
            if (not counted or matched == len(counted)) and not any(r.startswith(_WEAK_FIELDS) for r in reasons):
                strong += 1
            scored.append((total, doc, reasons))
        scored.sort(key=lambda item: (-round(item[0], 9), item[1].id))
        return self._result(scored, limit, corrections, units, offset, strong)

    def _bigram_idf(self) -> dict[str, float]:
        cached = getattr(self, "_idf_cache", None)
        if cached is not None:
            return cached
        df: dict[str, int] = {}
        for doc in self.documents:
            grams: set[str] = set()
            for fld in doc.fields:
                grams |= fld.bigrams
            for g in grams:
                df[g] = df.get(g, 0) + 1
        n = max(1, len(self.documents))
        self._idf_cache = {g: math.log(1.0 + n / c) for g, c in df.items()}
        return self._idf_cache

    def _exact_id(self, query: str) -> str | None:
        text = (query or "").strip()
        if not text:
            return None
        lowered = text.lower()
        for doc in self.documents:
            if lowered in (doc.id.lower(), doc.short_id.lower()):
                return doc.id
        return None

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
        matched_ids = [doc.id for _, doc, _ in scored]
        rank = {calc_id: i for i, calc_id in enumerate(matched_ids)}
        items = []
        for score, doc, reasons in top:
            item = dict(doc.entry.summary_dict())
            if item.get("availability") == "hosted":
                item["note"] = "Runs on the hosted CalcBasis service only (closed-source implementation)."
            if doc.group:
                item["group"] = doc.group
            if units:
                item["score"] = round(score, 2)
                item["matched"] = reasons
            item["related"] = self._related(doc, shown, rank)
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
            "matches_by_group": dict(sorted(groups.items(), key=lambda kv: (-kv[1], kv[0]))),
            "spelling_corrections": corrections,
        }

    def _related(self, doc: Document, shown: set[str], rank: Mapping[str, int]) -> list[dict[str, str]]:
        out: list[dict[str, str]] = []
        seen = {doc.id}
        for calc_id in doc.related:
            other = self._by_id.get(calc_id)
            if other and calc_id not in seen:
                out.append({"id": calc_id, "name": other.entry.name, "why": "related"})
                seen.add(calc_id)
            if len(out) >= 5:
                return out
        if doc.group:
            # Same group, also matching this query, not already in the results.
            others = sorted(
                (d for d in self.documents if d.group == doc.group and d.id in rank and d.id not in shown),
                key=lambda d: rank[d.id],
            )
            for other in others:
                if other.id not in seen:
                    out.append({"id": other.id, "name": other.entry.name, "why": "same group, also matches"})
                    seen.add(other.id)
                if len(out) >= 5:
                    break
        return out


def build_index(
    entries: Iterable[Any],
    groups: Mapping[str, Mapping[str, str]] | None = None,
    calc_groups: Mapping[str, str] | None = None,
    extra_keywords: Mapping[str, Sequence[str]] | None = None,
    synonyms: Sequence[Sequence[str]] = (),
    names_zh: Mapping[str, str] | None = None,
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
                    codes[key] = max(codes.get(key, 0.0), weight)
        id_key = _SEP.sub(".", short_id.lower())
        parts = id_key.split(".")
        for i in range(2, len(parts) + 1):  # "b.02.long" is also found as "b.02"
            codes[".".join(parts[:i])] = W_ID
        documents.append(Document(calc_id, entry, group, tuple(getattr(entry, "related", ())), fields, codes, short_id))
    return SearchIndex(documents, groups, synonyms)
