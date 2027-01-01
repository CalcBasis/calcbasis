"""search_calculations: query -> expected calculations (search_cases.yaml), filters and result shape."""

from __future__ import annotations

import multiprocessing
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import calcbasis_mechanical  # noqa: F401  (registers the calculations and search terms)
import pytest
import yaml
from calcbasis import api
from calcbasis.registry import default_registry
from calcbasis.search import code_keys, strip_question, tokenize, within_one_edit

CASES = yaml.safe_load((Path(__file__).parent / "search_cases.yaml").read_text(encoding="utf-8"))
QUESTIONS = yaml.safe_load((Path(__file__).parent / "search_questions.yaml").read_text(encoding="utf-8"))


def _full(short: str) -> str:
    return short if "/" in short else f"mechanical/{short}"


@pytest.mark.parametrize(
    "case",
    CASES,
    ids=[
        c["query"] + (f" [{c.get('group') or c.get('standard')}]" if c.get("group") or c.get("standard") else "")
        for c in CASES
    ],
)
def test_query_finds_expected(case: dict) -> None:
    top = case.get("top", 3)
    found = api.search_calculations(case["query"], limit=top, group=case.get("group"), standard=case.get("standard"))
    assert found["status"] == "ok", found
    ids = [c["id"] for c in found["calculations"]]
    for expected in case["expect"]:
        assert _full(expected) in ids, f"{expected} not in the first {top} for {case['query']!r}: {ids}"
    for absent in case.get("absent", []):
        assert _full(absent) not in ids, f"{absent} should not be returned for {case['query']!r}: {ids}"


def test_enough_cases() -> None:
    assert len(CASES) >= 50


def test_designations_normalise() -> None:
    assert tokenize("ASME B31.3").codes == tokenize("b31-3").codes == {"b31.3"}
    assert tokenize("B 31.3").codes == {"b31.3"}
    assert "1993.1.8" in tokenize("EN 1993-1-8").codes
    assert "b31.3" not in tokenize("B31.1").codes
    assert code_keys("gb50017") == {"gb50017", "50017"}


def test_one_edit() -> None:
    assert within_one_edit("torqe", "torque")
    assert within_one_edit("pressrue", "pressure")
    assert not within_one_edit("torque", "tongue2")


def test_result_shape() -> None:
    found = api.search_calculations("weld fatigue", limit=3)
    first = found["calculations"][0]
    assert first["group"] == "welds"
    assert first["matched"] and all(isinstance(r, str) for r in first["matched"])
    assert isinstance(first["related"], list) and 1 <= len(first["related"]) <= 3
    assert set(first["related"][0]) == {"id", "name"}
    shown = {c["id"] for c in found["calculations"]}
    assert not shown & {r["id"] for c in found["calculations"] for r in c.get("related", [])}
    assert found["total_matches"] >= 3
    assert "welds" in found["matches_by_group"]


def test_spelling_correction_reported() -> None:
    found = api.search_calculations("torqe")
    assert found["spelling_corrections"] == [{"from": "torqe", "to": "torque"}]


def test_hosted_entries_are_marked() -> None:
    found = api.search_calculations("bolt fatigue", limit=3)
    hosted = [c for c in found["calculations"] if c["id"] == "mechanical/B-08"]
    assert hosted and hosted[0]["availability"] in ("hosted", "available")
    if hosted[0]["availability"] == "hosted":
        assert "hosted" in hosted[0]["note"]


def test_unknown_group_is_an_error() -> None:
    found = api.search_calculations("fatigue", group="no-such-group")
    assert found["status"] == "error"
    assert "welds" in found["error"]["details"]["groups"]


def test_group_by_chinese_name() -> None:
    found = api.search_calculations("", group="焊接接头", limit=50)
    assert found["status"] == "ok"
    assert {c["group"] for c in found["calculations"]} == {"welds"}


def test_empty_query_lists_everything() -> None:
    found = api.search_calculations("", limit=50)
    assert len(found["calculations"]) == 50
    assert found["total_matches"] == len(default_registry.index().documents)


def test_every_calculation_has_chinese_keywords() -> None:
    missing = [
        doc.id
        for doc in default_registry.index().documents
        if not any("一" <= ch <= "鿿" for k in default_registry.search_keywords(doc.id) for ch in k)
    ]
    assert not missing, f"no Chinese keyword: {missing}"


def test_every_calculation_has_a_chinese_name() -> None:
    docs = default_registry.index().documents
    missing = [doc.id for doc in docs if not default_registry.name_zh(doc.id)]
    assert not missing, f"add these to names_zh.py: {missing}"
    from calcbasis_mechanical.names_zh import NAMES_ZH

    stale = sorted(set(NAMES_ZH) - {doc.id for doc in docs})
    assert not stale, f"names_zh.py has ids that do not exist: {stale}"


