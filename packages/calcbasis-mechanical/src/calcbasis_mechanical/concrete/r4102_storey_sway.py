"""mechanical/R-4102 — Moments and drift from the sway of a storey (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-4102"


def _formula(v, ctx):
    frame = v["system"] == "frame"
    if frame:
        needed = ("storey_height", "stiffness")
        spare = ("height", "bending_stiffness")
    else:
        needed, spare = ("height", "bending_stiffness"), ("storey_height", "stiffness")
    if any(v[name] is None for name in needed) or any(v[name] is not None for name in spare):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: system {v['system']} takes {' and '.join(needed)} and not {' or '.join(spare)}.",
            hint="A frame is checked storey by storey, a building with walls as a whole.",
        )
    weight = v["weight"]
    if frame:
        share = weight / (v["stiffness"] * v["storey_height"])
    else:
        share = 0.14 * v["height"] ** 2 * weight / v["bending_stiffness"]
    if share >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the building is not stable, the weight is {share:.4g} times what the stiffness can hold.",
            hint="Make the columns or walls stiffer.",
        )
    factor = 1.0 / (1.0 - share)
    result = {"factor": factor, "weight_share": share, "design_moment": v["still_moment"] + factor * v["sway_moment"]}
    if v["drift"] is not None:
        stiff = v["full_stiffness_ratio"]
        drift = 1.0 / (1.0 - share / stiff)
        result.update({"drift_factor": drift, "design_drift": drift * v["drift"]})
    if factor > 1.25:
        ctx.warn("very_soft", "The sway raises the moments by more than a quarter. A stiffer building is better.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Moments and drift from the sway of a storey (GB/T 50010)",
        version="1.0.0",
        summary="Factor by which the weight on a swaying concrete building raises its moments and its drift, for frames storey by storey and for buildings with walls as a whole, to GB/T 50010, Appendix B.",
        keywords=(
            "P-Delta",
            "sway",
            "second order",
            "storey stiffness",
            "moment magnification",
            "侧移二阶效应",
            "P-Δ效应",
            "重力二阶",
            "层增大系数",
            "侧向刚度",
            "等效刚度",
            "GB 50010",
        ),
        inputs=(
            Param(
                "system",
                "frame: frames alone, one storey is checked. wall: walls, frames with walls or a tube, the whole building is checked.",
                kind="choice",
                choices=("frame", "wall"),
            ),
            positive(
                "weight",
                "Frame: sum of the design axial forces of all columns of the storey. Wall: sum of the design weights of all floors.",
                "kN",
                "G",
            ),
            positive("storey_height", "Height of the storey, for frames.", "m", "H_0", False),
            positive(
                "stiffness",
                "Shear force that moves the storey by one length, with reduced bending stiffness of the members, for frames.",
                "kN/m",
                "D",
                False,
            ),
            positive("height", "Height of the building, for walls.", "m", "H", False),
            positive(
                "bending_stiffness",
                "Bending stiffness of a cantilever with the same top drift under a triangular load, with reduced stiffness of the members, for walls.",
                "kN*m**2",
                "B",
                False,
            ),
            zero(
                "still_moment",
                "Moment at the end of the member from loads that do not move the building sideways.",
                "kN*m",
                "M_ns",
                "no such load",
            ),
            zero(
                "sway_moment",
                "Moment at the end of the member from loads that move the building sideways.",
                "kN*m",
                "M_s",
                "no such load",
            ),
            positive("drift", "Drift of the storey without this effect.", "mm", "Δ_1", False),
            Param(
                "full_stiffness_ratio",
                "Stiffness without reduction over the reduced stiffness. The drift counts with the full stiffness.",
                unit="1",
                symbol="r_D",
                default=1.0,
                default_reason="the stiffness is not reduced",
                hard_min=1.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("design_moment", "Design moment at the end of the member.", "kN*m", "M"),
            Output("factor", "Factor on moments from sway.", "1", "η_s"),
            Output("design_drift", "Drift with this effect.", "mm", "Δ"),
            Output("drift_factor", "Factor on the drift.", "1", "η_Δ"),
            Output("weight_share", "Weight over the weight at which the building falls.", "1", "r_G"),
        ),
        formulas=(
            "M = M_ns + η_s·M_s, η_s = 1/(1 − r_G)",
            "frame: r_G = G/(D·H_0)",
            "wall: r_G = 0.14·H²·G/B",
            "Δ = η_Δ·Δ_1, η_Δ = 1/(1 − r_G/r_D)",
            "reduced stiffness: 0.4·E_c·I for beams, 0.6·E_c·I for columns, 0.45·E_c·I for walls (0.7 without cracks)",
        ),
        assumptions=(
            "Only loads that move the building sideways are raised.",
            "At the end of a beam the mean factor of the storeys above and below counts.",
        ),
        limitations=(
            SCOPE,
            "The bending of a column between its ends comes on top (R-4101).",
            "Halls with cranes follow Appendix B.0.4.",
            "The step from full to reduced stiffness is one ratio for the storey or the building here.",
        ),
        sources=(
            gb50010("B.0.1 to B.0.3, B.0.5", "Factors for frames and for buildings with walls, and reduced stiffness."),
        ),
        related=(
            "mechanical/R-4101",
            "mechanical/L-8111",
        ),
        formula=_formula,
    )
)
