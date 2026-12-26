"""mechanical/J-4505 — remaining service life of old masonry (GB 50292)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb50292, wrong

CALC_ID = "mechanical/J-4505"


_CLASSES = {"I-A": 0, "I-B": 1, "I-C": 2, "II-C": 2, "III": 2, "II-D": 3, "II-E": 4}
_LEAST = {  # Table E.2.1, for the classes above
    "fired": (10.0, 10.0, 15.0, 20.0, 20.0),
    "autoclaved": (15.0, 15.0, 20.0, 20.0, 25.0),
    "concrete_brick": (15.0, 15.0, 20.0, 20.0, 25.0),
    "concrete_block": (7.5, 10.0, 10.0, 15.0, 20.0),
    "cement": (2.5, 5.0, 7.5, 10.0, 15.0),
    "lime": (2.5, 5.0, None, None, None),
}
_GRADES = {
    "fired": (7.5, 10.0, 15.0, 20.0, 25.0, 30.0),
    "autoclaved": (10.0, 15.0, 20.0, 25.0),
    "concrete_brick": (10.0, 15.0, 20.0, 25.0, 30.0),
    "concrete_block": (3.5, 5.0, 7.5, 10.0, 15.0, 20.0),
    "mortar": (1.0, 2.5, 5.0, 7.5, 10.0, 15.0),
}
_DAMAGE = {"none": 50.0, "light_weathering": 30.0, "light_frost": 20.0, "deep_weathering": 15.0, "wide_frost": 10.0}
_WEAKER = {
    "none": 40.0,
    "light_weathering": 20.0,
    "light_frost": 10.0,
    "deep_weathering": 10.0,
    "wide_frost": 5.0,
}  # E.2.3
_BARS = (  # Table E.3.2: for 30, 40 and 50 years the least mortar grade and cover in mm
    ((7.5, 35.0), (10.0, 35.0), (10.0, 42.0)),
    ((10.0, 40.0), (10.0, 45.0), (15.0, 45.0)),
    ((15.0, 40.0), (15.0, 49.0), (15.0, 55.0)),
    ((15.0, 50.0), (15.0, 58.0), (15.0, 64.0)),
)


def _short(grades: tuple, grade: float, least: float) -> int:
    """How many grades below the least one the tested grade lies."""
    reached = [i for i, x in enumerate(grades) if grade >= x * (1.0 - 1e-9)]
    return max(grades.index(least) - (reached[-1] if reached else -1), 0)


def _from_age(age: float, covered: bool) -> float:
    if age <= 10.0:
        left = 50.0
    elif age <= 50.0:
        left = 60.0 - age
    else:
        left = max(60.0 - age, 0.0)
    return left + (10.0 if covered else 0.0)


def _from_bars(v) -> float:
    kind = v["environment"]
    if kind in ("III", "II-E"):
        raise wrong(
            CALC_ID,
            f"the standard has no cover for plain bars in the joints in class {kind}.",
            "Leave bar_cover out and look at 5.3.3 of Annex E: plain bars fail in class III.",
        )
    row = _BARS[_CLASSES[kind]]
    life = [
        y for y, (m, c) in zip((30.0, 40.0, 50.0), row, strict=True) if v["mortar_grade"] >= m and v["bar_cover"] >= c
    ]
    return max((life[-1] if life else 0.0) - v["age"], 0.0)


def _formula(v, ctx):
    at, covered = _CLASSES[v["environment"]], v["covered"] == "yes"
    units, mortars = _GRADES[v["unit_kind"]], _GRADES["mortar"]
    unit, mortar = _LEAST[v["unit_kind"]][at], _LEAST[v["mortar_kind"]][at]
    if mortar is None:
        raise wrong(
            CALC_ID,
            "the standard has no lime mortar for these surroundings.",
            "Lime mortar only fits class I-A and I-B.",
        )
    if covered:  # note 1 of Table E.2.1
        unit = units[units.index(unit) - 1]
        mortar = max(mortars[mortars.index(mortar) - 1], 2.5)
    steps = max(_short(units, v["unit_grade"], unit), _short(mortars, v["mortar_grade"], mortar))
    out = {"least_unit": unit, "least_mortar": mortar, "steps_short": steps}
    out["life_by_age"] = _from_age(v["age"], covered)
    out["life_by_damage"] = _DAMAGE[v["damage"]] if steps == 0 else _WEAKER[v["damage"]] if steps == 1 else 0.0
    lives = [out["life_by_age"], out["life_by_damage"]]
    if steps == 1:
        ctx.warn(
            "one_grade_short", "Bricks or mortar are one grade too weak, so the years by damage are lower (E.2.3)."
        )
    if steps > 1:
        ctx.warn(
            "not_durable", "Bricks or mortar are two or more grades too weak. The wall is not durable enough (E.2.4)."
        )
    if v["age"] > 50.0:
        ctx.warn(
            "beyond_table", "The standard gives values up to 50 years in use. The line goes on to 0 at 60 years here."
        )
    if v["bar_cover"] is not None:
        out["life_by_bars"] = _from_bars(v)
        lives.append(out["life_by_bars"])
    out["remaining_life"] = min(lives)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Remaining service life of old masonry (GB 50292)",
        version="1.0.0",
        summary="Years that an old masonry wall can still be expected to last, from its age, the damage by weather and frost, the grades of bricks and mortar and, where there are bars in the joints, their cover.",
        keywords=(
            "durability",
            "service life",
            "weathering",
            "frost damage",
            "old building",
            "耐久性评估",
            "剩余耐久年限",
            "风化",
            "冻融损伤",
            "灰缝钢筋",
            "masonry",
            "砌体结构",
            "GB 50292",
        ),
        inputs=(
            Param(
                "environment",
                "Class of the surroundings of GB 50292, Table 4.2.5. I: normal air, A dry inside, B damp inside or sheltered, C wet and dry by turns. II: frost, C light to E strong. III: sea air or salt.",
                kind="choice",
                choices=("I-A", "I-B", "I-C", "II-C", "III", "II-D", "II-E"),
            ),
            Param(
                "unit_kind",
                "Kind of brick or block.",
                kind="choice",
                choices=("fired", "autoclaved", "concrete_brick", "concrete_block"),
                required=False,
                default="fired",
                default_reason="common in old houses",
            ),
            Param(
                "unit_grade",
                "Grade MU of the bricks or blocks from tests.",
                symbol="MU",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mortar_kind",
                "Kind of mortar.",
                kind="choice",
                choices=("cement", "lime"),
                required=False,
                default="cement",
                default_reason="common mortar",
            ),
            Param(
                "mortar_grade", "Grade M of the mortar from tests.", symbol="M", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("age", "Years in use.", unit="yr", symbol="t_u", hard_min=0.0),
            Param(
                "damage",
                "none: no damage. light_weathering: slight weathering. light_frost: slight frost or chemical damage in places. deep_weathering: large areas, down to 20 mm. wide_frost: light frost or chemical damage over large areas.",
                kind="choice",
                choices=("none", "light_weathering", "light_frost", "deep_weathering", "wide_frost"),
            ),
            Param(
                "covered",
                "yes: plaster or cladding without clear defects.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="bare wall",
            ),
            Param(
                "bar_cover",
                "Cover of the bars in the joints with mortar, if there are bars.",
                unit="mm",
                symbol="c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "remaining_life",
                "Years left, the lowest of the assessments. 0: the wall does not meet the rules for durability.",
                "yr",
                "t_sc",
            ),
            Output("life_by_age", "Years left from the age.", "yr", "t_a"),
            Output("life_by_damage", "Years left from the damage.", "yr", "t_d"),
            Output("life_by_bars", "Years left from the cover of the bars.", "yr", "t_b"),
            Output("least_unit", "Least grade of the bricks or blocks.", "1", "MU_min"),
            Output("least_mortar", "Least grade of the mortar.", "1", "M_min"),
            Output("steps_short", "Grades that the bricks or the mortar are short, the worse one.", "1", "n_s"),
        ),
        formulas=(
            "t_sc = min(t_a, t_d, t_b)",
            "t_a: 50 up to 10 years, 30 at 30, 10 at 50, on straight lines; + 10 with plaster",
            "t_d: 50, 30, 20, 15, 10 by damage; 10 less for one grade short; 0 for two",
        ),
        assumptions=(
            "Straight lines between the ages that the standard names, as E.2.1 allows. Beyond 50 years the line goes on; that is a choice made here.",
            "One grade short without any damage counts like the other cases of E.2.3: 10 years less. The standard only speaks of walls with damage.",
            "Table values for the bars without interpolation.",
        ),
        limitations=(
            "Follows GB 50292-2015, Annex E. Look for a later edition before you report a result.",
            "The years are a judgement from experience. The standard allows 5 years up or down for the state that is found on site.",
            "Large areas weathered 20 mm deep or more, frost damage deeper than 15 mm or mortar that crumbles mean that the wall fails, whatever the numbers say (E.2.4). Bars with mortar cover in faces need Annex C.",
        ),
        sources=(
            gb50292("E.2.1 to E.2.4", "Least grades, years by age and by damage."),
            gb50292("E.3.2 to E.3.4", "Years for bars in the joints."),
        ),
        related=(
            "mechanical/J-4503",
            "mechanical/J-4504",
            "mechanical/J-4511",
            "mechanical/J-1406",
        ),
        formula=_formula,
    )
)