def test_paging_reads_every_match_once() -> None:
    first = api.search_calculations("", group="bolted-joints", limit=50)
    total = first["total_matches"]
    assert total > 50 and first["offset"] == 0 and first["next_offset"] == 50
    rest = api.search_calculations("", group="bolted-joints", limit=50, offset=first["next_offset"])
    assert "next_offset" not in rest
    ids = [c["id"] for c in first["calculations"] + rest["calculations"]]
    assert len(ids) == total == len(set(ids))


def test_organisation_alone_finds_its_standards() -> None:
    with_number = {c["id"] for c in api.search_calculations("VDI 2230", limit=50)["calculations"]}
    alone = {c["id"] for c in api.search_calculations("VDI", limit=50)["calculations"]}
    assert with_number and with_number <= alone


def test_strong_matches_leave_out_group_only_hits() -> None:
    found = api.search_calculations("bolt", limit=5)
    assert 0 < found["strong_matches"] < found["total_matches"]


def test_an_id_is_a_strong_match() -> None:
    for query in ("V-5001", "mechanical/V-5001", "b-202"):
        found = api.search_calculations(query, limit=1)
        assert found["strong_matches"] >= 1
        assert found["calculations"][0]["id"].lower().endswith(query.lower())


def _found(query: str) -> list[str]:
    return [c["id"] for c in api.search_calculations(query)["calculations"]]


def test_questions_hit_rate() -> None:
    """Plain questions (search_questions.yaml): how often the answer is first, and within the default five.

    The rate is over all questions, so they stay one test. There are thousands of them and each one searches the
    whole catalog, so they are shared out over the processors.
    """
    with ProcessPoolExecutor(mp_context=multiprocessing.get_context("spawn")) as pool:
        answers = list(pool.map(_found, [case["query"] for case in QUESTIONS], chunksize=50))
    first = within_five = 0
    missed = []
    for case, ids in zip(QUESTIONS, answers, strict=True):
        accept = {_full(i) for i in case["accept"]}
        assert len(ids) <= 5
        first += bool(ids and ids[0] in accept)
        hit = bool(accept & set(ids))
        within_five += hit
        if not hit:
            missed.append(case["query"])
    n = len(QUESTIONS)
    assert n >= 250
    assert within_five / n >= 0.95, f"answer within the first five for {within_five} of {n}; missed: {missed}"
    assert first / n >= 0.85, f"answer first for only {first} of {n}"


def test_values_and_question_words_are_not_searched() -> None:
    assert tokenize(strip_question("what preload do I get from 40 bar on a 6 inch pipe at 200 C")).words == [
        "what", "preload", "do", "i", "get", "from", "on", "a", "pipe", "at",
    ]  # fmt: skip
    assert strip_question("保温层要多厚").split() == ["保温层要", "厚度"]
    units, _ = default_registry.index().parse("how much torque should I tighten an M20 10.9 bolt to")
    assert sorted(u.label for u in units) == ["bolt", "property class", "tighten", "torque"]
    # A standard keeps its number.
    assert "b31.3" in tokenize(strip_question("ASME B31.3 at 40 bar")).codes
    assert "1993.1.8" in tokenize(strip_question("EN 1993-1-8 M20")).codes


def test_size_implies_subject() -> None:
    found = api.search_calculations("M16 拧多大扭矩", limit=3)
    assert {c["group"] for c in found["calculations"]} == {"bolted-joints"}
    found = api.search_calculations("what preload do I get from 200 Nm on an M16", limit=5)
    assert {"mechanical/B-02-short", "mechanical/B-02-long"} <= {c["id"] for c in found["calculations"]}


def test_bolt_torque_in_everyday_words() -> None:
    found = api.search_calculations("bolt torque for preload M12 class 8.8", limit=5)
    assert found["strong_matches"] >= 1 and found["calculations"][0]["id"] == "mechanical/B-202"
    assert "mechanical/B-02-short" in {c["id"] for c in found["calculations"]}
    for query in ("nut factor", "bolt torque", "K factor bolt torque", "torque preload"):
        found = api.search_calculations(query, limit=5)
        assert found["strong_matches"] and "mechanical/B-02-short" in {c["id"] for c in found["calculations"]}, query


def test_standard_not_in_catalog_is_reported() -> None:
    found = api.search_calculations("DIN 18800 fillet weld")
    assert found["standards_not_found"] == ["DIN18800"]
    assert "DIN18800" in found["standards_note"]
    assert "standards_not_found" not in api.search_calculations("EN 1993-1-8 fillet weld")
    assert "standards_not_found" not in api.search_calculations("M16 bolt at 200 Nm, 1500 mm long")


def test_default_reply_is_short() -> None:
    import json

    found = api.search_calculations("bolt tightening torque")
    assert len(found["calculations"]) == 5
    assert len(json.dumps(found, ensure_ascii=False)) < 6000
    # a broad query lists only the largest groups, the best one first
    counts = list(found["matches_by_group"].values())
    assert len(counts) == 12
    assert counts == sorted(counts, reverse=True)


