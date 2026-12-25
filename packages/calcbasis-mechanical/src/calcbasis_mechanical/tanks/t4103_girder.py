"""mechanical/T-4103 — girder ring that carries the rafters of a supported cone roof (API 650, 5.10.4.2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._beam import AISC_F2, BEAM_FORMULA, MASS, SECTION, SLENDER, allowable_moment
from ._common import GRAVITY, OTHER_EDITIONS, api650, optional_zero, positive

CALC_ID = "mechanical/T-4103"


def _formula(v, ctx):
    sides = v["girders"]
    if (v["inner_rafters"] > 0) != (v["inner_reaction"] > 0.0):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the inner rafters need both their number and their reaction.",
            hint="Leave out both inner_rafters and inner_reaction where no rafters end on the girder from inside.",
        )
    span = 2.0 * v["ring_radius"] * math.sin(math.pi / sides)
    own = v["beam_mass"] * GRAVITY / 1000.0 * span
    load, moment = own, own * span / 8.0
    for count, force in (
        (v["outer_rafters"], v["outer_reaction"]),
        (v["inner_rafters"], v["inner_reaction"]),
    ):
        if count:
            seats = math.ceil(count / sides)
            load += seats * force
            moment += seats * force * span / 8.0 * (1.0 + 1.0 / seats**2)
    unbraced = span if v["unbraced_length"] is None else v["unbraced_length"]
    allowed = allowable_moment(CALC_ID, v, unbraced)
    use = 100.0 * moment / allowed
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("girder_overloaded", "The girder is too weak in bending.")
    if unbraced * 1000.0 / v["radius_of_gyration_y"] > SLENDER:
        ctx.warn("slender_member", "L_b/r_y is above 300, the limit of API 650, 5.10.3.3. Brace the girder.")
    return {
        "utilization": use,
        "moment": moment,
        "allowable_moment": allowed,
        "span": span,
        "girder_load": load,
        "column_load": load,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 girder of a supported cone roof",
        version="1.1.0",
        summary="Bending moment and strength of the girders between the columns of a supported cone roof, loaded by the ends of the rafters, and the load they put on each column.",
        keywords=(
            "tank roof girder design",
            "girder ring supported cone roof",
            "rafter girder column tank roof",
            "storage tank girder bending",
            "环梁设计",
            "储罐檩梁",
            "罐顶主梁强度",
        ),
        inputs=(
            positive("ring_radius", "Distance of the columns of this ring from the tank centre.", "m", "R_g"),
            positive(
                "girders",
                "Number of girders in the ring, one between each two columns.",
                None,
                "N",
                whole=True,
                hard_max=200.0,
                soft_min=3.0,
            ),
            positive(
                "outer_rafters", "Number of rafters that come from outside.", None, "n_o", whole=True, hard_max=2000.0
            ),
            positive("outer_reaction", "Force of one of these rafters on the girder.", "kN", "R_o"),
            Param(
                "inner_rafters",
                "Number of rafters that come from inside.",
                unit="1",
                symbol="n_i",
                default=0,
                default_reason="no rafters on the inside",
                whole=True,
                hard_min=0.0,
                hard_max=2000.0,
            ),
            optional_zero(
                "inner_reaction",
                "Force of one of these rafters on the girder.",
                "kN",
                "R_i",
                "no rafters on the inside",
            ),
            MASS,
            positive(
                "unbraced_length",
                "Distance of the side braces of the top flange. The full span if not given.",
                "m",
                "L_b",
                required=False,
            ),
            *SECTION,
        ),
        outputs=(
            Output("utilization", "Moment over allowable moment.", "percent", "η"),
            Output("moment", "Largest moment.", "kN*m", "M"),
            Output("allowable_moment", "Allowable moment.", "kN*m", "M_a"),
            Output("span", "Distance of the columns.", "m", "l"),
            Output("girder_load", "Total load on one girder.", "kN", "W"),
            Output("column_load", "Load of the ring on one column.", "kN", "P"),
        ),
        formulas=(
            "l = 2·R_g·sin(π/N), k_o = n_o/N and k_i = n_i/N, both rounded up",
            "W = k_o·R_o + k_i·R_i + m_b·g·l, P = W",
            "M = l/8·[k_o·R_o·(1 + 1/k_o²) + k_i·R_i·(1 + 1/k_i²) + m_b·g·l]",
            BEAM_FORMULA,
            "η = M/M_a",
        ),
        assumptions=(
            "Each girder is a simple beam between two columns. The rafters sit at equal distances.",
            "The factor 1 + 1/k² covers single loads in the worst position; it is exact for one rafter in the middle.",
            "Compact, doubly symmetric I section with a constant moment between braces (C_b = 1), on the safe side.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "API 650 refers to AISC 360 for the strength. It gives no formula for the girder load; the statics here are our own.",
            "The roof plates do not count as side support. Rafters count as braces only if their joints hold the top flange.",
            "Shear, web crippling, the joint at the column top and deflection need their own check.",
            "Rafters from one side only twist the girder, which is not included.",
        ),
        sources=(
            api650(
                "5.10.3 and 5.10.4.2", "Allowable strength design by AISC 360, no side support from the roof plates."
            ),
            AISC_F2,
        ),
        related=("mechanical/T-4102", "mechanical/T-4104", "mechanical/G-3001"),
        formula=_formula,
    )
)
