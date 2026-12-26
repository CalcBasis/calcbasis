"""mechanical/J-9402 — wood pole for an overhead line (IS 5978)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import KGF, TIMBER_STATICS, is5978, scope_error

CALC_ID = "mechanical/J-9402"


_CLASSES = (1350.0, 1100.0, 850.0, 700.0, 550.0, 400.0, 300.0)  # least breaking load in kgf, 5.1


def _formula(v, ctx):
    high, bottom, top = v["height"], v["ground_diameter"] / 1000.0, v["top_diameter"] / 1000.0
    if top > bottom:
        raise scope_error(CALC_ID, "the pole is thicker at the top.", "Check the diameters.")
    if high <= 1.0 or any(row["height"] > high for row in v["wires"]):
        raise scope_error(CALC_ID, "a wire hangs above the pole, or the pole is below 1 m.", "Check the heights.")
    span = (v["span_left"] + v["span_right"]) / 2000.0  # N/m to kN
    wires = [(row["height"], row["number"] * row["wind"] * span) for row in v["wires"]]
    face = v["wind_pressure"] * 2.0 / 3.0  # a round pole takes two thirds of the pressure

    def moment(z: float) -> float:
        rest = high - z
        here = bottom - (bottom - top) * z / high
        return face * rest**2 * (here + 2.0 * top) / 6.0 + sum(f * (h - z) for h, f in wires if h > z)

    def safety(z: float) -> float:
        here = bottom - (bottom - top) * z / high
        return math.pi * here**3 / 32.0 * v["rupture"] * 1000.0 / moment(z)

    # weakest section: a fine search that keeps the ground as its first point
    place = min((k * high / 400.0 for k in range(396)), key=safety)
    pole, line = face * high**2 * (bottom + 2.0 * top) / 6.0, sum(h * f for h, f in wires)
    total = pole + line
    least = min(safety(0.0), safety(place))
    need = v["safety"] * total / (high - 0.6)
    grade = [i for i, load in enumerate(_CLASSES, 1) if need * 1000.0 / KGF <= load * (1.0 + 1e-9)]
    if least < v["safety"] * (1.0 - 1e-9):
        ctx.warn("too_weak", "The factor of safety is too low. Take a thicker pole or shorter spans.")
    if not grade:
        ctx.warn("beyond_classes", "The line needs more than class 1. Use a stay, two poles or shorter spans.")
    return {
        "utilization": v["safety"] / least,
        "safety_ground": safety(0.0),
        "safety_critical": least,
        "moment": total,
        "pole_moment": pole,
        "wire_moment": line,
        "resistance": safety(0.0) * total,
        "critical_height": place,
        "needed_load": need,
        "pole_load": safety(0.0) * total / (high - 0.6),
        "pole_class": grade[-1] if grade else 0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wood pole for an overhead line (IS 5978)",
        version="1.0.0",
        summary="Moment at the ground of a wood pole from the wind on the pole and the wires, its factor of safety, and the class of pole that the line needs.",
        keywords=(
            "utility pole",
            "wood pole",
            "overhead line",
            "wind on wires",
            "pole class",
            "木电杆",
            "架空线路",
            "导线风荷载",
            "倾覆弯矩",
            "电杆等级",
            "timber",
            "木结构",
            "IS 5978",
            "India",
        ),
        inputs=(
            Param("height", "Height above the ground.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "ground_diameter",
                "Diameter at the ground.",
                unit="mm",
                symbol="D_G",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "top_diameter", "Diameter at the top.", unit="mm", symbol="D_T", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "wind_pressure",
                "Design wind pressure on a flat face.",
                unit="kPa",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wires",
                "Wires, one row for each height.",
                kind="table",
                fields=(
                    Param(
                        "height",
                        "Height above the ground.",
                        unit="m",
                        symbol="L_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "wind",
                        "Wind on one wire for each metre.",
                        unit="N/m",
                        symbol="P_c",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("number", "Number of wires at this height.", symbol="n_i", hard_min=1.0, whole=True),
                ),
                min_rows=1,
                max_rows=20,
            ),
            Param("span_left", "Span to one side.", unit="m", symbol="S_1", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "span_right", "Span to the other side.", unit="m", symbol="S_2", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "rupture",
                "Modulus of rupture of the green wood.",
                unit="MPa",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "safety",
                "Factor of safety that is asked for. The code wants 2.5 at least.",
                symbol="F_s",
                required=False,
                default=2.5,
                default_reason="least value of 8.5",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization, the largest of the checks. Safe up to 1.", "1", "u"),
            Output("safety_ground", "Factor of safety at the ground.", "1", "F_G"),
            Output("safety_critical", "Lowest factor of safety along the pole.", "1", "F_c"),
            Output("moment", "Moment at the ground.", "kN*m", "M"),
            Output("pole_moment", "Part from the wind on the pole.", "kN*m", "M_p"),
            Output("wire_moment", "Part from the wind on the wires.", "kN*m", "M_c"),
            Output("resistance", "Moment at the ground that breaks the pole.", "kN*m", "M_u"),
            Output("critical_height", "Height of the weakest section above the ground.", "m", "z_c"),
            Output("needed_load", "Breaking load at 0.6 m from the top that the line needs.", "kN", "W_n"),
            Output("pole_load", "Breaking load of this pole at 0.6 m from the top.", "kN", "W_u"),
            Output(
                "pole_class",
                "Strength class that the line needs, 1 (strongest) to 7. 0: stronger than class 1.",
                "1",
                "class",
            ),
        ),
        formulas=(
            "M_p = P·H²·(D_G + 2·D_T)/9, M_c = Σ n_i·P_c·L_i·(S_1 + S_2)/2",
            "F_G = π·D_G³/32·R/(M_p + M_c) ≥ F_s",
            "W_n = F_s·M/(H - 0.6 m)",
        ),
        assumptions=(
            "The pole gets thinner on a straight line. The code counts two thirds of the wind pressure on its round face.",
            "The weakest section is searched along the pole, in place of the rule of the code that it lies where the diameter is 1.5 times the one at the resultant load. For a single load both agree.",
        ),
        limitations=(
            "Follows IS 5978:1970 with its two amendments. Values of wind and the legal factor of safety come from the rules of the country.",
            "Only for straight parts of a line, where the wires pull evenly. At an angle or an end use a stay, see mechanical/J-9404.",
            "The ground must hold the pole too. The class is a first choice: the standard also lists least girths for each class and wood.",
        ),
        sources=(
            is5978("5.1, 7.1.1, 8.2 to 8.7", "Classes, critical section, moments, resistance and factor of safety."),
            TIMBER_STATICS,
        ),
        related=(
            "mechanical/J-9403",
            "mechanical/J-9404",
            "mechanical/J-5201",
        ),
        formula=_formula,
    )
)
