"""mechanical/T-3101 — width and hoop steel of a concrete ringwall (API 650, Appendix B)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, GRAVITY, OTHER_EDITIONS, WATER, api650, positive
from ._foundation import CONCRETE, LIQUID, SOIL

CALC_ID = "mechanical/T-3101"


def _formula(v, ctx):
    depth, load = v["wall_height"], v["shell_load"]
    liquid = WATER * v["specific_gravity"] * GRAVITY / 1000.0 * v["liquid_level"]
    concrete, soil = v["concrete_density"] * GRAVITY / 1000.0, v["soil_density"] * GRAVITY / 1000.0
    spare = liquid / 2.0 - (concrete - soil) * depth
    if spare <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall alone presses harder on the ground than the filled tank next to it.",
            hint="No width gives equal pressure here. Use a lower wall or a footing.",
        )
    balanced = load / spare
    width = v["wall_width"] / 1000.0 if v["wall_width"] is not None else max(balanced, 0.3)
    if width < 0.3 * (1.0 - 1e-9):
        ctx.warn("wall_too_thin", "API 650, B.4.2.2 asks for a ringwall at least 300 mm thick.")
    if width > 0.46 * (1.0 + 1e-9):
        ctx.warn("consider_footing", "Above a width of 460 mm API 650, B.4.2.3 f suggests a footing below the wall.")
    ratio = v["earth_pressure_ratio"]
    side = ratio * (liquid * depth + soil * depth**2 / 2.0)
    tension = side * v["diameter"] / 2.0
    by_force = tension * 1000.0 / v["steel_stress"]
    by_shrinkage = 0.0025 * width * depth * 1e6
    return {
        "balanced_width": balanced * 1000.0,
        "used_width": width * 1000.0,
        "hoop_tension": tension,
        "hoop_steel": max(by_force, by_shrinkage),
        "tension_steel": by_force,
        "shrinkage_steel": by_shrinkage,
        "vertical_steel": 0.0015 * width * 1e6,
        "wall_pressure": load / width + liquid / 2.0 + concrete * depth,
        "fill_pressure": liquid + soil * depth,
        "side_force": side,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 concrete ringwall width and hoop steel",
        version="1.0.0",
        summary="First size of the concrete ringwall under the shell of a storage tank: the width at which wall and fill press equally on the ground, the hoop tension from the fill, and the least reinforcement of API 650, Appendix B.",
        keywords=(
            "ringwall foundation tank",
            "concrete ring wall width",
            "ringwall hoop reinforcement",
            "API 650 Appendix B ringwall",
            "tank foundation ring beam",
            "储罐环墙基础",
            "环墙宽度",
            "环墙配筋",
            "API 650 附录 B",
        ),
        inputs=(
            DIAMETER,
            positive("shell_load", "Weight of shell, roof share and snow on one metre of wall.", "kN/m", "w"),
            positive("liquid_level", "Highest level of product or test water.", "m", "H"),
            LIQUID,
            positive("wall_height", "Height of the ringwall.", "m", "h_w", hard_max=5.0),
            positive("wall_width", "Width of the ringwall, if it is chosen already.", "mm", "b", required=False),
            positive("steel_stress", "Allowable tension of the reinforcement.", "MPa", "f_s"),
            Param(
                "earth_pressure_ratio",
                "Side pressure over vertical pressure in the fill.",
                symbol="K",
                default=0.5,
                default_reason="API 650, B.4.2.3 a without a soil report; 0.3 is allowed for granular fill",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            CONCRETE,
            SOIL,
        ),
        outputs=(
            Output("balanced_width", "Width with equal pressure below wall and fill.", "mm", "b_0"),
            Output("used_width", "Width that the other results use.", "mm", "b_u"),
            Output("hoop_tension", "Hoop tension in the wall.", "kN", "T_h"),
            Output("hoop_steel", "Area of the hoop bars in the cross-section.", "mm**2", "A_h"),
            Output("tension_steel", "Hoop bars for the tension alone.", "mm**2", "A_T"),
            Output("shrinkage_steel", "Least hoop bars for heat and shrinkage.", "mm**2", "A_min"),
            Output("vertical_steel", "Least vertical bars on one metre of wall.", "mm**2", "A_v"),
            Output("wall_pressure", "Pressure on the ground below the wall.", "kPa", "p_w"),
            Output("fill_pressure", "Pressure at the same depth below the fill.", "kPa", "p_f"),
            Output("side_force", "Push of the fill on one metre of wall.", "kN/m", "F_s"),
        ),
        formulas=(
            "b_0 = w/[γ_L·H/2 − (γ_c − γ_s)·h_w], γ = ρ·g, ρ_L = 1000·G; b_u = b, or max(b_0, 300 mm) where b is not given",
            "F_s = K·(γ_L·H·h_w + γ_s·h_w²/2), T_h = F_s·D/2",
            "A_T = T_h/f_s, A_min = 0.0025·b_u·h_w, A_h = max(A_T, A_min), A_v = 0.0015·b_u·1 m",
            "p_w = w/b_u + γ_L·H/2 + γ_c·h_w, p_f = γ_L·H + γ_s·h_w",
        ),
        assumptions=(
            "The shell stands on the middle of the wall, so the liquid presses on the inner half of its width.",
            "The soil outside the wall does not help against the push of the fill.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "A first size only. Bending and twist from an eccentric load, wind, earthquake and uneven ground need a full design, by ACI 318 or your national concrete code.",
            "Whether the ground carries the pressure is a separate check, see mechanical/T-3102.",
        ),
        sources=(
            api650(
                "Appendix B, B.4.2",
                "Smallest thickness, side pressure ratio and least reinforcement. The width for equal pressure is our own balance of weights.",
            ),
        ),
        related=("mechanical/T-3102", "mechanical/T-3103", "mechanical/T-3107", "mechanical/T-1006"),
        formula=_formula,
    )
)
