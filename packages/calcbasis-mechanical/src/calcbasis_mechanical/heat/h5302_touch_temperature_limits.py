"""mechanical/H-5302 — permitted touch temperatures by material."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive, scope_error, temperature

CALC_ID = "mechanical/H-5302"


TOUCH = Source(
    title="A New Approach to Defining Human Touch Temperature Standards",
    publisher="E. Ungar and K. Stroud, NASA Johnson Space Center",
    year=2010,
    license_status="method_cited",
    section="Equation 4, tables 1 and 2",
    url="https://ntrs.nasa.gov/api/citations/20100020960/downloads/20100020960.pdf",
    note=(
        "Read for the constants of the straight lines for hot and cold objects, their basis and the bound on the line "
        "for 10 s."
    ),
)
HOT = {
    "1 s": (0.920, 69.97),
    "2 s": (0.641, 61.19),
    "3 s": (0.521, 57.42),
    "4 s": (0.451, 55.20),
    "5 s": (0.403, 53.70),
    "10 s": (0.475, 50.07),
    "30 s": (0.459, 46.61),
    "60 s": (0.446, 45.90),
    "unlimited": (0.422, 44.87),
}
COLD = {
    "1 s": (-0.880, -12.29),
    "2 s": (-0.831, -6.10),
    "3 s": (-0.802, -2.93),
    "4 s": (-0.781, -0.86),
    "5 s": (-0.765, 0.66),
    "10 s": (-0.712, 4.78),
    "30 s": (-0.620, 9.51),
    "60 s": (-0.525, 10.0),
    "unlimited": (-0.367, 10.0),
}


def _formula(v, ctx):
    inertia = v["conductivity"] * v["density"] * v["specific_heat"]
    y = 41840.0 / math.sqrt(inertia)  # 1 cal = 4.184 J
    if not 1.0 <= y <= 100.0:
        raise scope_error(
            CALC_ID,
            f"the factor {y:.4g} lies outside 1 to 100 cm²·K·√s/cal.",
            "The lines cover materials from metals to plastics and dense wood.",
        )
    time = v["contact_time"]
    a, b = HOT[time]
    hot = a * y + b
    if time == "10 s":
        hot = min(hot, HOT["5 s"][0] * y + HOT["5 s"][1])
    a, b = COLD[time]
    cold = a * y + b
    if y > 60.0:
        ctx.warn("extrapolated_cold", "The cold limit is extrapolated beyond the materials tested.")
    out = {"hot_limit": hot, "cold_limit": cold, "inertia_factor": y}
    touched = v["object_temperature"]
    if touched is not None:
        out["hot_reserve"], out["cold_reserve"] = hot - touched, touched - cold
        if not cold <= touched <= hot:
            ctx.warn("not_touchable", "The object is too hot or too cold to be touched for this time.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Touch temperature limits of hot and cold objects by material",
        version="1.0.0",
        summary=(
            "Highest and lowest temperature at which an object of a given material can be touched for 1 second up "
            "to any time without pain, by the limits NASA derived from tests on people."
        ),
        keywords=(
            "touch temperature limit",
            "maximum surface temperature handle",
            "cold touch temperature limit",
            "NASA touch temperature",
            "allowable surface temperature material",
            "允许触摸温度",
            "手柄表面温度限值",
            "防烫伤表面温度",
            "冷表面接触温度",
            "不同材料触摸温度",
        ),
        inputs=(
            Param(
                "contact_time",
                "Longest time of contact.",
                kind="choice",
                choices=("1 s", "2 s", "3 s", "4 s", "5 s", "10 s", "30 s", "60 s", "unlimited"),
            ),
            positive("conductivity", "Thermal conductivity of the touched material.", "W/(m*K)", "k"),
            positive("density", "Density of the material.", "kg/m**3", "ρ"),
            positive("specific_heat", "Specific heat of the material.", "J/(kg*K)", "c"),
            temperature("object_temperature", "Temperature of the object, to be checked.", "t_o", required=False),
        ),
        outputs=(
            Output("hot_limit", "Highest temperature of the object.", "degC", "t_max"),
            Output("cold_limit", "Lowest temperature of the object.", "degC", "t_min"),
            Output("inertia_factor", "Inverse root of the thermal inertia.", "cm**2*delta_degC*s**0.5/cal", "Y"),
            Output("hot_reserve", "Hot limit less the temperature of the object.", "delta_degC", "Δt_1"),
            Output("cold_reserve", "Temperature of the object less the cold limit.", "delta_degC", "Δt_2"),
        ),
        formulas=(
            "Y = 1/√(k·ρ·c) in cm²·K·√s/cal",
            "t_max = a·Y + b (hot), t_min = a·Y + b (cold)",
            "a, b for the time from tables 1 and 2 of the source",
            "hot, 10 s: not above the line for 5 s",
            "Δt_1 = t_max − t_o, Δt_2 = t_o − t_min",
        ),
        assumptions=(
            "The object is thick, bare and of one material; it is touched on purpose with hand or finger.",
            "Hot: pain begins at 44 °C below the skin. Cold: the skin falls to 10 °C.",
        ),
        limitations=(
            (
                "Most people feel no pain at these limits, but some do; they are not limits against burns and "
                "frostbite in accidents."
            ),
            (
                "Lines for cold objects rest on aluminium, stainless steel and nylon; materials that insulate better "
                "are extrapolated."
            ),
            "Where a safety standard or law sets a limit, that limit governs.",
        ),
        sources=(TOUCH,),
        related=(
            "mechanical/H-5301",
            "mechanical/P-803",
        ),
        formula=_formula,
    )
)
