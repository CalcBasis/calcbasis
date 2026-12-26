"""mechanical/J-8002 — shear capacity of a light timber floor or roof (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import FRAME_WOOD, GB_SCOPE, NAIL_RATIO, PANEL_DAMP, SHORT_LOAD, gb50005, panel_strength

CALC_ID = "mechanical/J-8002"


def _formula(v, ctx):
    factor = panel_strength(v)
    capacity = v["shear_strength"] * factor * v["effective_width"]
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The floor or roof is not strong enough in shear.")
    return {
        "shear_capacity": capacity,
        "utilization": v["force"] / capacity,
        "strength_factor": factor,
        "adjusted_strength": v["shear_strength"] * factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear capacity of a light timber floor or roof (GB 50005)",
        version="1.0.0",
        summary="Design shear capacity of a floor or roof with wood-based panels from the strength of Annex P, with the factors for moisture, wood, nails and load.",
        keywords=(
            "diaphragm",
            "floor",
            "roof",
            "shear capacity",
            "sheathing",
            "楼盖",
            "屋盖",
            "受剪承载力",
            "覆面板",
            "GB 50005",
            "timber",
            "light timber frame",
            "木结构",
            "轻型木结构",
        ),
        inputs=(
            Param(
                "shear_strength",
                "Shear strength of the floor or roof from Table P.0.3-2 for its panels, nails and type.",
                unit="kN/m",
                symbol="f_vd",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_width",
                "Effective width along the load, from mechanical/J-8003.",
                unit="m",
                symbol="B_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            FRAME_WOOD,
            PANEL_DAMP,
            SHORT_LOAD,
            NAIL_RATIO,
            Param(
                "force",
                "Design horizontal force. Brings the utilization.",
                unit="kN",
                symbol="V_E",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("shear_capacity", "Design shear capacity.", "kN", "V_d"),
            Output("utilization", "Utilization, 0 without a force.", "1", "U"),
            Output("strength_factor", "Product of all factors on the strength.", "1", "k"),
            Output("adjusted_strength", "Strength with all factors.", "kN/m", "f_v"),
        ),
        formulas=(
            "V_d = f_vd·k·B_e, k = k_1·k_2·r_d²·1.25",
            "k_1 = 1.0 below 16 % moisture, 0.8 up to 19 %",
            "k_2 = 1.0, 0.9, 0.8 or 0.7 by the wood of the frame",
            "factor 1.25 only with wind or earthquake",
        ),
        assumptions=(
            "The panels are nailed as the table asks, with blocking where the table asks for it.",
            "The floor or roof is at most 4 times as long as wide.",
        ),
        limitations=(
            GB_SCOPE,
            "The strength of Annex P is an input, because it depends on the panel, the nails and the layout.",
            "With a seismic load combination divide the capacity by the factor of mechanical/J-9102.",
        ),
        sources=(
            gb50005("9.2.4, Tables 9.2.4-1 and 9.2.4-2, Annex P", "Equation 9.2.4 and the notes of Table P.0.3-2."),
        ),
        related=(
            "mechanical/J-8003",
            "mechanical/J-8004",
            "mechanical/J-8201",
            "mechanical/J-9102",
        ),
        formula=_formula,
    )
)
