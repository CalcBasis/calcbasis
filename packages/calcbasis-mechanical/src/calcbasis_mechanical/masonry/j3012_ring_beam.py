"""mechanical/J-3012 — ring beams and ring beams used as lintels (GB 50003)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import CONCRETE, SCOPE, gb50003, missing, scope_error

CALC_ID = "mechanical/J-3012"


_STEEL = {"HPB300": (270.0, 0.576), "HRB400": (360.0, 0.518)}  # design strength, limit x/h_0 of GB/T 50010


def _lintel(v) -> dict:
    deep, (strength, limit) = v["height"] - v["bar_distance"], _STEEL[v["steel"]]
    push = CONCRETE[v["concrete"]][0] * v["width"]
    rest = deep**2 - 2e6 * v["moment"] / push if deep > 0.0 else -1.0
    depth = deep - math.sqrt(rest) if rest >= 0.0 else math.inf
    if depth > limit * deep:
        raise scope_error(CALC_ID, "the ring beam is too low for this moment.", "Make it higher over the opening.")
    return {"lintel_bars": push * depth / strength, "compression_depth": depth}


def _formula(v, ctx):
    wall = v["wall_thickness"]
    least = 2.0 * wall / 3.0 if wall >= 240.0 else wall
    rules = {
        "narrow": (v["width"] >= least * (1.0 - 1e-9), "The ring beam is narrower than the code asks for."),
        "low": (v["height"] >= 120.0, "The ring beam is lower than 120 mm."),
        "few_bars": (v["bars"] >= 4 and v["bar_diameter"] >= 10.0, "The code asks for at least 4 bars of 10 mm."),
        "wide_stirrups": (v["stirrup_spacing"] <= 300.0, "The stirrups are more than 300 mm apart."),
    }
    for name, (met, text) in rules.items():
        if not met:
            ctx.warn(name, text)
    out = {
        "least_width": least,
        "bar_area": v["bars"] * math.pi * v["bar_diameter"] ** 2 / 4.0,
        "rules_met": float(all(met for met, _ in rules.values())),
    }
    if (v["opening"] is None) != (v["offset"] is None):
        raise missing(CALC_ID, "a ring beam cut by an opening needs opening and offset.", "Give both or none.")
    if v["opening"] is not None:
        out["lap"] = max(2.0 * v["offset"] / 1000.0, 1.0)
        out["extra_length"] = v["opening"] + 2.0 * out["lap"]
    if v["moment"] is not None:
        out |= _lintel(v)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ring beams and ring beams used as lintels (GB 50003)",
        version="1.0.0",
        summary="Least section and bars of a concrete ring beam in a masonry building, the lap of the extra ring beam where an opening cuts it, and the bars to add where the ring beam also works as a lintel.",
        keywords=(
            "ring beam",
            "bond beam",
            "tie beam",
            "lintel",
            "opening",
            "圈梁",
            "圈梁兼过梁",
            "附加圈梁",
            "搭接长度",
            "构造要求",
            "纵向钢筋",
            "minimum size of ring beam",
            "ring beam bars",
            "masonry building",
            "masonry",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("width", "Width of the ring beam.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("height", "Height of the ring beam.", unit="mm", symbol="h_b", hard_min=0.0, hard_min_exclusive=True),
            Param("bars", "Number of longitudinal bars.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "bar_diameter",
                "Diameter of the longitudinal bars.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stirrup_spacing",
                "Spacing of the stirrups.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening",
                "Clear width of the opening that cuts the ring beam.",
                unit="m",
                symbol="l_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "offset",
                "Distance between the centre lines of the ring beam and the extra one above the opening.",
                unit="mm",
                symbol="h_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Design moment of the lintel part, when the ring beam is a lintel too.",
                unit="kN*m",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_distance",
                "From the lower face to the centre of the lower bars.",
                unit="mm",
                symbol="a_s",
                required=False,
                default=40.0,
                default_reason="cover, stirrup and half a bar",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "concrete",
                "Concrete of the beam.",
                kind="choice",
                choices=("C20", "C25", "C30", "C35", "C40"),
                required=False,
                default="C25",
                default_reason="common for ring beams",
            ),
            Param(
                "steel",
                "Steel of the lintel bars.",
                kind="choice",
                choices=("HPB300", "HRB400"),
                required=False,
                default="HRB400",
                default_reason="common grade",
            ),
        ),
        outputs=(
            Output("least_width", "Least width of the ring beam.", "mm", "b_min"),
            Output("bar_area", "Area of the bars that the ring beam has.", "mm**2", "A_r"),
            Output("lap", "Lap of the extra ring beam with the cut one, at each side.", "m", "l_l"),
            Output("extra_length", "Length of the extra ring beam.", "m", "l_e"),
            Output("lintel_bars", "Bars to add below for the lintel.", "mm**2", "A_s"),
            Output("compression_depth", "Depth of the concrete in compression.", "mm", "x"),
            Output("rules_met", "1: all rules for the section are met. 0: at least one is not.", "1", "ok"),
        ),
        formulas=(
            "b ≥ 2/3·h for h ≥ 240 mm, else b ≥ h; h_b ≥ 120 mm",
            "l_l = max(2·h_v, 1 m), l_e = l_n + 2·l_l",
            "M = f_c·b·x·(h_0 - x/2), A_s = f_c·b·x/f_y",
        ),
        assumptions=(
            "The bars of the lintel come on top of those of the ring beam, as 7.1.5 asks.",
            "The extra ring beam has the same section and bars as the cut one.",
        ),
        limitations=(
            SCOPE,
            "Which floors need a ring beam is in 7.1.2 to 7.1.4, and for earthquakes in GB/T 50011, 7.3.3 and 7.3.4, with more bars.",
            "The shear of the lintel and its bearing on the wall need their own check.",
        ),
        sources=(
            gb50003("7.1.5", "Section, bars, lap of the extra ring beam, and the rule for lintels."),
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Bending of the lintel part",
                note="Rectangular concrete section with bars below only, stress block with α_1 = 1 as in GB/T 50010.",
            ),
        ),
        related=(
            "mechanical/J-3001",
            "mechanical/J-3002",
            "mechanical/J-4001",
        ),
        formula=_formula,
    )
)
