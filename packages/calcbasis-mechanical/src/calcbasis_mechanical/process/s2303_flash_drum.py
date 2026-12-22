"""mechanical/S-2303 — flash drum: share of vapour and size."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS, PETROWIKI, liquid_heavier, positive, upright_diameter

CALC_ID = "mechanical/S-2303"


def _formula(v, ctx):
    rv, rl = v["vapor_density"], v["liquid_density"]
    liquid_heavier(CALC_ID, rl, rv)
    hf, hl, hv = v["feed_enthalpy"], v["liquid_enthalpy"], v["vapor_enthalpy"]
    if hv <= hl:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the vapour must have a higher enthalpy than the liquid.",
            hint="Check whether the two were swapped.",
        )
    share = (hf - hl) / (hv - hl)
    if not 0.0 < share < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the feed does not form two phases at this pressure. No result is returned.",
            hint="The enthalpy of the feed must lie between those of the liquid and of the vapour in the drum.",
        )
    vapor = share * v["feed_flow"]
    liquid = v["feed_flow"] - vapor
    gas = vapor / rv
    limit = v["k_factor"] * math.sqrt((rl - rv) / rv)
    least = upright_diameter(gas / 3600.0, limit)
    d = least if v["vessel_diameter"] is None else v["vessel_diameter"] / 1000.0
    speed = gas / 3600.0 / (math.pi * d**2 / 4.0)
    if speed > limit * (1.0 + 1e-9):
        ctx.warn("carryover", "The vapour is faster than allowed; it carries droplets out of the drum.")
    out = {
        "vapor_share": share,
        "vapor_flow": vapor,
        "liquid_flow": liquid,
        "vapor_volume_flow": gas,
        "velocity_limit": limit,
        "minimum_diameter": least * 1000.0,
        "velocity": speed,
    }
    if v["residence_time"] is not None:
        volume = liquid / rl / 60.0 * v["residence_time"]
        out["liquid_volume"] = volume
        out["liquid_height"] = 4.0 * volume / (math.pi * d**2) * 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flash drum: vapour share and drum diameter",
        version="1.0.0",
        summary=(
            "Share of a hot liquid that turns to vapour when it enters a drum at lower pressure, from a heat "
            "balance, and the diameter of an upright drum that keeps droplets out of the vapour. With the liquid "
            "height for a residence time."
        ),
        keywords=(
            "flash drum",
            "flash separator sizing",
            "flash vessel diameter",
            "adiabatic flash fraction",
            "flash vaporization",
            "knock-out after let-down valve",
            "闪蒸罐",
            "闪蒸率",
            "闪蒸罐直径",
            "绝热闪蒸",
            "闪蒸分离器",
        ),
        inputs=(
            positive("feed_flow", "Mass flow of the feed.", "kg/h", "W_f"),
            Param(
                "feed_enthalpy",
                "Enthalpy of the feed; throttling in the valve does not change it.",
                unit="kJ/kg",
                symbol="h_f",
            ),
            Param(
                "liquid_enthalpy",
                "Enthalpy of the boiling liquid at the pressure in the drum.",
                unit="kJ/kg",
                symbol="h_l",
            ),
            Param("vapor_enthalpy", "Enthalpy of the vapour at the pressure in the drum.", unit="kJ/kg", symbol="h_v"),
            positive("vapor_density", "Density of the vapour in the drum.", "kg/m**3", "ρ_v"),
            positive("liquid_density", "Density of the liquid in the drum.", "kg/m**3", "ρ_l"),
            positive("k_factor", "Souders-Brown factor of the drum, see mechanical/S-1003.", "m/s", "K"),
            positive("vessel_diameter", "Inside diameter, to check an existing drum.", "mm", "D", required=False),
            positive("residence_time", "Time the liquid stays in the drum.", "min", "t_l", required=False),
        ),
        outputs=(
            Output("minimum_diameter", "Smallest inside diameter of an upright drum.", "mm", "D_min"),
            Output("vapor_share", "Mass share of the feed that turns to vapour.", "1", "x_v"),
            Output("vapor_flow", "Mass flow of vapour.", "kg/h", "W_v"),
            Output("liquid_flow", "Mass flow of liquid.", "kg/h", "W_l"),
            Output("vapor_volume_flow", "Volume flow of vapour.", "m**3/h", "Q_v"),
            Output("velocity_limit", "Highest velocity of the vapour in the drum.", "m/s", "v_max"),
            Output("velocity", "Velocity of the vapour in the drum used.", "m/s", "v_v"),
            Output("liquid_volume", "Liquid in the drum.", "m**3", "V_l"),
            Output("liquid_height", "Height of that liquid in the shell.", "mm", "H_l"),
        ),
        formulas=(
            "x_v = (h_f − h_l)/(h_v − h_l)",
            "W_v = x_v·W_f, W_l = W_f − W_v, Q_v = W_v/ρ_v",
            "v_max = K·√[(ρ_l − ρ_v)/ρ_v]",
            "D_min = √[4·Q_v/(π·v_max)]",
            "v_v = 4·Q_v/(π·D²), D = D_min if not given",
            "V_l = W_l·t_l/ρ_l, H_l = 4·V_l/(π·D²)",
        ),
        assumptions=(
            ("No heat is lost and the velocity of the feed is left out of the balance."),
            ("Vapour and liquid leave in equilibrium at the pressure of the drum."),
        ),
        limitations=(
            (
                "For a mixture the enthalpies hold for the compositions after the flash; take them from a "
                "simulator or a property table."
            ),
            ("Water and steam: mechanical/P-415 finds the enthalpies from the pressures."),
            ("The drum also needs height above and below the inlet."),
        ),
        sources=(
            MECHANICS,
            PETROWIKI,
        ),
        related=(
            "mechanical/S-1003",
            "mechanical/P-415",
            "mechanical/S-2001",
            "mechanical/S-2304",
        ),
        formula=_formula,
    )
)
