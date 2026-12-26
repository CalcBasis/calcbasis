"""mechanical/J-7210 — splitting of timber at a joint loaded across the grain (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, GAMMA_JOINT, K_MOD, en1995, scope_error

CALC_ID = "mechanical/J-7210"


def _formula(v, ctx):
    share = v["loaded_edge_distance"] / v["depth"]
    if share >= 1.0:
        raise scope_error(CALC_ID, "the farthest fastener must lie inside the depth.", "Check the distance.")
    factor = 1.0 if v["plate_width"] is None else max((v["plate_width"] / 100.0) ** 0.35, 1.0)
    capacity = 14.0 * v["width"] * factor * math.sqrt(v["loaded_edge_distance"] / (1.0 - share)) / 1000.0
    design = v["modification_factor"] * capacity / v["material_factor"]
    use = max(v["shear_left"], v["shear_right"]) / design
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The beam can split along the row of fasteners.")
    return {
        "characteristic_capacity": capacity,
        "design_capacity": design,
        "utilization": use,
        "plate_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Splitting of timber at a joint loaded across the grain (Eurocode 5)",
        version="1.0.0",
        summary="Design splitting capacity of a softwood beam where a joint pulls across the grain.",
        keywords=(
            "splitting",
            "perpendicular to grain",
            "hanger",
            "劈裂",
            "横纹受拉",
            "横纹",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "width", "Thickness of the timber member.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("depth", "Depth of the timber member.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "loaded_edge_distance",
                "Distance from the loaded edge to the centre of the farthest fastener, or to the edge of a punched metal plate.",
                unit="mm",
                symbol="h_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_width",
                "Width of a punched metal plate along the grain. Leave out for all other fasteners.",
                unit="mm",
                symbol="w_pl",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            K_MOD,
            GAMMA_JOINT,
            Param(
                "shear_left",
                "Design shear force in the beam on one side of the joint.",
                unit="kN",
                symbol="V_1",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
            Param(
                "shear_right",
                "Design shear force on the other side.",
                unit="kN",
                symbol="V_2",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("characteristic_capacity", "Characteristic splitting capacity.", "kN", "F_90,k"),
            Output("design_capacity", "Design splitting capacity.", "kN", "F_90,d"),
            Output("utilization", "Utilization of the joint, 0 without a force.", "1", "U"),
            Output("plate_factor", "Factor for the kind of fastener.", "1", "w"),
        ),
        formulas=(
            "F_90,k = 14·b·w·√(h_e/(1 - h_e/h))",
            "w = max((w_pl/100)^0.35, 1) for punched metal plates, else 1",
            "max(V_1, V_2) ≤ F_90,d = k_mod·F_90,k/γ_M",
        ),
        assumptions=(
            "The timber is softwood.",
            "For a hanger in the middle of a span each side carries half of the force across the grain.",
        ),
        limitations=(
            EC5_SCOPE,
            "The formula does not see the length of the joint along the grain or a joint near the end of a beam. Take care there.",
        ),
        sources=(en1995("8.1.4", "Equations 8.2 to 8.5."),),
        related=(
            "mechanical/J-7201",
            "mechanical/J-7202",
            "mechanical/J-7212",
        ),
        formula=_formula,
    )
)
