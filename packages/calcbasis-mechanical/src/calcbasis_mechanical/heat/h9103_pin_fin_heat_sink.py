"""mechanical/H-9103 — pin fin heat sink with a fan."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive, scope_error, temperature
from ._convection import US_ATMOSPHERE, air, need_range

CALC_ID = "mechanical/H-9103"


PINS = Source(
    title="Pitch and aspect ratio effects on single-phase heat transfer through microscale pin fin heat sinks",
    publisher="E. Rasouli, C. Naderi and V. Narayanan, University of California, Davis",
    year=2018,
    license_status="method_cited",
    section="Equations 1 and 4 to 7, table 3",
    url="https://www.osti.gov/biblio/1538345",
    note=(
        "Read for the equations of Short and of Zukauskas for staggered round pins with their ranges, and for "
        "the velocity, the area and the efficiency that go with them."
    ),
)


def _formula(v, ctx):
    d, height = v["pin_diameter"] / 1000.0, v["pin_height"] / 1000.0
    across, along = v["cross_pitch"] / 1000.0, v["flow_pitch"] / 1000.0
    count = v["pins_across"] * v["rows"]
    need_range(CALC_ID, "the air temperature in °C", v["air_temperature"], -50.0, 200.0)
    need_range(CALC_ID, "the pressure in kPa", v["pressure"], 20.0, 500.0)
    gap = min(across - d, 2.0 * (math.hypot(along, across / 2.0) - d))
    if gap <= 0.0 or 2.0 * along <= d:
        raise scope_error(CALC_ID, "the pins touch or overlap.", "Raise the pitches.")
    inlet, pressure = v["air_temperature"] + 273.15, v["pressure"] * 1000.0
    first = air(inlet, pressure)
    stream = first["density"] * v["air_flow"] / 3600.0 * first["specific_heat"]
    warming = v["heat"] / stream
    if warming > 200.0:
        raise scope_error(CALC_ID, f"the air would warm up by {warming:.4g} K.", "Raise the air flow.")
    gas = air(inlet + warming / 2.0, pressure)
    velocity = v["air_flow"] / 3600.0 / (v["pins_across"] * height * gap) * first["density"] / gas["density"]
    if velocity > 60.0:
        raise scope_error(CALC_ID, f"{velocity:.4g} m/s between the pins is above 60 m/s.", "Check flow and pins.")
    re, pr = velocity * d / gas["kinematic"], gas["prandtl"]
    slim, wide, deep = height / d, across / d, along / d
    fits = 1.9 <= slim <= 7.2 and 2.0 <= wide <= 6.4 and 1.8 <= deep <= 3.2
    short = v["method"] == "short" or (v["method"] == "auto" and fits)
    if short:
        if not fits:
            ctx.warn("outside_short", "Short covers H/D 1.9 to 7.2, S_T/D 2 to 6.4 and S_L/D 1.8 to 3.2.")
        if re <= 1000.0:
            nu = 0.76 * slim**-0.11 * deep**0.16 * wide**0.2 * re**0.33 * pr ** (1.0 / 3.0)
        else:
            nu = 0.419 * slim**-0.3 * deep**0.077 * wide**0.2 * re**0.45 * pr ** (1.0 / 3.0)
    else:
        need_range(CALC_ID, "the Reynolds number", re, 10.0, 200000.0)
        if re <= 100.0:
            nu = 0.9 * re**0.4 * pr**0.36
        elif re <= 1000.0:
            nu = 0.51 * re**0.5 * pr**0.36
        else:
            if across >= 2.0 * along:
                raise scope_error(CALC_ID, "S_T/S_L has to be below 2 for Re above 1000.", "Change the pitches.")
            nu = 0.35 * (across / along) ** 0.2 * re**0.6 * pr**0.36
    h = nu * gas["conductivity"] / d
    m = math.sqrt(4.0 * h / (v["conductivity"] * d)) * height
    eta = math.tanh(m) / m
    pins = count * math.pi * d * height
    carried = h * (eta * pins + count * (across * along - math.pi / 4.0 * d**2))
    resistance = 1.0 / (stream * -math.expm1(-carried / stream))
    base = v["air_temperature"] + v["heat"] * resistance
    if base > 150.0:
        ctx.warn("hot_base", "The base is above 150 °C: more air or more pins are needed.")
    return {
        "resistance": resistance,
        "base": base,
        "air_outlet": v["air_temperature"] + warming,
        "coefficient": h,
        "fin_efficiency": eta,
        "velocity": velocity,
        "reynolds": re,
        "nusselt": nu,
        "pin_area": pins,
        "method_used": 1.0 if short else 2.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pin fin heat sink with a fan: resistance and temperature",
        version="1.0.0",
        summary=(
            "Thermal resistance and base temperature of a heat sink with staggered round pins through which a fan "
            "blows a known flow of air, by the equation of Short for short pins or that of Zukauskas for banks of "
            "tubes."
        ),
        keywords=(
            "pin fin heat sink",
            "staggered pin fins",
            "pin fin array heat transfer",
            "round pin heat sink forced air",
            "pin fin correlation",
            "针肋散热器",
            "针状散热器",
            "圆柱针肋 换热",
            "柱形翅片 散热器",
            "叉排针肋",
            "针翅 风冷",
        ),
        inputs=(
            positive("pin_diameter", "Diameter of the pins.", "mm", "D"),
            positive("pin_height", "Height of the pins.", "mm", "H"),
            positive("cross_pitch", "Pitch of the pins across the flow.", "mm", "S_T"),
            positive("flow_pitch", "Pitch of the rows along the flow.", "mm", "S_L"),
            Param(
                "pins_across",
                "Pins in one row across the flow.",
                unit="1",
                symbol="n_T",
                hard_min=1,
                hard_max=1000,
                whole=True,
            ),
            Param(
                "rows",
                "Rows along the flow, each shifted by half a pitch.",
                unit="1",
                symbol="n_L",
                hard_min=2,
                hard_max=1000,
                whole=True,
            ),
            positive("conductivity", "Conductivity of the pins.", "W/(m*K)", "k"),
            positive("air_flow", "Air that passes between the pins, at the inlet.", "m**3/h", "V"),
            positive("heat", "Heat to give off.", "W", "P"),
            temperature("air_temperature", "Temperature of the air at the inlet.", "t_a"),
            Param(
                "method",
                "auto: Short within its range, else Zukauskas; or one of them by name.",
                kind="choice",
                choices=("auto", "short", "zukauskas"),
                required=False,
                default="auto",
                default_reason="Short was measured on short pins between walls",
            ),
            positive(
                "pressure",
                "Air pressure.",
                "kPa",
                "p",
                required=False,
                default=101.325,
                default_reason="standard atmosphere at sea level",
            ),
        ),
        outputs=(
            Output("resistance", "Thermal resistance from the base to the air at the inlet.", "K/W", "R"),
            Output("base", "Temperature of the base.", "degC", "t_s"),
            Output("air_outlet", "Mean temperature of the air at the outlet.", "degC", "t_o"),
            Output("coefficient", "Mean coefficient of the pins.", "W/(m**2*K)", "h"),
            Output("fin_efficiency", "Efficiency of the pins.", "1", "η"),
            Output("velocity", "Velocity in the narrowest section.", "m/s", "v"),
            Output("reynolds", "Reynolds number with the pin diameter and that velocity.", "1", "Re"),
            Output("nusselt", "Nusselt number.", "1", "Nu"),
            Output("pin_area", "Surface of all pins.", "m**2", "A_p"),
            Output("method_used", "1 for Short, 2 for Zukauskas.", "1", "i_c"),
        ),
        formulas=(
            "A_min = n_T·H·min{S_T − D, 2·[√(S_L² + S_T²/4) − D]}, v = V/A_min, Re = v·D/ν",
            "Short, Re ≤ 1000: Nu = 0.76·(H/D)^(−0.11)·(S_L/D)^0.16·(S_T/D)^0.2·Re^0.33·Pr^(1/3)",
            "Short, Re > 1000: Nu = 0.419·(H/D)^(−0.3)·(S_L/D)^0.077·(S_T/D)^0.2·Re^0.45·Pr^(1/3)",
            (
                "Zukauskas: Nu = 0.9·Re^0.4·Pr^0.36 (10 to 100), 0.51·Re^0.5·Pr^0.36 (100 to 1000), "
                "0.35·(S_T/S_L)^0.2·Re^0.6·Pr^0.36 (1000 to 200000, S_T/S_L < 2)"
            ),
            "η = tanh(m·H)/(m·H), m = √[4·h/(k·D)]",
            "G = h·[η·n·π·D·H + n·(S_T·S_L − π·D²/4)], n = n_T·n_L",
            "R = 1/{W·[1 − exp(−G/W)]}, W = ρ·V·c, t_s = t_a + P·R",
        ),
        assumptions=(
            "The base has one temperature; a shroud keeps all the air between the pins.",
            "The base between the pins has the coefficient of the pins, and the tips give off no heat.",
            "The width of the channel is n_T·S_T; the properties of the air belong to its mean temperature.",
        ),
        limitations=(
            "The pressure loss is not given: no source with a usable equation was read.",
            "Air that passes beside or above the pins does not cool: enter only the part between them.",
            ("The equations were fitted to pins of a few millimetres with air and water; they scatter by some 20 %."),
            "The bank of tubes has long tubes; for pins shorter than two diameters the walls lower the value.",
        ),
        sources=(
            PINS,
            US_ATMOSPHERE,
        ),
        related=(
            "mechanical/H-9102",
            "mechanical/H-9101",
            "mechanical/H-2103",
        ),
        formula=_formula,
    )
)