def test_one_phrase_beats_scattered_words() -> None:
    """A calculation whose name or keyword is the query stands above those that have its words here and there."""
    index = default_registry.index()
    units, _ = index.parse("aluminium column buckling")
    parts = [(unit, 1.0) for unit in units]
    whole = index._phrase_match(parts, "buckling of aluminium columns")
    longer = index._phrase_match(parts, "aluminium column buckling with a weld at the foot, fire and fatigue")
    partly = index._phrase_match(parts, "aluminium column")
    assert whole > 0.95 and whole > longer > 0 and whole > partly > 0
    assert index._phrase_match(parts, "bolt torque") == 0.0


def test_first_results_are_the_same_for_every_page_size() -> None:
    long = [c["id"] for c in api.search_calculations("bolt torque", limit=50)["calculations"]]
    paged = [
        c["id"]
        for start in range(0, 50, 5)
        for c in api.search_calculations("bolt torque", offset=start)["calculations"]
    ]
    assert long == paged


@pytest.mark.parametrize("written", ["B-02-long", "b-02-long", " MECHANICAL/b-02-LONG "])
def test_id_without_pack_or_in_another_case(written: str) -> None:
    described = api.describe_calculation(written)
    assert described["id"] == "mechanical/B-02-long" and described["available_versions"]


def test_unknown_id_names_the_closest() -> None:
    error = api.run_calculation("mechanical/bolt-torque", {})["error"]
    assert error["code"] == "unknown_calculation"
    closest = error["details"]["closest"]
    assert 1 <= len(closest) <= 3 and all(c["id"] in error["hint"] for c in closest)


@pytest.mark.parametrize(
    "query",
    [
        "presure vesel thicknes",
        "螺栓拧多大扭矩",
        "弯曲后外侧减薄",
        "柱",
        "EN 1993 weld",
        "B31 pipe",
        "beam-column 焊缝",
    ],
)
def test_index_leaves_nothing_out(query: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Looking only at the documents the inverted index names gives the same answer as looking at all."""
    index = default_registry.index()
    quick = index.search(query, limit=50)
    monkeypatch.setattr(index, "_citing", lambda codes: range(len(index.documents)))
    monkeypatch.setattr(index, "_holding", lambda words, cjk: range(len(index.documents)))
    assert index.search(query, limit=50) == quick


@pytest.mark.parametrize(
    ("query", "read", "expect"),
    [
        ("焊逢强度", "焊缝强度", "焊缝"),
        ("轴成寿命", "轴承寿命", "轴承"),
        ("齿论接触应力", "齿轮", "齿轮"),
        ("弹黄刚度", "弹簧刚度", "弹簧"),
        ("压力溶器壁厚", "压力容器", "压力容器"),
        ("luoshuan niuju", "螺栓 扭矩", "螺栓"),
        ("luo shuan niu ju", "螺栓 扭矩", "螺栓"),
        ("fenghezai", "风荷载", "风荷载"),
    ],
)
def test_chinese_by_sound(query: str, read: str, expect: str) -> None:
    found = api.search_calculations(query)
    assert read in [c["to"] for c in found["spelling_corrections"]]
    index = default_registry.index()
    first = next(d for d in index.documents if d.id == found["calculations"][0]["id"])
    assert any(expect in fld.cjk for fld in first.fields)


@pytest.mark.parametrize("query", ["办公室需要多少新风", "图纸没标公差", "棱线是六十度", "用两根量棒测量"])
def test_everyday_chinese_words_are_not_slips(query: str) -> None:
    assert not api.search_calculations(query).get("spelling_corrections")


def test_correct_chinese_is_left_alone() -> None:
    """Words of a question that happen to sound like a term must rarely be taken for a slip."""
    index = default_registry.index()
    queries = [case["query"] for case in QUESTIONS if any("㐀" <= ch <= "鿿" for ch in case["query"])]
    changed = [q for q in queries if any("㐀" <= ch <= "鿿" for c in index.parse(q)[1] for ch in c["to"])]
    assert len(changed) / len(queries) < 0.01, changed


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("风荷载计算", "L-4005"),
        ("轴的直径计算", "M-2006"),
        ("风机功率", "Q-6001"),
        ("水泵功率", "P-338"),
        ("pipe stress", "P-603"),
        ("steel beam design", "G-3015"),
        ("钢梁设计", "G-3201"),
        ("热膨胀", "P-601"),
    ],
)
def test_common_short_queries_find_the_common_calculation(query: str, expected: str) -> None:
    # Hundreds of calculations have these words; the one that has them as a keyword must not drown.
    assert expected in [c["id"].split("/")[1] for c in api.search_calculations(query)["calculations"]]
