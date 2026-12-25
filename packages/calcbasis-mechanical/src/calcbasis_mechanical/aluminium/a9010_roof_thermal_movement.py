"""mechanical/A-9010 — thermal movement of aluminium roof sheets (statics)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999 import YOUNG, bad, load, passes, positive
from ._gb50429 import gb50429
from ._sheet_shell import mechanics

CALC_ID = "mechanical/A-9010"


def _formula(v, ctx):
    alpha, base = v["expansion"], v["substructure_expansion"]
    rise, fall = v["highest_temperature"] - v["fixing_temperature"], v["fixing_temperature"] - v["lowest_temperature"]
    if rise < 0.0 or fall < 0.0:
        raise bad("The temperature at fixing lies outside the range of the sheet.", "Check the three temperatures.")
    move = 0.0
    if base:
        move = base * v["substructure_range"]
    down = v["fixed_point"]
    up = v["sheet_length"] - down
    if up < 0.0:
        raise bad(
            "The fixed point lies beyond the end of the sheet.",
            "Enter the distance from the eaves, at most the length of the sheet.",
        )
    far = max(down, up)
    grow, shrink = alpha * rise + move, alpha * fall + move
    out = {
        "eaves_expansion": grow * down,
        "eaves_contraction": shrink * down,
        "ridge_expansion": grow * up,
        "ridge_contraction": shrink * up,
    }
    out["total_movement"] = (grow + shrink) * far
    out["locked_stress"] = YOUNG * alpha * max(rise, fall)
    if v["clip_travel"] is not None:
        out["longest_run"] = v["clip_travel"] / max(grow, shrink) if max(grow, shrink) > 0.0 else None
        out["utilization"] = max(grow, shrink) * far / v["clip_travel"]
        passes(ctx, out["utilization"], "The travel of the clips")
        if out["longest_run"] is None:
            del out["longest_run"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal movement of aluminium roof sheets",
        version="1.0.0",
        summary=(
            "Movement at eaves and ridge of a long aluminium roof sheet from its fixed point, the travel "
            "the clips need and the stress if the sheet is held."
        ),
        keywords=(
            "thermal expansion aluminium roof sheet",
            "standing seam aluminum roof fixed point clip travel",
            "long roof panel movement",
            "铝合金屋面板 热胀冷缩 位移",
            "直立锁边屋面 固定点 布置",
            "铝屋面 温度变形",
        ),
        inputs=(
            positive("sheet_length", "Length of the sheet without a joint.", "mm", "L"),
            load("fixed_point", "Distance from the eaves to the fixed point.", "mm", "x_f"),
            Param(
                "highest_temperature",
                "Highest temperature of the sheet itself, in the sun.",
                unit="degC",
                symbol="T_max",
                hard_max=150.0,
            ),
            Param(
                "lowest_temperature", "Lowest temperature of the sheet.", unit="degC", symbol="T_min", hard_min=-80.0
            ),
            Param("fixing_temperature", "Temperature of the sheet when it is fixed.", unit="degC", symbol="T_0"),
            positive(
                "clip_travel",
                "Travel of the sliding clip or slot from its middle position to each end.",
                "mm",
                "s_c",
                required=False,
            ),
            positive(
                "expansion",
                "Coefficient of linear expansion of the sheet.",
                "1/K",
                "α",
                default=2.3e-05,
                default_reason="GB 50429 table 4.3.7 and EN 1999-1-1 3.2.5.",
                hard_max=0.0001,
            ),
            load(
                "substructure_expansion",
                "Coefficient of expansion of the structure below, if it moves the other way.",
                "1/K",
                "α_s",
                default=0.0,
                default_reason="The structure below stays still.",
            ),
            load(
                "substructure_range",
                "Change of temperature of the structure below against the sheet.",
                "delta_degC",
                "ΔT_s",
                default=0.0,
                default_reason="None.",
            ),
        ),
        outputs=(
            Output("total_movement", "Movement of the far end from coldest to hottest.", "mm", "Δ"),
            Output("eaves_expansion", "Growth at the eaves.", "mm", "Δ_e1"),
            Output("eaves_contraction", "Shrinkage at the eaves.", "mm", "Δ_e2"),
            Output("ridge_expansion", "Growth at the ridge.", "mm", "Δ_r1"),
            Output("ridge_contraction", "Shrinkage at the ridge.", "mm", "Δ_r2"),
            Output("utilization", "Movement over the travel of the clip; at most 1.", "1", "U"),
            Output("longest_run", "Largest distance from the fixed point for these clips.", "mm", "L_max"),
            Output("locked_stress", "Stress if the sheet is held at both ends.", "MPa", "σ_T"),
        ),
        formulas=(
            "Δ_1 = (α·(T_max − T_0) + α_s·ΔT_s)·x, Δ_2 = (α·(T_0 − T_min) + α_s·ΔT_s)·x",
            "x = x_f to the eaves, L − x_f to the ridge",
            "L_max = s_c/(larger strain)",
            "U = larger movement/s_c",
            "σ_T = E·α·ΔT, E = 70000 MPa",
        ),
        assumptions=(
            "The sheet has one fixed point and slides freely in all other clips.",
            "The sheet has one temperature along its length.",
        ),
        limitations=(
            (
                "Friction in the clips and the force on the fixed point are not included. The fixed point also "
                "carries the pull of the roof slope."
            ),
            "The temperature of a dark sheet in the sun is much higher than that of the air.",
        ),
        sources=(
            gb50429("Table 4.3.7", "Coefficient of linear expansion."),
            mechanics("Free thermal strain", "Length from the fixed point times strain."),
        ),
        related=(
            "mechanical/A-9001",
            "mechanical/A-1301",
            "mechanical/A-9002",
        ),
        formula=_formula,
    )
)
