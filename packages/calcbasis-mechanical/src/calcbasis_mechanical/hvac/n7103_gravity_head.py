"""mechanical/N-7103 — gravity head of heating water."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..piping.p122_water_properties import density
from ._common import GB_50736_WATER, scope_error

CALC_ID = "mechanical/N-7103"


def _formula(v, ctx):
    supply, back = v["supply_temperature"], v["return_temperature"]
    if supply <= back:
        raise scope_error(CALC_ID, "the supply water is not warmer than the return water.", "Swap the temperatures.")
    light, heavy = density(supply), density(back)
    if heavy <= light:
        raise scope_error(CALC_ID, "the supply water is not lighter here.", "Water is heaviest at 4 °C.")
    full = v["height"] * (heavy - light) * 9.81
    out = {"full_pressure": full, "design_pressure": 2.0 * full / 3.0, "supply_density": light, "return_density": heavy}
    if v["loop_loss"] is not None:
        out["share"] = out["design_pressure"] / (1000.0 * v["loop_loss"])
        if out["share"] > 0.15 * (1.0 + 1e-9):
            ctx.warn("strong_gravity", "The gravity head is above 15 % of the loss of the loop and upsets the balance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gravity head of a hot water heating system (GB 50736)",
        version="1.0.0",
        summary=(
            "Pressure that the lighter supply water and the heavier return water give to an upper heating loop, "
            "with the two thirds that clause 5.9.14 of GB 50736 counts in the balance of the loops."
        ),
        keywords=(
            "gravity head",
            "natural circulation",
            "thermosiphon pressure",
            "hot water heating",
            "vertical imbalance",
            "buoyancy head",
            "自然作用压力",
            "重力水头",
            "自然循环",
            "垂直失调",
            "双管系统",
        ),
        inputs=(
            Param(
                "height",
                "Height between the middles of the radiators of the two loops, or of boiler and radiator.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "supply_temperature",
                "Design temperature of the supply water.",
                unit="degC",
                symbol="t_g",
                hard_min=2.0,
                hard_max=130.0,
            ),
            Param(
                "return_temperature",
                "Design temperature of the return water.",
                unit="degC",
                symbol="t_h",
                hard_min=2.0,
                hard_max=130.0,
            ),
            Param(
                "loop_loss",
                "Pressure loss of the loop at design flow, to compare.",
                unit="kPa",
                symbol="ΔP",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("full_pressure", "Full gravity pressure.", "Pa", "p_g"),
            Output("design_pressure", "Part that counts in the balance.", "Pa", "H_g"),
            Output("supply_density", "Density of the supply water.", "kg/m**3", "ρ_g"),
            Output("return_density", "Density of the return water.", "kg/m**3", "ρ_h"),
            Output("share", "Counted part over the pressure loss of the loop.", "1", "s_g"),
        ),
        formulas=(
            "p_g = h·(ρ_h − ρ_g)·g",
            "H_g = 2·p_g/3",
            "s_g = H_g/(1000·ΔP)",
            "g = 9.81 m/s²",
        ),
        assumptions=(
            "The supply riser is full of supply water and the return riser of return water.",
            "Two thirds: the water is colder than at design for most of the winter.",
        ),
        limitations=(
            "The code prints the head in metres, but its equation gives Pa.",
            "The code asks for this check when the height is above 10 m.",
            "For natural circulation use the full pressure. The cooling of the water in the pipes adds to it.",
        ),
        sources=(GB_50736_WATER,),
        related=(
            "mechanical/N-7104",
            "mechanical/P-122",
            "mechanical/N-7101",
        ),
        formula=_formula,
    )
)
