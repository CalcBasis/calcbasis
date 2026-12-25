"""mechanical/C-6107 — Pile capacity from a cone penetration test (JGJ 94)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb55003, jgj94, not_negative, positive
from ._ground import _between as between
from ._piles import SAFETY, SCOPE, TESTS, solid

CALC_ID = "mechanical/C-6107"


def _side(soil: int, cone: float, weak: float) -> float:
    """q_sk in kPa from p_s in kPa, Fig. 5.3.3."""
    if soil == 1:
        return 0.05 * cone if cone <= 1000.0 else min(0.025 * cone + 25.0, 125.0)
    if soil == 2:
        return 0.05 * cone if cone <= 600.0 else min(0.016 * cone + 20.45, 100.0)
    lower = 1.0 if weak <= 0.0 else between(cone / weak, (5.0, 7.5, 10.0), (1.0, 0.5, 0.33))
    return lower * min(0.02 * cone, 100.0)


def _formula(v, ctx):
    single, rows = v["cone"] == "single", v["layers"]
    length = sum(r["thickness"] for r in rows)
    around, area = solid(v["shape"], v["pile_size"])
    above, below = v["cone_above"], v["cone_below"]
    side, z = 0.0, v["head_depth"]
    for r in rows:
        thick, value, soil = r["thickness"], r["reading"], int(r["soil"])
        if single:
            shallow = min(max(6.0 - z, 0.0), thick)
            side += 15.0 * shallow + _side(soil, value, r["weak_below"]) * (thick - shallow)
        else:
            side += thick * (5.05 * value**0.55 if soil == 4 else 10.04 * value**0.45)
        z += thick
    if single:
        if length > 60.0 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pile of {length:.4g} m is longer than 60 m, where the table ends.",
                hint="Use C-6101 or load tests.",
            )
        factor = between(length, (15.0, 30.0), (0.75, 0.90))
        if below > 20000.0:
            below *= between(below, (30000.0, 35000.0, 40000.0), (5.0 / 6.0, 2.0 / 3.0, 0.5))
        if above <= below:
            mean = (
                above + between(below / above, (5.0, 7.5, 12.5, 15.0), (1.0, 5.0 / 6.0, 2.0 / 3.0, 0.5)) * below
            ) / 2.0
        else:
            mean = below
    else:
        factor = 0.5 if int(rows[-1]["soil"]) == 4 else 2.0 / 3.0
        mean = (above + below) / 2.0
    side *= around
    tip = factor * mean * area
    total = side + tip
    result = {
        "capacity": total / v["safety_factor"],
        "ultimate_capacity": total,
        "side_part": side,
        "tip_part": tip,
        "tip_share": 100.0 * tip / total,
        "mean_side_resistance": side / around / length,
        "tip_factor": factor,
        "cone_at_tip": mean,
        "pile_length": length,
    }
    if v["load"] is not None:
        result["utilization"] = use = 100.0 * v["load"] * v["safety_factor"] / total
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pile capacity from a cone penetration test (JGJ 94)",
        version="1.0.0",
        summary="Capacity of a driven precast concrete pile from the single-value cone or the cone with a friction sleeve, to JGJ 94-2008, 5.3.3 and 5.3.4.",
        keywords=(
            "cone penetration test pile",
            "CPT pile capacity",
            "static cone",
            "sleeve friction",
            "precast pile",
            "driven pile",
            "静力触探",
            "单桥探头",
            "双桥探头",
            "比贯入阻力",
            "锥尖阻力",
            "侧壁摩阻力",
            "预制桩承载力",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "cone",
                "single: one value p_s for tip and sleeve together (area 15 cm², sleeve of 7 cm). double: tip q_c and sleeve friction f_s apart.",
                kind="choice",
                choices=("single", "double"),
            ),
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("square", "round"),
                default="square",
                default_reason="most driven concrete piles are square",
            ),
            positive("pile_size", "Diameter, or side of a square pile.", "m", "d"),
            not_negative("head_depth", "Depth of the pile head below the ground.", "m", "z_0"),
            Param(
                "layers",
                "Soil layers along the pile, from the head down to the tip.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    positive("thickness", "Length of the pile in this layer.", "m", "l_i"),
                    not_negative(
                        "reading",
                        "Mean cone value of the layer: p_s for the single cone, sleeve friction f_s for the double cone.",
                        "kPa",
                        "p_i",
                    ),
                    Param(
                        "soil",
                        "Kind of soil: 1 clay above the silt and sand layers or without such layers, 2 clay below silt or sand, 3 silt, 4 sand.",
                        symbol="S_i",
                        whole=True,
                        hard_min=1.0,
                        hard_max=4.0,
                    ),
                    not_negative(
                        "weak_below",
                        "Single cone, silt and sand: cone value of the soft clay below this layer when the pile passes through it. Otherwise 0.",
                        "kPa",
                        "p_sl",
                    ),
                ),
            ),
            positive(
                "cone_above",
                "Mean cone value above the tip: p_s over 8·d for the single cone, q_c over 4·d for the double cone.",
                "kPa",
                "p_1",
            ),
            positive(
                "cone_below",
                "Mean cone value below the tip: p_s over 4·d for the single cone, q_c over 1·d for the double cone.",
                "kPa",
                "p_2",
            ),
            SAFETY,
            positive("load", "Characteristic load on the pile, for a check.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity.", "kN", "R_a"),
            Output("ultimate_capacity", "Ultimate capacity.", "kN", "Q_uk"),
            Output("utilization", "Load over the characteristic capacity.", "percent", "η"),
            Output("side_part", "Part of the shaft.", "kN", "Q_sk"),
            Output("tip_part", "Part of the tip.", "kN", "Q_pk"),
            Output("tip_share", "Part of the tip in the whole.", "percent", "α_p"),
            Output("mean_side_resistance", "Mean ultimate side resistance.", "kPa", "q_sm"),
            Output("tip_factor", "Factor on the cone value at the tip.", "1", "α"),
            Output("cone_at_tip", "Cone value that counts at the tip.", "kPa", "p_sk"),
            Output("pile_length", "Length of the pile.", "m", "l"),
        ),
        formulas=(
            "R_a = Q_uk/K, Q_uk = Q_sk + Q_pk",
            "Q_sk = u·Σ q_si·l_i, Q_pk = α·p_sk·A_p",
            "single, upper 6 m: q_s = 15 kPa",
            "single, S = 1: q_s = 0.05·p to p = 1000 kPa, then 0.025·p + 25 ≤ 125",
            "single, S = 2: q_s = 0.05·p to p = 600 kPa, then 0.016·p + 20.45 ≤ 100",
            "single, S = 3, 4: q_s = η_s·0.02·p ≤ η_s·100",
            "single: p_sk = (p_1 + β·C·p_2)/2, or C·p_2 when it is below p_1",
            "single: α = 0.75 to 15 m, 0.90 from 30 m",
            "double: q_s = 10.04·f_s^0.45 in clay and silt, 5.05·f_s^0.55 in sand",
            "double: p_sk = (p_1 + p_2)/2, α = 2/3 in clay and silt, 1/2 in sand",
        ),
        assumptions=(
            "C lowers cone values above 20 MPa below the tip: 5/6 up to 30 MPa, 2/3 at 35 and 1/2 from 40 MPa.",
            "β falls from 1 at p_2/p_1 = 5 to 5/6, 2/3 and 1/2 at 7.5, 12.5 and 15. η_s falls from 1 at p/p_sl = 5 to 0.5 and 0.33 at 7.5 and 10. Between the values straight lines are used.",
            "The double cone has an area of 15 cm², an angle of 60° and a sleeve of 300 cm².",
        ),
        limitations=(
            SCOPE,
            TESTS,
            "Only for precast concrete piles in clay, silt and sand. Local experience comes first.",
            "The formulas belong to the Chinese cones named here. Other cones (10 cm², pore pressure at the tip) give other readings.",
        ),
        sources=(
            jgj94("5.3.3, 5.3.4, Fig. 5.3.3, Tables 5.3.3-1 to 5.3.3-4", "Side and tip resistance from both cones."),
            gb55003("5.2.4, 5.2.5", "Characteristic capacity; load tests."),
        ),
        related=(
            "mechanical/C-6101",
            "mechanical/C-1204",
            "mechanical/C-6002",
            "mechanical/C-6111",
        ),
        formula=_formula,
    )
)
