"""mechanical/S-5001 — power of an agitator."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRENVILLE, MECHANICS, POWER_NUMBERS, SCALE_UP_GUIDE, positive

CALC_ID = "mechanical/S-5001"


def _formula(v, ctx):
    n, d, rho = v["speed"] / 60.0, v["impeller_diameter"] / 1000.0, v["density"]
    re = rho * n * d**2 / (v["viscosity"] / 1000.0)
    if re < 1e4:
        ctx.warn(
            "not_turbulent",
            f"The Reynolds number is {re:.3g}. Below about 10,000 the power number depends on it: read it from the "
            "curve of the impeller.",
        )
    power = v["power_number"] * v["impeller_count"] * rho * n**3 * d**5
    out = {
        "power": power / 1000.0,
        "torque": power / (2.0 * math.pi * n),
        "reynolds": re,
        "tip_speed": math.pi * n * d,
    }
    if v["liquid_volume"] is not None:
        out["specific_power"] = power / 1000.0 / v["liquid_volume"]
        out["mass_power"] = power / (rho * v["liquid_volume"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Agitator power, torque and Reynolds number",
        version="1.0.0",
        summary=(
            "Power and torque that an impeller in a stirred tank takes, from its power number, speed and "
            "diameter. With the Reynolds number that tells whether the power number is constant, the tip speed "
            "and the power per volume."
        ),
        keywords=(
            "agitator power",
            "mixer power",
            "power number",
            "impeller Reynolds number",
            "stirred tank power",
            "Rushton turbine",
            "mixing power per volume",
            "搅拌功率",
            "功率准数",
            "搅拌雷诺数",
            "桨叶功率",
            "搅拌扭矩",
        ),
        inputs=(
            positive(
                "power_number",
                "Power number of one impeller. In turbulent flow with baffles about 0.3 for a fluid foil, 0.6 for a "
                "propeller, 1.27 for a pitched blade turbine, 4 for flat blades and 5 for a disc (Rushton) turbine.",
                "1",
                "N_p",
            ),
            positive("impeller_diameter", "Diameter of the impeller.", "mm", "D"),
            positive("speed", "Speed of the impeller.", "rpm", "N"),
            positive("density", "Density of the liquid or slurry.", "kg/m**3", "ρ"),
            positive("viscosity", "Dynamic viscosity of the liquid.", "mPa*s", "μ"),
            Param(
                "impeller_count",
                "Number of equal impellers on the shaft, far enough apart.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one impeller",
                hard_min=1,
                whole=True,
            ),
            positive("liquid_volume", "Liquid in the tank, for the power per volume.", "m**3", "V", required=False),
        ),
        outputs=(
            Output("power", "Power given to the liquid.", "kW", "P"),
            Output("torque", "Torque at the impeller shaft.", "N*m", "T"),
            Output("reynolds", "Reynolds number of the impeller.", "1", "Re"),
            Output("tip_speed", "Speed of the blade tips.", "m/s", "u_t"),
            Output("specific_power", "Power per volume.", "kW/m**3", "P_V"),
            Output("mass_power", "Power per mass.", "W/kg", "ε"),
        ),
        formulas=(
            "P = z·N_p·ρ·N³·D⁵",
            "T = P/(2·π·N)",
            "Re = ρ·N·D²/μ",
            "u_t = π·N·D",
            "P_V = P/V, ε = P/(ρ·V)",
        ),
        assumptions=(
            ("Baffled tank, liquid without gas, steady speed."),
            ("Several impellers stand at least about one diameter apart, so that each takes its full power."),
        ),
        limitations=(
            ("The motor also has to carry the losses of gearbox and seal and needs a reserve."),
            (
                "Gas under the impeller lowers the power; without baffles a vortex forms and the power number is "
                "smaller."
            ),
        ),
        sources=(
            POWER_NUMBERS,
            GRENVILLE,
            SCALE_UP_GUIDE,
            MECHANICS,
        ),
        related=(
            "mechanical/S-5004",
            "mechanical/S-5006",
            "mechanical/S-5011",
            "mechanical/V-9603",
        ),
        formula=_formula,
    )
)
