"""mechanical/X-1008 — density of a liquid at a temperature."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import R_GAS, ZERO, one_of, positive, scope_error, temperature

CALC_ID = "mechanical/X-1008"


RACKETT = Source(
    title="Equation of state for saturated liquids",
    publisher="H. G. Rackett, Journal of Chemical & Engineering Data 15, 514-517",
    year=1970,
    license_status="method_cited",
    url="https://doi.org/10.1021/je60047a012",
    note="Constants checked against the documentation of the open-source library chemicals.",
)
COSTALD = Source(
    title="A new correlation for saturated densities of liquids and their mixtures",
    publisher="R. W. Hankinson, G. H. Thomson, AIChE Journal 25, 653-663",
    year=1979,
    license_status="method_cited",
    url="https://doi.org/10.1002/aic.690250412",
    note="Constants checked against the documentation of the open-source library chemicals.",
)


def _formula(v, ctx):
    tc, tr = v["critical_temperature"], (v["temperature"] + ZERO) / v["critical_temperature"]
    if not 0.0 < tr < 1.0:
        raise scope_error(CALC_ID, "the temperature is not below the critical point.", "Check the temperatures.")
    scale = R_GAS * tc / v["critical_pressure"] * 1000.0
    if one_of(CALC_ID, v, "rackett_constant", "known_density") == "rackett_constant":
        z = v["rackett_constant"]
    else:
        if v["known_temperature"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: known_temperature is missing.", hint="It belongs to the known density."
            )
        known = (v["known_temperature"] + ZERO) / tc
        if not 0.0 < known < 1.0:
            raise scope_error(CALC_ID, "the known density is not below the critical point.", "Check the temperatures.")
        volume = v["molar_mass"] / v["known_density"] * 1000.0
        z = (volume / scale) ** (1.0 / (1.0 + (1.0 - known) ** (2.0 / 7.0)))
        if not 0.15 <= z <= 0.4:
            raise scope_error(
                CALC_ID, f"the known density gives a Rackett constant of {z:.3g}.", "Usual are 0.22 to 0.30."
            )
    volume = scale * z ** (1.0 + (1.0 - tr) ** (2.0 / 7.0))
    out = {
        "density": v["molar_mass"] / volume * 1000.0,
        "molar_volume": volume,
        "used_rackett_constant": z,
        "expansion": -2.0 / 7.0 * (1.0 - tr) ** (-5.0 / 7.0) * math.log(z) / tc,
    }
    if (v["critical_volume"] is None) != (v["acentric_factor"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: COSTALD needs critical volume and acentric factor.", hint="Give both or none."
        )
    if v["critical_volume"] is not None:
        root = (1.0 - tr) ** (1.0 / 3.0)
        zero = 1.0 - 1.52816 * root + 1.43907 * root**2 - 0.81446 * root**3 + 0.190454 * root**4
        one = (-0.296123 + 0.386914 * tr - 0.0427258 * tr**2 - 0.0480645 * tr**3) / (tr - 1.00001)
        full = v["critical_volume"] * zero * (1.0 - v["acentric_factor"] * one)
        if full <= 0.0:
            raise scope_error(CALC_ID, "COSTALD gives no volume with these data.", "Check the acentric factor.")
        out["density_costald"] = v["molar_mass"] / full * 1000.0
    if tr > 0.95:
        ctx.warn("near_critical", "Above 95 % of the critical temperature both equations lose accuracy.")
    if tr < 0.25:
        ctx.warn("low_temperature", "Below a reduced temperature of 0.25 the equations are extrapolated.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Density of a liquid at another temperature (Rackett, COSTALD)",
        version="1.0.0",
        summary=(
            "Density and molar volume of a saturated liquid at a temperature from the critical point and either "
            "the Rackett constant or one known density, with the thermal expansion; a second estimate by the "
            "COSTALD equation."
        ),
        keywords=(
            "Rackett equation",
            "COSTALD",
            "saturated liquid density",
            "liquid density temperature dependence",
            "thermal expansion of a liquid",
            "molar volume of a liquid",
            "density of a solvent at higher temperature",
            "液体密度",
            "Rackett 方程",
            "饱和液体密度",
            "液体密度随温度变化",
            "液体体积膨胀系数",
            "溶剂密度换算",
        ),
        inputs=(
            temperature("temperature", "Temperature.", "t"),
            positive("molar_mass", "Molar mass.", "g/mol", "M"),
            Param(
                "critical_temperature", "Critical temperature.", unit="K", symbol="T_c", hard_min=1.0, hard_max=5000.0
            ),
            positive("critical_pressure", "Critical pressure.", "kPa", "P_c"),
            Param(
                "rackett_constant",
                "Rackett constant, or the critical compressibility factor in its place.",
                symbol="Z_R",
                hard_min=0.15,
                hard_max=0.4,
                required=False,
            ),
            positive(
                "known_density",
                "Known density of the liquid; replaces the Rackett constant.",
                "kg/m**3",
                "ρ_1",
                required=False,
            ),
            temperature("known_temperature", "Temperature of the known density.", "t_1", required=False),
            positive(
                "critical_volume", "Critical or characteristic volume, for COSTALD.", "cm**3/mol", "V_c", required=False
            ),
            Param("acentric_factor", "Acentric factor.", symbol="ω", hard_min=-0.5, hard_max=1.5, required=False),
        ),
        outputs=(
            Output("density", "Density after Rackett.", "kg/m**3", "ρ_L"),
            Output("molar_volume", "Molar volume after Rackett.", "cm**3/mol", "V_L"),
            Output("used_rackett_constant", "Rackett constant used.", "1", "Z_u"),
            Output("expansion", "Thermal expansion coefficient of the volume.", "1/K", "β"),
            Output("density_costald", "Density after COSTALD.", "kg/m**3", "ρ_C"),
        ),
        formulas=(
            "V_L = R·T_c/P_c·Z_R^[1 + (1 − T/T_c)^(2/7)]",
            "ρ_L = M/V_L",
            "from a known density: Z_R = [M·P_c/(R·T_c·ρ_1)]^(1/[1 + (1 − T_1/T_c)^(2/7)])",
            "β = −(2/7)·(1 − T/T_c)^(−5/7)·ln Z_R/T_c",
            "ρ_C = M/(V_c·V_0·[1 − ω·V_1]), θ = 1 − T_r",
            "V_0 = 1 − 1.52816·θ^(1/3) + 1.43907·θ^(2/3) − 0.81446·θ + 0.190454·θ^(4/3)",
            "V_1 = (−0.296123 + 0.386914·T_r − 0.0427258·T_r^2 − 0.0480645·T_r^3)/(T_r − 1.00001)",
        ),
        assumptions=(
            "Saturated liquid; the effect of a higher pressure is left out.",
            "A constant fitted to one known density holds over the whole range.",
        ),
        limitations=(
            (
                "With the critical compressibility factor the error can reach some 10 %, with one known density "
                "mostly 1 to 2 %."
            ),
            "COSTALD is meant for reduced temperatures of 0.25 to 0.95.",
            "Water and other liquids with strong hydrogen bonds follow the equations poorly.",
        ),
        sources=(
            RACKETT,
            COSTALD,
        ),
        related=(
            "mechanical/X-1101",
            "mechanical/X-1003",
            "mechanical/X-1301",
        ),
        formula=_formula,
    )
)
