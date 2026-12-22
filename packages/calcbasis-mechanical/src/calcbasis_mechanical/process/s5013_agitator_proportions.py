"""mechanical/S-5013 — usual proportions of an agitator."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, MIXING_GUIDE, positive, share

CALC_ID = "mechanical/S-5013"

# clearance over impeller diameter (best, least, most), highest liquid over tank diameter for blending and
# solids with one and two impellers, power number
IMPELLERS = {
    "pitched_blade": (0.67, 0.3, 0.7, (1.2, 1.9), (1.1, 1.7), 1.62),
    "hydrofoil": (1.0, 0.7, 1.3, (1.3, 2.1), (1.2, 1.9), None),
    "flat_blade": (0.3, 0.16, 0.5, (1.0, 1.5), (0.7, 0.9), 3.60),
    "disc_turbine": (0.3, 0.16, 0.5, (1.0, 1.5), (0.7, 0.9), 4.75),
}


def _formula(v, ctx):
    best, least, most, blending, solids, power = IMPELLERS[v["impeller"]]
    one, two = solids if v["duty"] == "solids" else blending
    tank = v["tank_diameter"]
    level = v["liquid_height"] / tank
    if level > two * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the liquid is {level:.3g} tank diameters deep; two impellers reach {two:g}. "
            "No result is returned.",
            hint="Use a wider tank or a design with three or more impellers from the supplier.",
        )
    d = v["diameter_ratio"] * tank
    if not 0.25 <= v["diameter_ratio"] <= 0.4:
        ctx.warn("unusual_size", "Impellers are usually 0.25 to 0.4 of the tank diameter, larger in thick liquids.")
    if best * d >= v["liquid_height"]:
        ctx.warn("above_liquid", "At the best height the impeller stands above the liquid; use the least clearance.")
    baffle = tank / 12.0
    out = {
        "impeller_diameter": d,
        "impellers": 1 if level <= one * (1.0 + 1e-9) else 2,
        "clearance": best * d,
        "clearance_low": least * d,
        "clearance_high": most * d,
        "level_ratio": level,
        "single_height": one * tank,
        "baffle_width": baffle,
        "baffle_gap": baffle / 6.0,
        "liquid_volume": math.pi * tank**2 * v["liquid_height"] / 4.0 / 1e9,
    }
    if power is not None:
        out["power_number"] = power
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Agitator proportions: impeller, height, number and baffles",
        version="1.0.0",
        summary=(
            "Usual proportions of a stirred tank: impeller diameter, distance from the bottom, one or two "
            "impellers for the depth of the liquid, and the baffles. A start before the other agitator "
            "calculations."
        ),
        keywords=(
            "agitator proportions",
            "impeller off-bottom clearance",
            "baffle width stirred tank",
            "number of impellers",
            "impeller to tank diameter ratio",
            "impeller distance from bottom",
            "搅拌器比例",
            "桨叶离底高度",
            "搅拌桨离罐底高度",
            "挡板宽度",
            "搅拌桨层数",
            "桨径比",
        ),
        inputs=(
            positive("tank_diameter", "Inside diameter of the tank.", "mm", "T_k"),
            positive("liquid_height", "Depth of the liquid.", "mm", "H"),
            Param(
                "impeller",
                "Pitched blade turbine (4 blades at 45°), hydrofoil, flat blade turbine (4 blades) or disc turbine (6 blades).",
                kind="choice",
                choices=("pitched_blade", "hydrofoil", "flat_blade", "disc_turbine"),
                required=False,
                default="pitched_blade",
                default_reason="suits most duties",
            ),
            Param(
                "duty",
                "Blending of liquids or suspension of solids.",
                kind="choice",
                choices=("blending", "solids"),
                required=False,
                default="blending",
                default_reason="the most common duty",
            ),
            share(
                "diameter_ratio",
                "Impeller diameter over tank diameter.",
                "x_D",
                required=False,
                default=0.33,
                default_reason="a third of the tank, usual for thin liquids",
            ),
        ),
        outputs=(
            Output("impeller_diameter", "Diameter of the impeller.", "mm", "D"),
            Output("impellers", "Number of impellers on the shaft.", "1", "n_i"),
            Output("clearance", "Best distance from the bottom to the impeller.", "mm", "C_b"),
            Output("clearance_low", "Least distance.", "mm", "C_1"),
            Output("clearance_high", "Largest distance.", "mm", "C_2"),
            Output("power_number", "Power number of one impeller in turbulent flow with baffles.", "1", "N_p"),
            Output("level_ratio", "Depth of the liquid over the tank diameter.", "1", "x_H"),
            Output("single_height", "Deepest liquid for one impeller.", "mm", "H_1"),
            Output("baffle_width", "Width of each of the four baffles.", "mm", "w_b"),
            Output("baffle_gap", "Gap between baffle and wall.", "mm", "s_b"),
            Output("liquid_volume", "Liquid in a tank with a flat bottom.", "m**3", "V"),
        ),
        formulas=(
            "D = x_D·T_k, x_H = H/T_k",
            "C_b, C_1, C_2 = (0.67, 0.3, 0.7)·D pitched blade, (1.0, 0.7, 1.3)·D hydrofoil, (0.3, 0.16, 0.5)·D flat blade and disc",
            "H_1 = x_1·T_k; blending x_1 = 1.2, 1.3, 1.0; solids 1.1, 1.2, 0.7 in the same order",
            "n_i = 1 up to H_1, else 2 up to 1.9, 2.1, 1.5 (blending) or 1.7, 1.9, 0.9 (solids) tank diameters",
            "w_b = T_k/12, s_b = w_b/6, four baffles",
            "N_p = 1.62 pitched blade, 3.60 flat blade, 4.75 disc turbine",
            "V = π·T_k²·H/4",
        ),
        assumptions=(("Thin liquid in turbulent flow and a shaft in the middle of the tank."),),
        limitations=(
            (
                "These are the proportions of one manufacturer, a start and not limits. Other blade widths change "
                "the power number."
            ),
            ("A hydrofoil has a power number of 0.3 to 0.6; take the value of the maker."),
            (
                "Thick liquids need narrower baffles or none and larger impellers. Anchors and ribbons follow "
                "other rules, see mechanical/S-5010."
            ),
        ),
        sources=(
            MIXING_GUIDE,
            MECHANICS,
        ),
        related=(
            "mechanical/S-5001",
            "mechanical/S-5004",
            "mechanical/S-5006",
        ),
        formula=_formula,
    )
)
