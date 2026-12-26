"""mechanical/U-3201 — tubular reactor at constant density."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import DESIGN_EQUATIONS, RATE_INTEGRAL, fraction, one_of, positive
from ._kinetics import KINETICS, RATE_LAWS, rate_law

CALC_ID = "mechanical/U-3201"


def _formula(v, ctx):
    law, flow = rate_law(CALC_ID, v), v["flow"]
    if one_of(CALC_ID, v, ("conversion", "volume")) == "conversion":
        x = v["conversion"]
        tau = law.integral(x) / law.speed
        volume = flow * tau / 60.0
    else:
        volume = v["volume"]
        tau = 60.0 * volume / flow
        x = law.conversion(law.speed * tau)
    out = {
        "volume_result": volume,
        "conversion_result": x,
        "space_time": tau,
        "rate_out": law.rate(x),
        "concentration_out": law.c0 * (1.0 - x),
        "conversion_limit": law.limit,
        "converted_flow": flow * law.c0 * x,
    }
    if x < law.limit:
        out["stirred_tank_volume"] = flow * law.tank_number(x) / law.speed / 60.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plug flow reactor: volume and conversion at constant density",
        version="1.0.0",
        summary=(
            "Volume of an ideal tubular reactor for a conversion, or the conversion in a given volume, at "
            "constant temperature and density, for any order, two reactants or a reversible reaction."
        ),
        keywords=(
            "plug flow reactor volume",
            "PFR design equation",
            "tubular reactor conversion",
            "isothermal PFR",
            "liquid phase tubular reactor",
            "活塞流反应器",
            "平推流反应器",
            "管式反应器体积",
            "等温管式反应器",
            "平推流转化率",
        ),
        inputs=(
            *KINETICS,
            positive("flow", "Volume flow of the feed.", "m**3/h", "q"),
            fraction("conversion", "Wanted conversion of A. Give this or the volume.", "X_g", required=False),
            positive("volume", "Volume of the reactor that holds the reacting liquid.", "m**3", "V_g", required=False),
        ),
        outputs=(
            Output("volume_result", "Volume of the reactor.", "m**3", "V"),
            Output("conversion_result", "Conversion of A.", "1", "X"),
            Output("space_time", "Space time, equal to the residence time.", "min", "τ"),
            Output("rate_out", "Rate at the outlet.", "mol/(L*min)", "r_e"),
            Output("concentration_out", "Concentration of A at the outlet.", "mol/L", "C_A"),
            Output("conversion_limit", "Highest conversion: at equilibrium, or when B is used up.", "1", "X_m"),
            Output("converted_flow", "A converted.", "kmol/h", "F_X"),
            Output("stirred_tank_volume", "Volume of one stirred tank for the same conversion.", "m**3", "V_t"),
        ),
        formulas=(
            *RATE_LAWS,
            "τ = G(X)/s, G(X) = ∫dX/g from 0 to X",
            "V = q·τ/60",
            "V_t = q·X/(60·s·g(X))",
            "C_A = C_A0·(1 − X), F_X = q·C_A0·X, r_e = s·C_A0·g(X)",
        ),
        assumptions=(
            ("Plug flow: no mixing along the tube, an even composition across it. Constant temperature and density."),
        ),
        limitations=(
            "Gases whose moles change are in mechanical/U-3202, packed beds in mechanical/U-3206.",
            "Laminar flow and mixing along the tube lower the conversion, see mechanical/U-4103.",
        ),
        sources=(
            DESIGN_EQUATIONS,
            RATE_INTEGRAL,
        ),
        related=(
            "mechanical/U-3101",
            "mechanical/U-3202",
            "mechanical/U-3204",
            "mechanical/U-4103",
        ),
        formula=_formula,
    )
)
