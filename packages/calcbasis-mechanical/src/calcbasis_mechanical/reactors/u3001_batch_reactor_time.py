"""mechanical/U-3001 — batch reactor: time and conversion."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import DESIGN_EQUATIONS, RATE_INTEGRAL, fraction, nonnegative, one_of
from ._kinetics import KINETICS, RATE_LAWS, rate_law

CALC_ID = "mechanical/U-3001"


def _formula(v, ctx):
    law = rate_law(CALC_ID, v)
    if one_of(CALC_ID, v, ("conversion", "time")) == "conversion":
        x = v["conversion"]
        t = law.integral(x) / law.speed
    else:
        t = v["time"]
        x = law.conversion(law.speed * t)
    out = {
        "time_result": t,
        "conversion_result": x,
        "concentration_out": law.c0 * (1.0 - x),
        "conversion_limit": law.limit,
        "rate_start": law.rate(0.0),
        "rate_end": law.rate(x),
    }
    if t > 0.0:
        out["mean_rate"] = law.c0 * x / t
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Batch reactor: reaction time and conversion",
        version="1.0.0",
        summary=(
            "Time to reach a conversion in a well mixed batch reactor at constant temperature, or the conversion "
            "after a time, for any order, for two reactants and for a reversible first order reaction."
        ),
        keywords=(
            "batch reactor time",
            "batch reactor design equation",
            "reaction time isothermal",
            "conversion after time batch",
            "second order two reactants",
            "reversible first order batch",
            "间歇釜反应时间",
            "间歇反应器",
            "等温间歇反应",
            "转化率与时间",
            "可逆一级反应",
        ),
        inputs=(
            *KINETICS,
            fraction("conversion", "Wanted conversion of A. Give this or the time.", "X_g", required=False),
            nonnegative("time", "Reaction time.", "min", "t_g", required=False),
        ),
        outputs=(
            Output("time_result", "Reaction time.", "min", "t"),
            Output("conversion_result", "Conversion of A.", "1", "X"),
            Output("concentration_out", "Concentration of A at the end.", "mol/L", "C_A"),
            Output("conversion_limit", "Highest conversion: at equilibrium, or when B is used up.", "1", "X_m"),
            Output("rate_start", "Rate at the start.", "mol/(L*min)", "r_s"),
            Output("rate_end", "Rate at the end.", "mol/(L*min)", "r_e"),
            Output("mean_rate", "Mean rate over the batch.", "mol/(L*min)", "r_m"),
        ),
        formulas=(
            *RATE_LAWS,
            "G(X) = ∫dX/g from 0 to X",
            "t = G(X)/s",
            "C_A = C_A0·(1 − X), r_m = C_A0·X/t",
            "X_m = 1 (power), min(1, M_B/b) (two_reactants), (K − M_P)/(1 + K) (reversible)",
        ),
        assumptions=(
            "Well mixed, constant temperature and constant volume. All reactants are in the vessel at the start.",
        ),
        limitations=(
            (
                "The time to fill, heat, cool and empty comes on top; mechanical/S-7009 turns the cycle into the "
                "volume of the vessels."
            ),
            (
                "For rates known only as a table use mechanical/U-3002, for a reactant that is fed slowly "
                "mechanical/U-3005."
            ),
        ),
        sources=(
            DESIGN_EQUATIONS,
            RATE_INTEGRAL,
        ),
        related=(
            "mechanical/U-2004",
            "mechanical/U-3002",
            "mechanical/U-3005",
            "mechanical/S-7009",
        ),
        formula=_formula,
    )
)
