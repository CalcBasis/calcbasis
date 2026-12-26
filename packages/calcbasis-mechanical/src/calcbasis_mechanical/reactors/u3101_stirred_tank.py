"""mechanical/U-3101 — one continuous stirred tank."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import DESIGN_EQUATIONS, RATE_INTEGRAL, fraction, one_of, positive
from ._kinetics import KINETICS, RATE_LAWS, rate_law

CALC_ID = "mechanical/U-3101"


def _formula(v, ctx):
    law, flow = rate_law(CALC_ID, v), v["flow"]
    if one_of(CALC_ID, v, ("conversion", "volume")) == "conversion":
        x = v["conversion"]
        tau = law.tank_number(x) / law.speed
        volume = flow * tau / 60.0
    else:
        volume = v["volume"]
        tau = 60.0 * volume / flow
        x = law.tank(law.speed * tau)
    out = {
        "volume_result": volume,
        "conversion_result": x,
        "space_time": tau,
        "rate_out": law.rate(x),
        "concentration_out": law.c0 * (1.0 - x),
        "conversion_limit": law.limit,
        "converted_flow": flow * law.c0 * x,
    }
    if 0.0 < x < law.limit:
        out["plug_flow_volume"] = flow * law.integral(x) / law.speed / 60.0
        out["volume_ratio"] = volume / out["plug_flow_volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Continuous stirred tank reactor: volume and conversion",
        version="1.0.0",
        summary=(
            "Volume of one continuous stirred tank for a conversion, or the conversion in a given volume, for any "
            "order, two reactants or a reversible reaction, and how much a tubular reactor would save."
        ),
        keywords=(
            "CSTR volume",
            "continuous stirred tank reactor",
            "CSTR conversion",
            "space time stirred tank",
            "back-mix reactor design",
            "连续搅拌釜",
            "全混流反应器",
            "连续釜体积",
            "全混釜转化率",
            "空时",
        ),
        inputs=(
            *KINETICS,
            positive("flow", "Volume flow of the feed.", "m**3/h", "q"),
            fraction("conversion", "Wanted conversion of A. Give this or the volume.", "X_g", required=False),
            positive("volume", "Volume of the reactor that holds the reacting liquid.", "m**3", "V_g", required=False),
        ),
        outputs=(
            Output("volume_result", "Volume of the reacting liquid.", "m**3", "V"),
            Output("conversion_result", "Conversion of A.", "1", "X"),
            Output("space_time", "Space time, equal to the mean residence time.", "min", "τ"),
            Output("rate_out", "Rate in the tank, that of the outlet composition.", "mol/(L*min)", "r_e"),
            Output("concentration_out", "Concentration of A at the outlet.", "mol/L", "C_A"),
            Output("conversion_limit", "Highest conversion: at equilibrium, or when B is used up.", "1", "X_m"),
            Output("converted_flow", "A converted.", "kmol/h", "F_X"),
            Output("plug_flow_volume", "Volume of an ideal tubular reactor for the same conversion.", "m**3", "V_p"),
            Output("volume_ratio", "Volume of the tank over that of the tubular reactor.", "1", "R_V"),
        ),
        formulas=(
            *RATE_LAWS,
            "τ = X/(s·g(X)) = C_A0·X/r_e, r_e = s·C_A0·g(X)",
            "V = q·τ/60",
            "V_p = q·G(X)/(60·s), G(X) = ∫dX/g from 0 to X, R_V = V/V_p",
            "C_A = C_A0·(1 − X), F_X = q·C_A0·X",
        ),
        assumptions=(
            (
                "Perfectly mixed, so the whole tank has the composition of the outlet. Steady state, constant "
                "temperature and density."
            ),
        ),
        limitations=(
            (
                "The volume is that of the liquid; add room for gas, foam and the stirrer. The size of the vessel for "
                "a residence time is in mechanical/S-1103."
            ),
            "For orders below 1 the tank may be the smaller reactor in part; the ratio shows it.",
        ),
        sources=(
            DESIGN_EQUATIONS,
            RATE_INTEGRAL,
        ),
        related=(
            "mechanical/U-3102",
            "mechanical/U-3201",
            "mechanical/S-1103",
            "mechanical/S-5001",
        ),
        formula=_formula,
    )
)
