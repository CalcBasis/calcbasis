"""mechanical/Z-8001 — air flow, loading ratio and pipe size of a pneumatic conveying line."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import LINE_GAS, gas_density

CALC_ID = "mechanical/Z-8001"


def _formula(v, ctx):
    names = ("pipe_diameter", "loading", "air_speed")
    given = [n for n in names if v[n] is not None]
    if len(given) != 2:
        code = "missing_input" if len(given) < 2 else "invalid_value"
        raise CalcError(code, f"{CALC_ID}: give two of {', '.join(names)}.", hint="The third follows from them.")
    density = gas_density(v["pressure"], v["temperature"])
    solids = v["solids_flow"] / 3.6
    bore, loading, speed = v["pipe_diameter"], v["loading"], v["air_speed"]
    if loading is None:
        air = density * speed * math.pi / 4.0 * (bore / 1000.0) ** 2
        loading = solids / air
    else:
        air = solids / loading
        if bore is None:
            bore = 1000.0 * math.sqrt(4.0 * air / (math.pi * density * speed))
        else:
            speed = air / (density * math.pi / 4.0 * (bore / 1000.0) ** 2)
    out = {
        "air_mass_flow": 3600.0 * air,
        "free_air_flow": 60.0 * air / gas_density(v["ambient_pressure"], v["ambient_temperature"]),
        "pipe_flow": 60.0 * air / density,
        "loading_ratio": loading,
        "inlet_speed": speed,
        "pipe_bore": bore,
        "air_density": density,
    }
    if v["end_pressure"] is not None:
        if v["end_pressure"] > v["pressure"]:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: pressure must fall along the line.", hint="Give absolute pressures."
            )
        out["end_speed"] = speed * v["pressure"] / v["end_pressure"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air flow, loading ratio and pipe size of a pneumatic conveying line",
        version="1.0.0",
        summary="Air flow, loading ratio, air speed and pipe bore of a pneumatic conveying line at the pressure in the pipe, the free air to be drawn in, and the air speed at the end of the line.",
        keywords=(
            "pneumatic conveying",
            "solids loading ratio",
            "phase density",
            "pickup velocity",
            "free air delivered",
            "气力输送",
            "固气比",
            "料气比",
            "输送风量",
            "输送管径",
        ),
        inputs=(
            Param(
                "solids_flow",
                "Mass flow of the material.",
                unit="t/h",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pipe_diameter",
                "Inner diameter of the pipe. Give two of diameter, loading and air speed.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loading",
                "Mass flow of material over mass flow of air.",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_speed",
                "Speed of the air where the material enters, as if the pipe were empty.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure",
                "Absolute pressure in the pipe where the material enters.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Temperature of the air in the pipe.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="usual room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "end_pressure",
                "Absolute pressure at the end of the line.",
                unit="kPa",
                symbol="p_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ambient_pressure",
                "Air pressure outside, absolute.",
                unit="kPa",
                symbol="p_a",
                required=False,
                default=101.325,
                default_reason="standard atmosphere at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ambient_temperature",
                "Temperature of the outside air.",
                unit="degC",
                symbol="T_a",
                required=False,
                default=20.0,
                default_reason="usual room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("air_mass_flow", "Mass flow of the air.", "kg/h", "Q_g"),
            Output("free_air_flow", "Air flow at outside pressure and temperature.", "m**3/min", "V_a"),
            Output("pipe_flow", "Air flow at the pressure in the pipe.", "m**3/min", "V_1"),
            Output("loading_ratio", "Mass flow of material over that of air.", "1", "μ_1"),
            Output("inlet_speed", "Air speed where the material enters.", "m/s", "v_1"),
            Output("pipe_bore", "Inner diameter of the pipe.", "mm", "D_1"),
            Output("air_density", "Density of the air at the inlet.", "kg/m**3", "ρ_g", intermediate=True),
            Output("end_speed", "Air speed at the end of the line, same bore.", "m/s", "v_2"),
        ),
        formulas=(
            "μ = Q_s/Q_g, ρ_g = p_1/(R·T)",
            "Q_g = ρ_g·v·π·D²/4",
            "v_2 = v_1·p_1/p_2, V_a = Q_g·R·T_a/p_a",
        ),
        assumptions=(
            "The air is dry, behaves as an ideal gas and keeps its temperature along the line.",
            "The space taken by the material is neglected.",
        ),
        limitations=(
            "This gives the speed, not whether it is enough: compare the inlet speed with the saltation speed or with tests.",
            "Air that leaks through a rotary valve comes on top.",
        ),
        sources=(LINE_GAS,),
        related=(
            "mechanical/Z-8004",
            "mechanical/Z-8102",
            "mechanical/Z-8108",
            "mechanical/F-9001",
        ),
        formula=_formula,
    )
)
