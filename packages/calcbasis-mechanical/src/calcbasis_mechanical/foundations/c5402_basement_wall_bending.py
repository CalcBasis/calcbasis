"""mechanical/C-5402 — Bending and steel of a basement wall held on three or four sides (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import SCOPE_CONCRETE as SCOPE
from ._concrete import gb50010
from ._gb import not_negative, positive
from ._plate import Plate
from ._raft_slab import BARS, GRADE, bars, least_bars

CALC_ID = "mechanical/C-5402"


def _formula(v, ctx):
    length, height = v["length"], v["wall_height"]
    top, base = v["top_pressure"], v["base_pressure"]
    if v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="height is the thickness of the wall in mm.",
        )
    if top + base <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: there is no pressure on the wall.",
            hint="Take the pressures from mechanical/C-5401.",
        )
    ratio = length / height
    if not 1.0 / 3.0 * (1.0 - 1e-9) <= ratio <= 4.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a wall of {length:g} by {height:g} m carries in one direction.",
            hint="For a long wall use the strip of mechanical/C-5401. For a high narrow one take a strip from side to side.",
        )
    plate = Plate(length, height, (v["top_edge"], v["side_edges"], v["base_edge"]), top, base, v["poisson_ratio"])
    half = length / 2.0
    whole = ((0.0, half), (0.0, height))
    moments = {
        "base_moment": plate.largest(1, (0.0, half), (height, height), -1.0) if v["base_edge"] == "fixed" else 0.0,
        "top_moment": plate.largest(1, (0.0, half), (0.0, 0.0), -1.0) if v["top_edge"] == "fixed" else 0.0,
        "side_moment": plate.largest(0, (half, half), (0.0, height), -1.0) if v["side_edges"] == "fixed" else 0.0,
        "vertical_span_moment": plate.largest(1, *whole, 1.0),
        "horizontal_span_moment": plate.largest(0, *whole, 1.0),
    }
    least = least_bars(v)
    needed = {k.replace("moment", "steel"): max(bars(v, m, CALC_ID), least) for k, m in moments.items() if m > 0.0}
    if all(x <= least for x in needed.values()):
        ctx.warn("minimum_steel_governs", "The smallest reinforcement decides on every face, not the moments.")
    return {**moments, **needed, "minimum_steel": least, "side_ratio": ratio}


register(
    Calculation(
        id=CALC_ID,
        name="Bending and steel of a basement wall held on three or four sides (GB/T 50010)",
        version="1.0.0",
        summary="Moments of a basement wall that spans between base, top and cross walls under a pressure that grows with depth, from elastic plate theory, and the bars of each face to GB/T 50010.",
        keywords=(
            "basement wall reinforcement",
            "two-way wall",
            "plate on three sides",
            "triangular load",
            "elastic plate",
            "wall bending",
            "地下室外墙",
            "双向板",
            "三边固定",
            "三角形荷载",
            "弹性板",
            "外墙配筋",
            "GB 50010",
        ),
        inputs=(
            positive("length", "Length of the wall between the cross walls or buttresses.", "m", "L"),
            positive("wall_height", "Height of the wall between base and top.", "m", "H"),
            not_negative("top_pressure", "Design pressure at the top.", "kPa", "p_T"),
            not_negative("base_pressure", "Design pressure at the base.", "kPa", "p_B"),
            Param(
                "top_edge",
                "Top of the wall: free, pinned to a floor, or fixed into it.",
                kind="choice",
                choices=("free", "pinned", "fixed"),
                default="pinned",
                default_reason="a thin floor holds the top but lets it turn",
            ),
            Param(
                "side_edges",
                "Both sides of the wall: fixed into cross walls or running on past them, or pinned.",
                kind="choice",
                choices=("fixed", "pinned"),
                default="fixed",
                default_reason="the wall runs on past the cross walls",
            ),
            Param(
                "base_edge",
                "Base of the wall: fixed into a stiff raft, or pinned.",
                kind="choice",
                choices=("fixed", "pinned"),
                default="fixed",
                default_reason="a raft that is stiffer than the wall",
            ),
            positive("height", "Thickness of the wall.", "mm", "h"),
            positive("effective_depth", "Effective depth of the wall; take the inner layer of bars.", "mm", "h_0"),
            GRADE,
            BARS,
            Param(
                "poisson_ratio",
                "Poisson ratio of the concrete.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="value of GB/T 50010, 4.1.8",
                hard_min=0.0,
                hard_max=0.45,
            ),
        ),
        outputs=(
            Output(
                "base_moment", "Largest upright moment at the base: tension on the side of the soil.", "kN*m/m", "M_B"
            ),
            Output(
                "top_moment", "Largest upright moment at a fixed top: tension on the side of the soil.", "kN*m/m", "M_T"
            ),
            Output(
                "side_moment",
                "Largest sideways moment at the cross walls: tension on the side of the soil.",
                "kN*m/m",
                "M_S",
            ),
            Output(
                "vertical_span_moment", "Largest upright moment in the wall: tension on the inside.", "kN*m/m", "M_y"
            ),
            Output(
                "horizontal_span_moment", "Largest sideways moment in the wall: tension on the inside.", "kN*m/m", "M_x"
            ),
            Output("base_steel", "Upright bars on the side of the soil at the base.", "mm**2/m", "A_B"),
            Output("top_steel", "Upright bars on the side of the soil at the top.", "mm**2/m", "A_T"),
            Output("side_steel", "Level bars on the side of the soil at the cross walls.", "mm**2/m", "A_S"),
            Output("vertical_span_steel", "Upright bars on the inside.", "mm**2/m", "A_y"),
            Output("horizontal_span_steel", "Level bars on the inside.", "mm**2/m", "A_x"),
            Output("minimum_steel", "Smallest steel of each face.", "mm**2/m", "A_min"),
            Output("side_ratio", "Length over height.", "1", "L/H"),
        ),
        formulas=(
            "D·∇⁴w = p(y), p from p_T at the top to p_B at the base",
            "M_x = −D·(w_xx + ν·w_yy), M_y = −D·(w_yy + ν·w_xx)",
            "fixed edge: w = 0 and no turn; pinned edge: w = 0; free edge: no forces",
            "A = α_1·f_c·h_0·(1 − √(1 − 2·M/(α_1·f_c·h_0²)))/f_y",
            "A ≥ A_min = max(0.20 %, 0.45·f_t/f_y)·h",
        ),
        assumptions=(
            "The wall is an elastic plate of even thickness that has not cracked. The deflection is a sum of 104 smooth shapes with the least energy.",
            "Neighbouring bays carry the same pressure, so a wall that runs on past the cross walls does not turn there.",
        ),
        limitations=(
            SCOPE,
            "The moments are the largest along each edge and in the bay. They fall towards the corners.",
            "Close to the point where a free top meets a fixed side, plate theory gives a peak; the sideways moment there is good to about 1 %.",
            "Axial load of the wall is left out, which is safe for the steel. JGJ 6-2011, 6.2.9, asks for at least 250 mm of thickness and two layers of bars.",
            "Check crack width and shear with mechanical/C-5403.",
        ),
        sources=(gb50010("4.1.8, 6.2.6, 6.2.10, 8.5.1", "Poisson ratio, steel for bending and the smallest steel."),),
        related=(
            "mechanical/C-5401",
            "mechanical/C-5403",
            "mechanical/C-1403",
            "mechanical/C-5106",
        ),
        formula=_formula,
    )
)
