"""mechanical/U-3206 — packed bed reactor with pressure drop."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    DESIGN_EQUATIONS,
    LECTURE_PRESSURE_DROP,
    LECTURE_STOICHIOMETRY,
    bisect,
    fraction,
    missing,
    nonnegative,
    one_of,
    positive,
    scope_error,
)

CALC_ID = "mechanical/U-3206"


PIECES = 200
FAR = 23.0  # −ln(1 − X) at which A counts as used up


def _bed(n, e, a, end):
    """r_0·W/F_A0 and (p/p_0)² at u = −ln(1 − X) = end, or None if the pressure runs out before."""
    h = end / PIECES
    w, y = 0.0, 1.0

    def slope(u, square):
        if square <= 0.0:
            return None
        rest = math.exp(-u)
        grow = 1.0 + e * (1.0 - rest)
        step = rest * (grow / (rest * math.sqrt(square))) ** n
        return step, -a * grow * step

    for i in range(PIECES):
        u = i * h
        k1 = slope(u, y)
        k2 = k1 and slope(u + h / 2.0, y + h / 2.0 * k1[1])
        k3 = k2 and slope(u + h / 2.0, y + h / 2.0 * k2[1])
        k4 = k3 and slope(u + h, y + h * k3[1])
        if not k4:
            return None
        w += h / 6.0 * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        y += h / 6.0 * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
    return (w, y) if y > 0.0 else None


def _formula(v, ctx):
    n, e, unit = v["order"], v["feed_fraction"] * v["mole_change"], v["molar_flow"] / v["inlet_rate"]
    given = one_of(CALC_ID, v, ("pressure_parameter", "clean_pressure_ratio"))
    if given == "pressure_parameter":
        alpha = v["pressure_parameter"]
    else:
        if v["reference_mass"] is None:
            raise missing(CALC_ID, "the pressure ratio needs reference_mass.", "Give the mass it belongs to.")
        alpha = (1.0 - v["clean_pressure_ratio"] ** 2) / v["reference_mass"]
    a = alpha * unit
    if one_of(CALC_ID, v, ("conversion", "catalyst_mass")) == "conversion":
        x = v["conversion"]
        if x > 1.0 - 1e-9:
            raise scope_error(CALC_ID, "full conversion cannot be set as a target here.", "Ask for 0.9999 or less.")
        end = -math.log1p(-x)
        state = _bed(n, e, a, end)
        if state is None:
            raise scope_error(
                CALC_ID, "the pressure is used up before this conversion is reached.", "Lower the pressure drop."
            )
        mass = state[0] * unit
    else:
        mass = v["catalyst_mass"]

        def gap(u):
            now = _bed(n, e, a, u)
            return 1.0 if now is None else now[0] - mass / unit

        end = bisect(gap, 0.0, FAR, 60)
        if end > FAR * (1.0 - 1e-9):
            raise scope_error(CALC_ID, "A is used up within this mass of catalyst.", "Take less catalyst.")
        state = _bed(n, e, a, end * (1.0 - 1e-9))
        if state is None or abs(state[0] * unit - mass) > 1e-3 * mass:
            raise scope_error(CALC_ID, "the pressure is used up before the end of the bed.", "Lower the pressure drop.")
        x = -math.expm1(-end)
    pressure = math.sqrt(state[1])
    free = _bed(n, e, 0.0, end)[0] * unit
    if pressure < 0.5:
        ctx.warn("large_pressure_drop", "More than half of the pressure is lost in the bed.")
    out = {
        "catalyst_mass_result": mass,
        "conversion_result": x,
        "pressure_ratio": pressure,
        "parameter_used": alpha,
        "mass_no_drop": free,
        "outlet_rate": v["inlet_rate"] * ((1.0 - x) * pressure / (1.0 + e * x)) ** n,
        "expansion": e,
    }
    if free > 0.0:
        out["extra_catalyst"] = mass / free - 1.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Packed bed reactor: catalyst mass with pressure drop",
        version="1.0.0",
        summary=(
            "Mass of catalyst for a conversion, or the conversion with a given mass, in an isothermal fixed bed "
            "for a gas reaction of any order in A, with the fall of pressure along the bed and the change of the "
            "moles."
        ),
        keywords=(
            "packed bed reactor catalyst weight",
            "PBR design equation",
            "fixed bed reactor pressure drop conversion",
            "catalyst mass for conversion",
            "alpha pressure drop parameter",
            "固定床反应器",
            "催化剂质量",
            "催化剂用量",
            "固定床压降与转化率",
            "等温固定床",
        ),
        inputs=(
            Param("order", "Order of the reaction in A.", unit="1", symbol="n", hard_min=0.0, hard_max=4.0),
            positive(
                "inlet_rate",
                "Rate of A per mass of catalyst at the composition and pressure of the inlet.",
                "mol/(kg*min)",
                "r_0",
            ),
            positive("molar_flow", "Flow of A in the feed.", "mol/min", "F_A0"),
            fraction("conversion", "Wanted conversion of A. Give this or the mass of catalyst.", "X_g", required=False),
            positive("catalyst_mass", "Mass of catalyst.", "kg", "W_g", required=False),
            nonnegative(
                "pressure_parameter",
                "Pressure drop parameter α per mass of catalyst. Without reaction p² falls by the share α·W. Give this or the clean pressure drop.",
                "1/kg",
                "α_g",
                required=False,
            ),
            Param(
                "clean_pressure_ratio",
                "Outlet over inlet pressure without reaction, for the reference mass of catalyst.",
                unit="1",
                symbol="π_c",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            positive(
                "reference_mass", "Mass of catalyst that belongs to this pressure ratio.", "kg", "W_r", required=False
            ),
            Param(
                "feed_fraction",
                "Mole fraction of A in the whole feed.",
                unit="1",
                symbol="y_A0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=1.0,
                default_reason="pure A",
            ),
            Param(
                "mole_change",
                "Change of the moles per mole of A.",
                unit="1",
                symbol="δ",
                hard_min=-1.0,
                hard_max=20.0,
                required=False,
                default=0.0,
                default_reason="moles stay the same",
            ),
        ),
        outputs=(
            Output("catalyst_mass_result", "Mass of catalyst.", "kg", "W"),
            Output("conversion_result", "Conversion of A.", "1", "X"),
            Output("pressure_ratio", "Outlet over inlet pressure.", "1", "π_p"),
            Output("parameter_used", "Pressure drop parameter.", "1/kg", "α"),
            Output("mass_no_drop", "Mass of catalyst without pressure drop for the same conversion.", "kg", "W_n"),
            Output("extra_catalyst", "Extra catalyst because of the pressure drop, as a share.", "1", "x_W"),
            Output("outlet_rate", "Rate per mass of catalyst at the outlet.", "mol/(kg*min)", "r_e"),
            Output("expansion", "Relative change of the moles at full conversion.", "1", "ε"),
        ),
        formulas=(
            "α = (1 − π_c²)/W_r, ε = y_A0·δ",
            "dX/dW = (r_0/F_A0)·[(1 − X)·π_p/(1 + ε·X)]^n",
            "dπ_p/dW = −α·(1 + ε·X)/(2·π_p)",
            "ε = 0: π_p = √(1 − α·W)",
            "W_n = (F_A0/r_0)·∫[(1 + ε·X)/(1 − X)]^n dX, x_W = W/W_n − 1",
            "r_e = r_0·[(1 − X)·π_p/(1 + ε·X)]^n",
        ),
        assumptions=(
            ("Plug flow, constant temperature, ideal gas, fresh catalyst. The rate includes any effect of the pores."),
        ),
        limitations=(
            (
                "The pressure drop without reaction comes from the Ergun equation, see mechanical/S-6301. A liquid "
                "keeps its concentration when the pressure falls: set the parameter to 0."
            ),
            "Reactions with much heat need the balance of energy as well.",
        ),
        sources=(
            DESIGN_EQUATIONS,
            LECTURE_PRESSURE_DROP,
            LECTURE_STOICHIOMETRY,
        ),
        related=(
            "mechanical/S-6301",
            "mechanical/U-2205",
            "mechanical/U-3202",
        ),
        formula=_formula,
    )
)
