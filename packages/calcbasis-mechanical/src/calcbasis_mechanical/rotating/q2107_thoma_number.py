"""mechanical/Q-2107 — thoma cavitation number and setting height."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, CAVITATION, G, scope_error

CALC_ID = "mechanical/Q-2107"


def _formula(v, ctx):
    if v["vapour_pressure"] >= v["atmospheric_pressure"]:
        raise scope_error(CALC_ID, "the liquid boils at the lower level.", "Check the vapour pressure.")
    column = 1000.0 * (v["atmospheric_pressure"] - v["vapour_pressure"]) / (v["density"] * G) - v["friction_loss"]
    suction = column - v["setting_height"]
    if suction <= 0.0:
        raise scope_error(CALC_ID, "the liquid would boil before the impeller.", "Set the machine lower.")
    ratio = suction / v["head"] / v["critical_number"]
    if ratio < 1.0:
        ctx.warn("cavitation", "The Thoma number of the plant is below the critical one: the machine cavitates.")
    elif ratio < v["reserve"] * (1.0 - 1e-12):
        ctx.warn("small_reserve", "The reserve is smaller than wanted.")
    return {
        "plant_number": suction / v["head"],
        "available_suction_head": suction,
        "critical_suction_head": v["critical_number"] * v["head"],
        "highest_setting": column - v["reserve"] * v["critical_number"] * v["head"],
        "number_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thoma cavitation number and setting height",
        version="1.0.0",
        summary="Thoma number of a pump or pump turbine from its suction head and head, compared with the critical value from a model test, and the highest setting above the lower water level that keeps a reserve.",
        keywords=(
            "Thoma number",
            "sigma cavitation",
            "critical sigma",
            "plant sigma",
            "托马汽蚀系数",
            "汽蚀系数",
            "临界汽蚀系数",
            "安装高度",
        ),
        inputs=(
            Param(
                "head",
                "Head of one stage at the duty point.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "critical_number",
                "Critical Thoma number from the model test, at the same flow coefficient.",
                symbol="σ_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reserve",
                "Thoma number of the plant over the critical one that is wanted.",
                symbol="k_σ",
                required=False,
                default=1.0,
                default_reason="no reserve",
                hard_min=1.0,
            ),
            Param(
                "setting_height",
                "Height of the impeller above the lower water level; negative when it is below.",
                unit="m",
                symbol="H_s",
            ),
            Param(
                "atmospheric_pressure",
                "Pressure on the lower water level, absolute.",
                unit="kPa",
                symbol="p_a",
                required=False,
                default=101.325,
                default_reason="standard atmosphere at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("vapour_pressure", "Vapour pressure of the liquid.", unit="kPa", symbol="p_v", hard_min=0.0),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "friction_loss",
                "Head lost before the impeller.",
                unit="m",
                symbol="h_f",
                required=False,
                default=0.0,
                default_reason="short inlet",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("plant_number", "Thoma number of the plant.", "1", "σ_p"),
            Output("available_suction_head", "Net positive suction head on offer.", "m", "NPSH_a"),
            Output("critical_suction_head", "Suction head at which cavitation shows.", "m", "NPSH_c"),
            Output("highest_setting", "Largest height above the water that keeps the reserve.", "m", "H_z"),
            Output("number_ratio", "Thoma number of the plant over the critical one.", "1", "r_σ"),
        ),
        formulas=(
            "NPSH_a = (p_a − p_v)/(ρ·g) − H_s − h_f, σ_p = NPSH_a/H",
            "H_z = (p_a − p_v)/(ρ·g) − h_f − k_σ·σ_c·H",
        ),
        assumptions=(
            "Model and machine have the same shape and the same flow coefficient.",
            "The level of the water does not change.",
        ),
        limitations=(
            "The critical number depends on the flow and on the criterion of the test; take the reserve accordingly.",
            "Scale effects of size, speed and air content are not covered.",
        ),
        sources=(
            CAVITATION,
            BALANCE,
        ),
        related=(
            "mechanical/P-337",
            "mechanical/P-340",
            "mechanical/Q-2105",
        ),
        formula=_formula,
    )
)
