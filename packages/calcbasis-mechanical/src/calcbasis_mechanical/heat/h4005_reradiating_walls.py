"""mechanical/H-4005 — two surfaces joined by insulated walls."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import fraction, positive, scope_error, temperature
from ._radiation import AHTT_ENCLOSURE, emissive_power, emissivity, temperature_of

CALC_ID = "mechanical/H-4005"


def _formula(v, ctx):
    a1, a2, direct = v["area_1"], v["area_2"], v["view_factor"]
    back = direct * a1 / a2
    if back > 1.0 + 1e-9:
        raise scope_error(
            CALC_ID, f"F_21 = {back:.4g} would exceed 1.", "F_12 cannot be greater than A_2/A_1: check the areas."
        )
    to_wall_1, to_wall_2 = a1 * (1.0 - direct), a2 * max(1.0 - back, 0.0)
    around = to_wall_1 * to_wall_2 / (to_wall_1 + to_wall_2) if to_wall_1 > 0.0 and to_wall_2 > 0.0 else 0.0
    if a1 * direct + around <= 0.0:
        raise scope_error(CALC_ID, "no radiation passes between the surfaces.", "Check the view factor.")
    skins = [(1.0 - v[f"emissivity_{i}"]) / (v[f"emissivity_{i}"] * a) for i, a in ((1, a1), (2, a2))]
    resistance = sum(skins) + 1.0 / (a1 * direct + around)
    e1, e2 = emissive_power(v["temperature_1"]), emissive_power(v["temperature_2"])
    flow = (e1 - e2) / resistance
    out = {"heat_flow": flow, "transfer_factor": 1.0 / (a1 * resistance)}
    if to_wall_1 + to_wall_2 > 0.0:
        b1, b2 = e1 - flow * skins[0], e2 + flow * skins[1]
        out["wall_temperature"] = temperature_of((to_wall_1 * b1 + to_wall_2 * b2) / (to_wall_1 + to_wall_2))
    if direct > 0.0:
        bare = sum(skins) + 1.0 / (a1 * direct)
        out["direct_flow"], out["gain"] = (e1 - e2) / bare, bare / resistance
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two surfaces in a furnace with insulated, reradiating walls",
        version="1.0.0",
        summary=(
            "Heat that passes by radiation from a hot to a cold surface when the walls between them are insulated "
            "and send all heat back, with the temperature of these walls and the gain over an open space: heater "
            "rows and charge, muffles, ovens."
        ),
        keywords=(
            "reradiating surface enclosure",
            "refractory walls furnace radiation",
            "adiabatic wall radiation three surfaces",
            "two surfaces with insulated side walls",
            "muffle furnace heat transfer",
            "再辐射面",
            "绝热炉墙辐射",
            "三表面封闭腔",
            "耐火墙重辐射",
            "马弗炉辐射换热",
        ),
        inputs=(
            temperature("temperature_1", "Temperature of surface 1.", "t_1"),
            temperature("temperature_2", "Temperature of surface 2.", "t_2"),
            positive("area_1", "Area of surface 1.", "m**2", "A_1"),
            positive("area_2", "Area of surface 2.", "m**2", "A_2"),
            emissivity("emissivity_1", "Emissivity of surface 1.", "ε_1"),
            emissivity("emissivity_2", "Emissivity of surface 2.", "ε_2"),
            fraction("view_factor", "View factor from surface 1 to surface 2.", "F_12"),
        ),
        outputs=(
            Output("heat_flow", "Heat flow from surface 1 to surface 2.", "W", "Q"),
            Output("wall_temperature", "Temperature of the insulated walls.", "degC", "t_w"),
            Output(
                "transfer_factor",
                "Heat flow over that between black surfaces that see only each other, on area 1.",
                "1",
                "F_e",
            ),
            Output(
                "direct_flow",
                "Heat flow between the same surfaces if the walls were cold and black, through F_12 alone.",
                "W",
                "Q_o",
            ),
            Output("gain", "Heat flow over the latter.", "1", "x_g"),
        ),
        formulas=(
            "F_1w = 1 − F_12, F_2w = 1 − F_12·A_1/A_2",
            "G = A_1·F_12 + 1/(1/(A_1·F_1w) + 1/(A_2·F_2w))",
            "R = (1 − ε_1)/(ε_1·A_1) + 1/G + (1 − ε_2)/(ε_2·A_2)",
            "Q = σ·(T_1⁴ − T_2⁴)/R, F_e = 1/(A_1·R)",
            "B_1 = σ·T_1⁴ − Q·(1 − ε_1)/(ε_1·A_1), B_2 = σ·T_2⁴ + Q·(1 − ε_2)/(ε_2·A_2)",
            "σ·T_w⁴ = (A_1·F_1w·B_1 + A_2·F_2w·B_2)/(A_1·F_1w + A_2·F_2w)",
            "Q_o = σ·(T_1⁴ − T_2⁴)/[(1 − ε_1)/(ε_1·A_1) + 1/(A_1·F_12) + (1 − ε_2)/(ε_2·A_2)], x_g = Q/Q_o",
        ),
        assumptions=(
            "Surfaces 1 and 2 do not see themselves, and the walls close the space between them.",
            (
                "The walls lose no heat, have one temperature and are grey and diffuse; their emissivity then does "
                "not matter."
            ),
        ),
        limitations=(
            "A gas that radiates, such as flue gas, is not covered.",
            "Walls with losses or several zones: mechanical/H-4004.",
        ),
        sources=(AHTT_ENCLOSURE,),
        related=(
            "mechanical/H-4004",
            "mechanical/V-9017",
            "mechanical/H-4101",
        ),
        formula=_formula,
    )
)
