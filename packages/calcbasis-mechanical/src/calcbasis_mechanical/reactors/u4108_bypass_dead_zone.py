"""mechanical/U-4108 — stirred tank with bypass and dead zone."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MODELS_CHAPTER, missing, nonnegative, one_of, own, positive, scope_error

CALC_ID = "mechanical/U-4108"


def _formula(v, ctx):
    tau, given = (
        v["space_time"],
        [n for n in ("active_share", "bypass_share", "slope", "intercept") if v[n] is not None],
    )
    if given == ["active_share", "bypass_share"]:
        active, bypass = v["active_share"], v["bypass_share"]
    elif given == ["slope", "intercept"]:
        bypass = -math.expm1(-v["intercept"])
        active = math.exp(-v["intercept"]) / (v["slope"] * tau)
        if active > 1.0:
            if active > 1.05:
                raise scope_error(
                    CALC_ID, "the test gives more mixed volume than there is.", "Check slope and space_time."
                )
            active = 1.0
            ctx.warn("active_above_one", "The test gives slightly more mixed volume than there is; 1 is used.")
    else:
        raise missing(
            CALC_ID, "the two shares are missing.", "Give active_share and bypass_share, or slope and intercept."
        )
    out = {"active_result": active, "bypass_result": bypass}
    kind = one_of(CALC_ID, v, ("rate_constant", "rate_constant_second"), required=False)
    if kind is None:
        return out
    if kind == "rate_constant":
        speed = v["rate_constant"]
    elif v["concentration"] is None:
        raise missing(CALC_ID, "a second order reaction needs the concentration.", "Give concentration.")
    else:
        speed = v["rate_constant_second"] * v["concentration"]

    def tank(z):
        """Conversion of an ideal tank at the dimensionless space time z."""
        if kind == "rate_constant":
            return z / (1.0 + z)
        return 2.0 * z / (1.0 + 2.0 * z + math.sqrt(1.0 + 4.0 * z))

    mixed = tank(speed * active * tau / (1.0 - bypass))
    real = (1.0 - bypass) * mixed
    need = real / (1.0 - real) ** (1 if kind == "rate_constant" else 2) / speed
    return out | {
        "conversion_real": real,
        "conversion_ideal": tank(speed * tau),
        "conversion_mixed": mixed,
        "volume_lost": 1.0 - need / tau,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Real stirred tank with bypass and dead zone",
        version="1.0.0",
        summary=(
            "Active volume and bypass of a stirred tank from the line of a tracer step, and the conversion of a "
            "first or second order reaction in the real tank compared with the ideal one."
        ),
        keywords=(
            "CSTR bypassing dead space",
            "two parameter model",
            "non-ideal stirred tank",
            "short-circuit",
            "dead volume conversion",
            "step tracer CSTR",
            "短路",
            "死区",
            "非理想连续釜",
            "两参数模型",
            "示踪阶跃",
            "有效容积",
        ),
        inputs=(
            positive("space_time", "Whole volume over whole flow.", "min", "τ"),
            Param(
                "active_share",
                "Share of the volume that is mixed. Give this and bypass_share, or slope and intercept.",
                unit="1",
                symbol="α_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "bypass_share",
                "Share of the flow that passes by.",
                unit="1",
                symbol="β_g",
                hard_min=0.0,
                hard_max=0.9999,
                required=False,
            ),
            positive(
                "slope",
                "Slope of the line ln[C_T0/(C_T0 − C_T)] over the time after a step of tracer.",
                "1/min",
                "S_T",
                required=False,
            ),
            nonnegative("intercept", "Value of this line at the time 0.", "1", "I_T", required=False),
            positive(
                "rate_constant",
                "First order rate constant. Give one constant for the conversion.",
                "1/min",
                "k_1",
                required=False,
            ),
            positive("rate_constant_second", "Second order rate constant.", "L/(mol*min)", "k_2", required=False),
            positive(
                "concentration",
                "Concentration of A in the feed, for the second order.",
                "mol/L",
                "C_A0",
                required=False,
            ),
        ),
        outputs=(
            Output("active_result", "Share of the volume that is mixed.", "1", "α"),
            Output("bypass_result", "Share of the flow that passes by.", "1", "β"),
            Output("conversion_real", "Conversion in the real tank.", "1", "X_r"),
            Output("conversion_ideal", "Conversion in an ideal tank of the same volume.", "1", "X_i"),
            Output("conversion_mixed", "Conversion inside the mixed part.", "1", "X_m"),
            Output(
                "volume_lost",
                "Share of the volume that an ideal tank with the same conversion would not need.",
                "1",
                "x_v",
            ),
        ),
        formulas=(
            "β = 1 − exp(−I_T), α = (1 − β)/(S_T·τ)",
            "τ_m = α·τ/(1 − β)",
            "X_m = k_1·τ_m/(1 + k_1·τ_m), or X_m/(1 − X_m)² = k_2·C_A0·τ_m",
            "X_r = (1 − β)·X_m, x_v = 1 − τ_i(X_r)/τ",
        ),
        assumptions=(
            (
                "A part of the flow passes by without mixing, the dead zone exchanges nothing, the rest is ideally "
                "mixed."
            ),
            "Constant density and temperature. The tracer was added as a step at the inlet.",
        ),
        limitations=(
            "Two numbers describe the tank only at the stirrer speed, level and viscosity of the test.",
            "A slow exchange with the dead zone shows as a bend in the tracer line and needs another model.",
        ),
        sources=(
            MODELS_CHAPTER,
            own(
                "Balances of the mixed part and of the bypass",
                "The step response is a straight line in the logarithm; its slope and intercept give both shares.",
            ),
        ),
        related=(
            "mechanical/U-4002",
            "mechanical/U-3101",
            "mechanical/U-4001",
        ),
        formula=_formula,
    )
)
