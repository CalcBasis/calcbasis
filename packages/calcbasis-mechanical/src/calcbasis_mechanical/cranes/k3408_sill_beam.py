"""mechanical/K-3408 — lower cross beam of a gantry crane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-3408"


def _formula(v, ctx):
    span, line = v["support_distance"], v["line_mass"] * GRAVITY
    rows = sorted(v["legs"], key=lambda r: r["place"])
    if rows[-1]["place"] > span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a leg stands beyond the right support.",
            hint="Measure the place of each leg from the left support, between 0 and the support distance.",
        )
    right = sum(r["load"] * r["place"] + r["couple"] for r in rows) / span + line * span / 2.0
    left = sum(r["load"] for r in rows) + line * span - right

    def moment(x, passed):
        gone = rows[:passed]
        return left * x - line * x**2 / 2.0 - sum(r["load"] * (x - r["place"]) - r["couple"] for r in gone)

    points = []
    edges = [0.0, *(r["place"] for r in rows), span]
    for k in range(len(rows) + 1):
        shear = left - sum(r["load"] for r in rows[:k])
        points += [(moment(edges[k], k), edges[k]), (moment(edges[k + 1], k), edges[k + 1])]
        if line > 0.0 and edges[k] < shear / line < edges[k + 1]:
            points.append((moment(shear / line, k), shear / line))
    high, place = max(points)
    low = min(points)[0]
    result = {
        "left_reaction": left,
        "right_reaction": right,
        "largest_moment": high,
        "moment_place": place,
        "least_moment": min(low, 0.0),
        "largest_shear": max(abs(left), abs(right)),
    }
    if min(left, right) < 0.0:
        ctx.warn("support_lifts", "One end of the beam lifts off its support.")
    if v["section_modulus"] is not None:
        result["bending_stress"] = max(high, -low) * 1000.0 / v["section_modulus"]
    if v["web_area"] is not None:
        result["shear_stress"] = result["largest_shear"] * 10.0 / v["web_area"]
    if v["wheels"] is not None:
        result["wheel_load"] = max(left, right) / v["wheels"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Lower cross beam of a gantry crane",
        version="1.0.0",
        summary="Support loads, moments and stresses of the beam that joins the feet of two gantry legs and stands on the bogies, with the moments that the legs bring from braking and wind.",
        keywords=(
            "sill beam gantry crane bending",
            "lower cross beam gantry legs bogie",
            "bottom beam portal crane",
            "门式起重机 下横梁 强度",
            "龙门吊 地梁 弯矩",
            "下横梁 支腿 台车",
        ),
        inputs=(
            positive("support_distance", "Distance between the two bogie pins or wheels.", "m", "a"),
            Param(
                "legs",
                "Legs that stand on the beam.",
                kind="table",
                min_rows=1,
                max_rows=6,
                fields=(
                    Param("place", "Place from the left support.", unit="m", symbol="x_i", hard_min=0.0),
                    Param("load", "Load of the leg, down.", unit="kN", symbol="P_i"),
                    Param(
                        "couple",
                        "Moment of the leg on the beam, positive if it loads the right support.",
                        unit="kN*m",
                        symbol="M_i",
                    ),
                ),
            ),
            optional_zero("line_mass", "Mass of the beam per metre.", "t/m", "w", "left out"),
            positive("section_modulus", "Section modulus of the beam.", "cm**3", "W", required=False),
            positive("web_area", "Area of its webs.", "cm**2", "A_w", required=False),
            positive("wheels", "Wheels below each support.", None, "n", required=False, whole=True),
        ),
        outputs=(
            Output("left_reaction", "Load on the left support.", "kN", "R_l"),
            Output("right_reaction", "Load on the right support.", "kN", "R_r"),
            Output("largest_moment", "Largest moment, tension at the bottom.", "kN*m", "M_1"),
            Output("moment_place", "Its place from the left support.", "m", "x_1"),
            Output("least_moment", "Largest moment with tension at the top, as a negative value.", "kN*m", "M_2"),
            Output("largest_shear", "Largest shear force at a support.", "kN", "Q"),
            Output("bending_stress", "Largest bending stress.", "MPa", "σ"),
            Output("shear_stress", "Mean shear stress in the webs.", "MPa", "τ"),
            Output("wheel_load", "Largest wheel load.", "kN", "R_1"),
        ),
        formulas=(
            "R_r = Σ (P_i·x_i + M_i)/a + w·g·a/2, R_l = Σ P_i + w·g·a − R_r",
            "M(x) = R_l·x − w·g·x²/2 − Σ [P_i·(x − x_i) − M_i] for all legs left of x",
            "M_1 = max M(x), M_2 = min M(x), Q = max(|R_l|, |R_r|)",
            "σ = max(M_1, −M_2)/W, τ = Q/A_w, R_1 = max(R_l, R_r)/n",
        ),
        assumptions=(
            "The beam rests on two pins, so the bogies take no moment.",
            "Each leg acts at one point on its axis.",
        ),
        limitations=(
            "Forces across the rail, and a rail that is not in line with the legs, bend the beam sideways or twist it.",
            "A wide leg makes the moment peak lower. The corner between leg and beam needs its own check.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-3306", "mechanical/K-3402", "mechanical/K-6109", "mechanical/K-1201"),
        formula=_formula,
    )
)
