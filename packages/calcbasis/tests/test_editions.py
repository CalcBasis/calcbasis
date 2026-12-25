"""The notice on calculations that follow an old edition of a standard."""

import re

import pytest
from calcbasis import editions
from calcbasis.model import LazyCalculation, PlannedCalculation, Source


def cite(*titles, note=None, year=None):
    return [Source(title=t, license_status="method_cited", note=note, year=year) for t in titles]


@pytest.mark.parametrize(
    ("title", "note", "cited", "current"),
    [
        ("ASCE 7-02, Minimum Design Loads for Buildings and Other Structures", None, "ASCE 7-02", "ASCE/SEI 7-22"),
        ("GB 50018-2002, clause 5.2.2", None, "GB 50018-2002", "GB/T 50018-2025"),
        ("GB 150.3-2011, clause 5", None, "GB/T 150-2011", "GB/T 150-2024"),
        (
            "Specifications for Aluminum Structures (Aluminum Construction Manual), first edition, 1967",
            None,
            "Specifications for Aluminum Structures, 1967",
            "Aluminum Design Manual, Part I: Specification for Aluminum Structures, 2026",
        ),
        (
            "Specifications for Aluminum Sheet Metal Work in Building Construction (Aluminum Construction Manual, section 5), "
            "second edition, 1971",
            None,
            "Specifications for Aluminum Sheet Metal Work in Building Construction, second edition, 1971",
            "Aluminum Sheet Metal Work in Building Construction (ASM 35), fourth edition, 2000",
        ),
        (
            "Aluminum Standards and Data 1982, seventh edition",
            None,
            "Aluminum Standards and Data 1982",
            "Aluminum Standards and Data 2024",
        ),
        (
            "Recommendations for Fatigue Design, IIW document IIW-1823-07, December 2008",
            None,
            "IIW-1823-07 (2008)",
            "IIW fatigue recommendations, third edition 2024",
        ),
        (
            "Aluminum Design Manual 2020, errata 1 (May 2020)",
            None,
            "Aluminum Design Manual 2020",
            "Aluminum Design Manual, Part I: Specification for Aluminum Structures, 2026",
        ),
        (
            "DNV-OS-E401, Helicopter Decks, October 2008",
            None,
            "DNV-OS-E401 (October 2008)",
            "DNV-OS-E401 (July 2022)",
        ),
        (
            "Aluminum Design Manual 1994, Specification for Aluminum Structures, section 4.8 Fatigue",
            None,
            "Aluminum Design Manual 1994",
            "Aluminum Design Manual, Part I: Specification for Aluminum Structures, 2026",
        ),
        ("DGJ 08-56-2012, Technical code for building curtain wall", None, "DGJ 08-56-2012", "DG/TJ 08-56-2019"),
        ("ISO 9083:2001, Calculation of load capacity", None, "ISO 9083:2001", None),
        (
            "ANSI/AISC 360, section E3",
            "Checked against the text of ANSI/AISC 360-16 (July 7, 2016); the 2022 edition was not read.",
            "ANSI/AISC 360-16",
            "ANSI/AISC 360-22",
        ),
    ],
)
def test_superseded(title, note, cited, current):
    notice = editions.source_notice(cite(title, note=note))
    assert notice["status"] == "superseded" and notice["reference_only"] is True
    assert [(e["cited"], e["current"]) for e in notice["editions"]] == [(cited, current)]
    assert notice["message"].startswith("This calculation follows an old edition")
    assert "reference only" in notice["message"]
    assert cited in editions.short_notice(cite(title, note=note))


@pytest.mark.parametrize(
    "titles",
    [
        ("ASCE/SEI 7-22, chapter 26",),
        ("ASCE 7-02, chapter 6", "ASCE/SEI 7-22, chapter 26"),  # compares the two
        ("Spring design (after GB 150.1-2011)",),  # an aside, not the method
        ("ANSI/AISC 341-16 and 341-22, Seismic Provisions, table D1.1",),
        ("ISO 281:2007",),
        ("ISO 15:19811",),
        ("EN 1993-1-8:2024",),
        ("Roark's Formulas for Stress and Strain",),
    ],
)
def test_not_marked(titles):
    assert editions.source_notice(cite(*titles)) is None
    assert editions.short_notice(cite(*titles)) is None


def test_section_that_names_the_current_edition():
    sources = [Source("ASCE/SEI 7, Design Loads", "method_cited", section="Table 26.11-1 (editions 7-16 and 7-22)")]
    assert editions.source_notice([*sources, *cite("SEI/ASCE 7-02, table 6-2")]) is None


def test_a_textbook_next_to_the_old_edition_does_not_soften_the_notice():
    notice = editions.source_notice(cite("ISO 286-1:1988, table 1", "Shigley's Mechanical Engineering Design"))
    assert notice["status"] == "superseded" and notice["reference_only"] is True


def test_one_old_standard_among_others():
    notice = editions.source_notice(cite("ASCE 7-02, table C3-1", "GB 50009-2012, appendix A"))
    assert notice["status"] == "partly_superseded" and notice["reference_only"] is False
    assert notice["message"].startswith("Part of this calculation follows an old edition")


def test_first_generation_eurocode_is_not_reference_only():
    sources = cite("EN 1993-1-1:2005, clause 6.3")
    notice = editions.source_notice(sources)
    assert notice["status"] == "transition" and notice["reference_only"] is False
    assert "30 March 2028" in notice["message"]
    assert editions.short_notice(sources) is None


def test_hosted_and_lazy_entries_carry_the_line():
    planned = PlannedCalculation("x/A", "A", "closed", "s", methods=("ASCE 7-02, 6.5",), availability="hosted")
    assert "ASCE 7-02" in planned.old_edition
    assert LazyCalculation("x/B", "B", "1.0.0", "open", "s", "m").old_edition is None


def test_entries_are_complete():
    cited = [e.cited for e in editions.EDITIONS]
    assert len(cited) == len(set(cited))
    for e in editions.EDITIONS:
        re.compile(e.pattern)
        assert e.status in ("superseded", "transition"), e.cited
        assert e.url.startswith("https://") and re.fullmatch(r"\d{4}-\d\d-\d\d", e.checked)
        # The replacement must not itself be listed as an old edition.
        assert not e.current or not editions.cited_editions([e.current])[0], e.cited


def test_search_describe_and_run_say_so():
    from calcbasis import api
    from calcbasis.model import Calculation, Output
    from calcbasis.registry import Registry

    registry = Registry()
    for short, title in (("OLD", "ASCE 7-02, 2.3"), ("NEW", "ASCE/SEI 7-22, 2.3")):
        registry.register(
            Calculation(
                id=f"x/{short}",
                name=f"{short} load",
                version="1.0.0",
                summary="A load.",
                inputs=(),
                outputs=(Output("load", "kN", "The load."),),
                formula=lambda values, ctx: {"load": 1.0},
                sources=(Source(title, "method_cited"),),
            )
        )
    for call in (api.describe_calculation, api.run_calculation):
        old = call("x/OLD", registry=registry)
        assert old["status"] == "ok" and old["edition_notice"]["reference_only"] is True
        assert "edition_notice" not in call("x/NEW", registry=registry)
    found = {c["id"]: c for c in api.search_calculations("load", registry=registry)["calculations"]}
    assert found["x/OLD"]["old_edition"].startswith("Old edition, reference only: ASCE 7-02")
    assert "old_edition" not in found["x/NEW"]
