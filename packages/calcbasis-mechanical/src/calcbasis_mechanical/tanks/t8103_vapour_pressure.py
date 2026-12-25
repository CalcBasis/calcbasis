"""mechanical/T-8103 — true vapour pressure of a stored liquid (AP-42, 7.1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import positive
from ._vapour import LIQUID_INPUTS, PSI, Liquid, ap42, celsius, rankine

CALC_ID = "mechanical/T-8103"


def _boundary(liquid, target):
    """Temperature in °R at which the vapour pressure reaches the target in psi."""
    low, high = rankine(-90.0), rankine(300.0)
    if liquid.a is None:
        low = max(low, *(rankine(1.0 - row["antoine_c"]) for row in liquid.rows))

    def above(t):
        try:
            return liquid.pressure(t) > target
        except CalcError as error:
            if error.code == "invalid_value":  # far above any real pressure
                return True
            raise

    if above(low) or not above(high):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure limit is not reached between {celsius(low):.0f} °C and 300 °C.",
            hint="Leave out pressure_limit or check the constants.",
        )
    for _ in range(100):
        middle = (low + high) / 2.0
        low, high = (low, middle) if above(middle) else (middle, high)
    return high


def _formula(v, ctx):
    liquid, t = Liquid(CALC_ID, v), rankine(v["temperature"])
    p = liquid.pressure(t)
    liquid.warn(ctx, t)
    if p >= v["atmospheric_pressure"] / PSI:
        ctx.warn("boils", "The liquid boils at this temperature and air pressure. It needs a pressure tank or cooling.")
    result = {
        "vapor_pressure": p * PSI,
        "pressure_ratio": 100.0 * p * PSI / v["atmospheric_pressure"],
        "pressure_at_100f": liquid.pressure(559.67) * PSI,
    }
    if liquid.a is None:
        result["vapor_molar_mass"] = liquid.vapor_mass(t, None)
    else:
        result |= {"used_a": liquid.a, "used_b": liquid.b / 1.8}
    if v["pressure_limit"] is not None:
        result["limit_temperature"] = celsius(_boundary(liquid, v["pressure_limit"] / PSI))
        if p * PSI > v["pressure_limit"] * (1.0 + 1e-9):
            ctx.warn("above_limit", "The vapour pressure is above the given limit at this temperature.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="True vapour pressure from Reid vapour pressure (AP-42)",
        version="1.0.0",
        summary="True vapour pressure of gasoline, naphtha or crude oil from the Reid vapour pressure and the storage temperature, or of a mixture of chemicals by Raoult's law, and the temperature at which it reaches a limit (AP-42, Section 7.1).",
        keywords=(
            "true vapor pressure from Reid vapor pressure",
            "RVP to TVP",
            "TVP gasoline storage temperature",
            "crude oil vapour pressure",
            "Raoult's law storage tank",
            "Antoine equation mixture",
            "AP-42 Figure 7.1-14b",
            "真实蒸气压",
            "雷德蒸气压换算",
            "汽油真实蒸气压",
            "原油饱和蒸气压",
        ),
        inputs=(
            Param(
                "temperature",
                "Temperature of the liquid surface.",
                unit="degC",
                symbol="T",
                hard_min=-90.0,
                hard_max=300.0,
            ),
            *LIQUID_INPUTS,
            positive("pressure_limit", "Vapour pressure whose temperature is wanted.", "kPa", "P_lim", required=False),
            Param(
                "atmospheric_pressure",
                "Air pressure at the site.",
                unit="kPa",
                symbol="P_A",
                default=101.325,
                default_reason="standard air pressure at sea level",
                hard_min=50.0,
                hard_max=110.0,
            ),
        ),
        outputs=(
            Output("vapor_pressure", "True vapour pressure, absolute.", "kPa", "P"),
            Output("pressure_ratio", "Vapour pressure over air pressure.", "percent", "P/P_A"),
            Output("pressure_at_100f", "True vapour pressure at 37.8 °C (100 °F).", "kPa", "P_100"),
            Output("used_a", "Constant A that was used, for P in psi.", "1", "A_u"),
            Output("used_b", "Constant B that was used.", "K", "B_u"),
            Output("vapor_molar_mass", "Molar mass of the vapour above the chemicals.", "g/mol", "M_V"),
            Output("limit_temperature", "Temperature at which the limit is reached.", "degC", "T_lim"),
        ),
        formulas=(
            "P = exp(A − B/T), P in psi, T and B in °R",
            "refined stock: A = 15.64 − 1.854·√S − (0.8741 − 0.3280·√S)·ln RVP, B = 8742 − 1042·√S − (1049 − 179.4·√S)·ln RVP",
            "crude oil: A = 12.82 − 0.9672·ln RVP, B = 7261 − 1216·ln RVP",
            "chemicals: P = Σ x_i·10^(A_i − B_i/(T + C_i)), T in °C, P in mm Hg, x_i = (w_i/M_i)/Σ(w_j/M_j)",
            "M_V = Σ x_i·P_i·M_i/P",
        ),
        assumptions=(
            "The equations for petroleum use RVP and P in psi and S in °F per percent. Your units are converted.",
            "A mixture of chemicals follows Raoult's law: each one adds its own vapour pressure times its mole fraction.",
        ),
        limitations=(
            "The petroleum equations were fitted to charts, with RVP of 1 to 20 psi for refined stocks and 2 to 15 psi for crude oil. A measurement on the real stock is better.",
            "AP-42 says that the crude oil equation reads high. Above a true vapour pressure of 24.8 kPa, measure it by ASTM D6377.",
            "Raoult's law fails for mixtures of unlike liquids, such as alcohol in gasoline or water with chemicals. Each set of Antoine constants holds only in its own temperature range.",
        ),
        sources=(
            ap42(
                "7.1.3.1.1, Equations 1-25 to 1-28, Figures 7.1-13b to 7.1-16",
                "Equations for true vapour pressure. Checked with the values of Tables 7.1-2 and 7.1-3 and with worked examples 1 and 4.",
            ),
        ),
        related=("mechanical/T-8104", "mechanical/T-8101", "mechanical/T-8102"),
        formula=_formula,
    )
)
