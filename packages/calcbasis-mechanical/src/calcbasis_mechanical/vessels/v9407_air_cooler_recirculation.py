"""mechanical/V-9407 — air cooler winterization: hot-air recirculation fraction and minimum tube wall temperature."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9407"

BASIS = Source(
    title="Air mixing balance and series thermal resistances (heat transfer theory); API Standard 661, annex on "
    "winterization of air-cooled heat exchangers",
    license_status="public_domain_theory",
    note="Mixing a fraction x of the warm exhaust with cold ambient air gives the bundle inlet temperature "
    "T_mix = (1 - x)·T_amb + x·T_out with equal specific heats; with a fixed air temperature rise through the "
    "bundle, x = (T_mix - T_amb)/(T_mix + ΔT_air - T_amb). The tube wall at the cold end sits between the process "
    "and the air temperatures in proportion to the resistances on each side, referred to the same area. API 661 "
    "describes the recirculation systems and asks for the wall to stay above the critical process temperature "
    "(pour point, freezing point, hydrate or dew point) by a margin; the standard was not read and its margins "
    "are not quoted, so the margin is reported for the user to judge.",
)


def _formula(v, ctx):
    ambient, mixed, rise = v["ambient_temperature"], v["inlet_air_temperature"], v["air_temperature_rise"]
    if mixed < ambient - 1.0e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bundle inlet air cannot be colder than the ambient air.",
            hint="Set inlet_air_temperature at or above ambient_temperature.",
        )
    exhaust = mixed + rise
    fraction = (mixed - ambient) / (exhaust - ambient)
    out = {"recirculation_fraction": fraction, "exhaust_temperature": exhaust, "fresh_air_fraction": 1.0 - fraction}
    thermal = (v["process_temperature"], v["inside_coefficient"], v["air_coefficient"])
    given = [x is not None for x in thermal]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the wall temperature needs the process temperature and both film coefficients.",
            hint="Give all three, or leave all three out.",
        )
    if all(given):
        process, inside, air = thermal
        r_inside = (1.0 / inside + v["inside_fouling"]) * v["area_ratio"]
        r_air = 1.0 / air
        wall = mixed + (process - mixed) * r_air / (r_air + r_inside)
        wall_no_recirculation = ambient + (process - ambient) * r_air / (r_air + r_inside)
        out["wall_temperature"] = wall
        out["wall_temperature_without_recirculation"] = wall_no_recirculation
        critical = v["critical_temperature"]
        if critical is not None:
            out["wall_margin"] = wall - critical
            if wall < critical - 1.0e-9:
                ctx.warn(
                    "wall_below_critical_temperature",
                    f"The tube wall at the cold end is at {wall:.1f} °C, below the critical {critical:.1f} °C.",
                )
    return out


def _temperature(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, required=required)


def _coefficient(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="W/(m**2*K)", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Air cooler hot-air recirculation and minimum tube wall temperature",
        version="1.0.0",
        summary=(
            "Fraction of exhaust air to recirculate so that an air cooler bundle sees a chosen inlet air "
            "temperature in winter, and the tube wall temperature at the cold end compared with the pour, "
            "freezing or hydrate temperature of the process fluid."
        ),
        keywords=(
            "air cooler winterization",
            "hot air recirculation",
            "minimum tube wall temperature",
            "pour point",
            "freeze protection",
            "空冷器防冻",
            "热风再循环",
            "最低管壁温度",
        ),
        inputs=(
            _temperature("ambient_temperature", "Minimum design ambient air temperature.", "T_amb"),
            _temperature("inlet_air_temperature", "Air temperature wanted at the bundle inlet.", "T_mix"),
            Param(
                "air_temperature_rise",
                "Air temperature rise through the bundle at the winter air flow.",
                unit="delta_degC",
                symbol="ΔT_air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _temperature("process_temperature", "Process temperature at the cold end (optional).", "T_p", False),
            _coefficient("inside_coefficient", "Tube-side film coefficient at the cold end (optional).", "h_i"),
            _coefficient(
                "air_coefficient",
                "Air-side coefficient referred to the bare tube outside area, fins included (optional).",
                "h_a",
            ),
            Param(
                "inside_fouling",
                "Tube-side fouling resistance.",
                unit="m**2*K/W",
                symbol="r_fi",
                default=0.0,
                default_reason="clean tube, which gives the coldest wall on the air side of the deposit",
                hard_min=0.0,
            ),
            Param(
                "area_ratio",
                "Bare tube outside area over inside area, d_o/d_i.",
                unit="1",
                symbol="A_o/A_i",
                default=1.0,
                default_reason="thin tube; enter d_o/d_i for a closer value",
                hard_min=1.0,
                hard_max=2.0,
            ),
            _temperature(
                "critical_temperature",
                "Pour point, freezing point, hydrate or dew point of the process fluid (optional).",
                "T_cr",
                False,
            ),
        ),
        outputs=(
            Output("recirculation_fraction", "Fraction of the bundle air that is recirculated exhaust.", "1", "x"),
            Output("wall_temperature", "Tube wall temperature at the cold end.", "degC", "T_w"),
            Output("wall_margin", "Wall temperature above the critical temperature.", "delta_degC", "ΔT_m"),
            Output("exhaust_temperature", "Air temperature leaving the bundle.", "degC", "T_out"),
            Output("fresh_air_fraction", "Fraction of fresh ambient air.", "1", "1-x"),
            Output(
                "wall_temperature_without_recirculation",
                "Wall temperature with ambient air on the bundle.",
                "degC",
                "T_w0",
            ),
        ),
        formulas=(
            "T_out = T_mix + ΔT_air",
            "x = (T_mix - T_amb)/(T_out - T_amb)",
            "T_w = T_mix + (T_p - T_mix)·(1/h_a)/(1/h_a + (1/h_i + r_fi)·A_o/A_i)",
        ),
        assumptions=(
            "Recirculated and fresh air mix completely and have the same specific heat.",
            "The air flow through the bundle, and so its temperature rise, stays the same with recirculation.",
            "The tube wall resistance is neglected; the wall temperature is that of the tube metal.",
        ),
        limitations=(
            "The coldest wall is at the process outlet in the bottom row facing the incoming air; uneven air "
            "distribution and low-flow start-up make it colder still.",
            "Louvre, fan pitch and steam coil sizing are not covered.",
        ),
        sources=(BASIS,),
        related=("mechanical/V-9401", "mechanical/V-9012", "mechanical/V-9406"),
        formula=_formula,
    )
)
