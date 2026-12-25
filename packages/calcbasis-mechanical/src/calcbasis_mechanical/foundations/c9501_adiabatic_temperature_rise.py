"""mechanical/C-9501 — Heat of cement and temperature rise of mass concrete (GB 50496)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50496, positive
from ._mass import AGE, FLY_ASH, SCOPE, SLAG, between, check_shares

CALC_ID = "mechanical/C-9501"
_SHARES = (0.0, 10.0, 20.0, 30.0, 40.0, 50.0)
_ASH = (1.0, 0.96, 0.95, 0.93, 0.82, 0.75)
_SLAG = (1.0, 1.0, 0.93, 0.92, 0.84, 0.79)
_PLACING = (10.0, 20.0, 30.0)
_A = (0.0023, 0.0024, 0.0026)
_B = (0.045, 0.5159, 0.9871)
_CEMENT = {"P.I": 1.0, "P.II": 0.98, "P.O": 0.88, "P.S.A": 0.65, "P.S.B": 0.40, "P.P": 0.70, "P.F": 0.70, "P.C": 0.65}


def _formula(v, ctx):
    days = (v["heat_3_days"], v["heat_7_days"])
    if (v["total_heat"] is None) == (days == (None, None)):
        raise CalcError(
            "missing_input" if v["total_heat"] is None else "invalid_value",
            f"{CALC_ID}: give total_heat, or heat_3_days with heat_7_days.",
            hint="Not both.",
        )
    if v["total_heat"] is not None:
        cement_heat = v["total_heat"]
    else:
        if None in days:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the total heat needs the heat after 3 and after 7 days.",
                hint="Give both.",
            )
        rest = 7.0 / days[1] - 3.0 / days[0]
        if days[1] <= days[0] or rest <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the heat after 7 days does not fit that after 3 days.",
                hint="It must be larger, but less than 7/3 of the heat after 3 days.",
            )
        cement_heat = 4.0 / rest
    ash, slag, binder = v["fly_ash"], v["slag"], v["binder"]
    check_shares(ash, slag, CALC_ID)
    factor = between(ash, _SHARES, _ASH) + between(slag, _SHARES, _SLAG) - 1.0
    heat = factor * cement_heat
    cement = v["cement"] if v["cement"] is not None else binder * (1.0 - (ash + slag) / 100.0)
    if cement > binder * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there is more cement than binder.",
            hint="binder counts cement, fly ash and slag together.",
        )
    placing = v["placing_temperature"]
    if not 10.0 <= placing <= 30.0:
        ctx.warn(
            "placing_temperature",
            "The table for the speed of the heat runs from 10 °C to 30 °C. The value at its end is used.",
        )
    portland = _CEMENT[v["cement_type"]] * cement
    speed_plain = between(placing, _PLACING, _A) * portland + between(placing, _PLACING, _B)
    speed = factor * speed_plain
    full = binder * heat / (v["specific_heat"] * v["density"])
    rise = full * (1.0 - math.exp(-speed * v["age"]))
    if full > 50.0:
        ctx.warn(
            "large_rise",
            f"The full rise is {full:.3g} K. The standard recommends at most 50 K for the real rise in the concrete (3.0.4). A thick block comes close to the full rise.",
        )
    return {
        "temperature_rise": rise,
        "full_rise": full,
        "concrete_temperature": placing + rise,
        "binder_heat": heat,
        "cement_heat": cement_heat,
        "addition_factor": factor,
        "heat_speed": speed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat of cement and temperature rise of mass concrete (GB 50496)",
        version="1.0.0",
        summary="Heat of hydration of the binder and the temperature rise of concrete that loses no heat, from the mix, the additions and the placing temperature, to GB 50496-2018, Appendix B.1.",
        keywords=(
            "thick concrete slab inside temperature",
            "how hot concrete gets",
            "混凝土内部温度",
            "mass concrete",
            "heat of hydration",
            "adiabatic temperature rise",
            "cement heat",
            "fly ash",
            "slag",
            "thermal cracking",
            "大体积混凝土",
            "水化热",
            "绝热温升",
            "胶凝材料",
            "粉煤灰掺量",
            "矿渣粉",
            "入模温度",
            "GB 50496",
        ),
        inputs=(
            positive(
                "binder",
                "Mass of all binder, cement with fly ash and slag, in a cubic metre of concrete.",
                "kg/m**3",
                "W",
            ),
            positive(
                "cement",
                "Mass of cement in a cubic metre. Left out, it is the binder less fly ash and slag.",
                "kg/m**3",
                "W_c",
                False,
            ),
            Param(
                "cement_type",
                "Kind of cement to GB 175.",
                kind="choice",
                choices=("P.I", "P.II", "P.O", "P.S.A", "P.S.B", "P.P", "P.F", "P.C"),
                default="P.O",
                default_reason="ordinary Portland cement is the most common",
            ),
            positive("total_heat", "Total heat of the cement.", "kJ/kg", "Q_0", False),
            positive("heat_3_days", "Heat of the cement after 3 days, to work out the total.", "kJ/kg", "Q_3", False),
            positive("heat_7_days", "Heat of the cement after 7 days, to work out the total.", "kJ/kg", "Q_7", False),
            FLY_ASH,
            SLAG,
            AGE,
            Param("placing_temperature", "Temperature of the concrete when it is placed.", unit="degC", symbol="T_0"),
            Param(
                "specific_heat",
                "Specific heat of the concrete, 0.92 to 1.00.",
                unit="kJ/(kg*K)",
                symbol="C",
                default=0.92,
                default_reason="the lower value of the standard gives the higher temperature",
                hard_min=0.8,
                hard_max=1.2,
            ),
            Param(
                "density",
                "Density of the concrete, 2400 to 2500.",
                unit="kg/m**3",
                symbol="ρ",
                default=2400.0,
                default_reason="the lower value of the standard gives the higher temperature",
                hard_min=2000.0,
                hard_max=2700.0,
            ),
        ),
        outputs=(
            Output(
                "temperature_rise",
                "Rise of the temperature at this age, without any loss of heat.",
                "delta_degC",
                "T_t",
            ),
            Output("full_rise", "Rise after a long time.", "delta_degC", "T_max"),
            Output("concrete_temperature", "Placing temperature and rise together.", "degC", "T_c"),
            Output("binder_heat", "Heat of a kilogram of binder.", "kJ/kg", "Q"),
            Output("cement_heat", "Total heat of a kilogram of cement.", "kJ/kg", "Q_c"),
            Output("addition_factor", "Factor for fly ash and slag.", "1", "k"),
            Output("heat_speed", "Factor in the exponent, the speed of the heat.", "1/day", "m"),
        ),
        formulas=(
            "Q_c = Q_0 or 4/(7/Q_7 − 3/Q_3)",
            "k = k_1 + k_2 − 1, Q = k·Q_c",
            "m_0 = A_0·λ·W_c + B_0, m = k·m_0",
            "T_max = W·Q/(C·ρ)",
            "T_t = T_max·(1 − e^(−m·t))",
            "T_c = T_0 + T_t",
        ),
        assumptions=(
            "k_1 for fly ash and k_2 for slag come from Table B.1.3, A_0 and B_0 for the placing temperature from Table B.1.5-1, λ for the cement from Table B.1.5-2.",
            "The tables are read in a straight line between their columns.",
            "No heat leaves the concrete.",
        ),
        limitations=(
            SCOPE,
            "Tests of the real binder and concrete come first (B.1.2, B.1.4).",
            "A real block loses heat at its surfaces, so its core stays below this temperature. The thinner the block, the larger the gap.",
            "Water reducers and retarders change the speed of the heat. The formula does not know them.",
        ),
        sources=(gb50496("3.0.4, B.1", "Heat of the cement and binder, adiabatic temperature rise, limit of 50 K."),),
        related=(
            "mechanical/C-9502",
            "mechanical/C-9504",
            "mechanical/C-9506",
        ),
        formula=_formula,
    )
)
