"""mechanical/N-1207 — fine dust the people in a room give off."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_461_SOURCES

CALC_ID = "mechanical/N-1207"


def _formula(v, ctx):
    people, area = v["occupants"], v["floor_area"]
    volume = area * v["room_height"]
    density = people / area
    per_person = volume / people if people > 0 else None
    tall = v["room_height"] > 5.0
    counted = density > 0.4 or (tall and per_person is not None and per_person < 6.25)
    if tall and density > 0.4 and (per_person is None or per_person >= 6.25):
        ctx.warn(
            "tall_space",
            "The room is taller than 5 m and each person has 6.25 m³ or more, so the explanation lets the dust of "
            "the people be left out even though they stand close together.",
        )
        counted = False
    people_strength = people * v["person_strength"] if counted else 0.0
    rows = v["other_sources"] or ()
    other = sum(r["strength"] for r in rows)
    total = people_strength + other
    return {
        "total_strength": total,
        "people_strength": people_strength,
        "other_strength": other,
        "density": density,
        "volume_per_person": per_person,
        "strength_per_area": total / area,
        "strength_per_volume": total / volume,
        "people_counted": 1.0 if counted else 0.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Source strength of fine dust in a room: people and the other sources (JGJ/T 461)",
        version="1.0.0",
        summary=(
            "Source strength of PM2.5 inside a room after clause 3.4.1 of JGJ/T 461: the dust the people "
            "themselves raise, which counts only where they stand close enough together, plus every other source "
            "that is given, with the strength per m² of floor and per m³ of room."
        ),
        keywords=(
            "indoor PM2.5 source strength",
            "dust from people",
            "fine dust of a room",
            "source strength of a room",
            "JGJ/T 461 source strength",
            "室内PM2.5源强",
            "人员散发颗粒物",
            "颗粒物源强",
            "人员密度",
            "室内污染源",
        ),
        inputs=(
            Param("occupants", "People in the room.", symbol="n", hard_min=0.0, hard_max=10000.0, whole=True),
            Param(
                "floor_area", "Floor area of the room.", unit="m**2", symbol="A", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "room_height",
                "Height of the room, for the volume each person has. A room taller than about 5 m counts as a tall space.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
                default=3.0,
                default_reason="a usual room",
            ),
            Param(
                "person_strength",
                "Dust one person raises. Table 3.4.1 gives 0.9 µg/h for each person.",
                unit="ug/h",
                symbol="G_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                default=0.9,
                default_reason="the value of table 3.4.1",
            ),
            Param(
                "other_sources",
                "Other sources of fine dust in the room, each with its own strength. Leave the table out where there are none.",
                kind="table",
                min_rows=1,
                max_rows=30,
                required=False,
                fields=(Param("strength", "Strength of this source.", unit="ug/h", symbol="G_pmi", hard_min=0.0),),
            ),
        ),
        outputs=(
            Output("total_strength", "Source strength of the room in all.", "ug/h", "G_pm"),
            Output("people_strength", "Strength of the people.", "ug/h", "G_pmp"),
            Output("other_strength", "Strength of the other sources.", "ug/h", "G_pmo"),
            Output("density", "People per m² of floor.", "1/m**2", "d"),
            Output("volume_per_person", "Room volume each person has.", "m**3", "v_p"),
            Output("strength_per_area", "Strength per m² of floor.", "ug/(h*m**2)", "g_A"),
            Output("strength_per_volume", "Strength per m³ of room.", "ug/(h*m**3)", "g_V"),
            Output(
                "people_counted",
                "1 when the people are counted as a source, 0 when the standard lets them be left out.",
                "1",
                "c",
            ),
        ),
        formulas=(
            "G_pm = Σ G_pmi",
            "people: G_pmp = n·G_p when d > 0.4 /m², or when v_p < 6.25 m³ in a tall space",
            "d = n/A, v_p = A·H/n",
        ),
        assumptions=(
            (
                "The room has nobody smoking in it, and nobody smokes within 10 m of a door, an opening window or the "
                "fresh air intake, which is what the standard sets as the design case."
            ),
            "Cooking and equipment are taken out by local exhaust, so the standard does not count them here.",
            "The dust does not settle, stick together or react, as clause 3.4.1 of the explanation says.",
        ),
        limitations=(
            (
                "The 0.9 µg/h for each person is for the dust a person raises by moving, not for what they breathe "
                "out or bring in on their clothes."
            ),
            (
                "Where the people stand further apart than 0.4 per m², the standard lets their dust be left out. This "
                "calculation still reports what it would be."
            ),
            (
                "A source of cooking, printing or burning is not in table 3.4.1. Its strength has to be measured or "
                "taken from the literature and given in the table."
            ),
            (
                "The strength is the first step; the concentration in the room follows from the fresh air, the "
                "filters and the deposition. Use mechanical/N-1209 or mechanical/N-1210 for it."
            ),
        ),
        sources=(JGJ_461_SOURCES,),
        related=(
            "mechanical/N-1209",
            "mechanical/N-1210",
            "mechanical/N-1204",
            "mechanical/N-1208",
        ),
        formula=_formula,
    )
)
