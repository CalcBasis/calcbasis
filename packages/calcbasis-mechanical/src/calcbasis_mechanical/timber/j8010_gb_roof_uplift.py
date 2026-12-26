"""mechanical/J-8010 — uplift ties of a timber roof (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005

CALC_ID = "mechanical/J-8010"


_FACTOR = 1.2  # 9.1.4
_LARGEST = 2.4  # m, 9.4.10


def _formula(v, ctx):
    half, out_ = v["span"] / 2.0, v["overhang"]
    eaves = v["wind_uplift"] if v["overhang_uplift"] is None else v["overhang_uplift"]
    net = _FACTOR * (v["wind_uplift"] * half + eaves * out_) - v["dead_load"] * (half + out_)
    if net <= 0.0:
        ctx.warn("no_uplift", "The roof stays down by its weight: at least 3 nails of 80 mm hold each truss.")
        return {"utilization": 0.0, "line_uplift": 0.0, "tie_force": 0.0, "largest_spacing": _LARGEST}
    force, largest = net * v["tie_spacing"], min(_LARGEST, v["tie_capacity"] / net)
    if v["tie_spacing"] > _LARGEST * (1.0 + 1e-9):
        ctx.warn("wide_spacing", "The ties stand more than 2.4 m apart (9.4.10).")
    if force > v["tie_capacity"] * (1.0 + 1e-9):
        ctx.warn("overloaded", "The ties are not strong enough. Use more or stronger ones.")
    return {
        "utilization": force / v["tie_capacity"],
        "line_uplift": net,
        "tie_force": force,
        "largest_spacing": largest,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Uplift ties of a timber roof (GB 50005)",
        version="1.0.0",
        summary="Force of the wind on the ties between timber roof trusses and the walls below, with the wind raised by 1.2, and the largest distance of the ties.",
        keywords=(
            "roof uplift",
            "hurricane tie",
            "wind suction",
            "truss tie-down",
            "抗风揭",
            "上拔力",
            "抗拔连接件",
            "木屋架",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "wind_uplift",
                "Design suction of the wind on the roof, upwards on the plan, without the factor 1.2.",
                unit="kPa",
                symbol="w_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dead_load",
                "Design dead load of the roof that helps, on the plan, with a factor of at most 1.0.",
                unit="kPa",
                symbol="g",
                hard_min=0.0,
            ),
            Param(
                "span",
                "Span of the roof between the walls.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "overhang",
                "Overhang of the eaves beyond the wall.",
                unit="m",
                symbol="c",
                required=False,
                default=0.0,
                default_reason="no overhang",
                hard_min=0.0,
            ),
            Param(
                "overhang_uplift",
                "Design uplift on the overhang, with the pressure from below.",
                unit="kPa",
                symbol="w_c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "tie_spacing",
                "Distance between trusses with a metal tie.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tie_capacity",
                "Design uplift capacity of the tie at one end of a truss.",
                unit="kN",
                symbol="R_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("line_uplift", "Net uplift on one metre of the wall.", "kN/m", "n_u"),
            Output("tie_force", "Force on one tie.", "kN", "F_t"),
            Output("largest_spacing", "Largest distance of the ties.", "m", "s_max"),
        ),
        formulas=(
            "n_u = 1.2·(w_u·l/2 + w_c·c) - g·(l/2 + c)",
            "F_t = n_u·s ≤ R_t",
            "s_max = min(2.4 m, R_t/n_u)",
        ),
        assumptions=(
            "The roof rests on two walls and the wind and the weight are the same on both sides, so each wall takes half of the span and its own eaves.",
            "The wall plate spreads the uplift of the trusses without a tie to the trusses with one.",
        ),
        limitations=(
            GB_SCOPE,
            "The factor 1.2 applies to the uplift from wind; the dead load that helps stays without it.",
            "Trusses at the ends of the roof and beside openings need metal connectors even without uplift, at most 2.4 m apart.",
            "Follow the force further down: the wall plate, the studs and the anchors carry it to the foundation.",
        ),
        sources=(gb50005("9.1.4 and 9.4.10", "Factor 1.2 for the uplift, and ties at most 2.4 m apart."),),
        related=(
            "mechanical/J-7603",
            "mechanical/J-8004",
            "mechanical/J-8101",
        ),
        formula=_formula,
    )
)
