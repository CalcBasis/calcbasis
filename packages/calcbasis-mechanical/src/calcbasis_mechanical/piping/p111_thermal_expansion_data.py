"""mechanical/P-111 — thermal expansion of piping materials between two temperatures, from tabulated data."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-111"

ASHRAE_TABLE = Source(
    title="Linear thermal expansion of pipe in inches per 100 ft from 0 °F for carbon steel, type 304 stainless "
    "steel and copper, attributed to the ASHRAE Handbook, Fundamentals (2019), as reproduced by Engineers Edge, "
    "'Thermal Expansion of Metal Pipe'",
    license_status="method_cited",
    note="Used from 0 to 1000 °F. Two separate readings of the page agreed. The handbook itself was not read. "
    "The page prints 4.87 for copper at 400 °F, which does not fit its neighbours; 4.67 is used, in line with "
    "the 4.666 of the second source. Differences from 70 °F reproduce the carbon steel expansion figures "
    "commonly quoted from the ASME B31 codes (0.99, 1.82, 2.70, 3.62, 4.60 in/100 ft at 200 to 600 °F).",
    url="https://www.engineersedge.com/heat_transfer/thermal_expansion_of_metal_pipe_15701.htm",
)
TOOLBOX_TABLE = Source(
    title="The Engineering ToolBox, 'Piping Materials - Temperature Heat Expansion and Cooling Contraction': "
    "expansion in inches per 100 ft from 0 °F for carbon steel, 18Cr-8Ni stainless steel, copper and aluminium",
    license_status="method_cited",
    note="Used below 0 °F for steel, stainless steel and copper and for the whole aluminium column (to 500 °F). "
    "The page names no primary source. Where the two sources overlap for carbon steel they agree within 0.01 "
    "in/100 ft.",
    url="https://www.engineeringtoolbox.com/thermal-expansion-steam-pipes-d_358.html",
)

# material -> ((temperature °F, expansion from 0 °F in inches per 100 ft), ...)
EXPANSION_IN_PER_100FT = {
    "carbon_steel": (
        (-200, -1.282), (-100, -0.698), (0, 0.0), (70, 0.53), (100, 0.76), (200, 1.52), (300, 2.35), (400, 3.23),
        (500, 4.15), (600, 5.13), (700, 6.16), (800, 7.23), (900, 8.34), (1000, 9.42),
    ),
    "austenitic_stainless_steel": (
        (-200, -2.030), (-100, -1.100), (0, 0.0), (70, 0.78), (100, 1.12), (200, 2.24), (300, 3.40), (400, 4.59),
        (500, 5.80), (600, 7.03), (700, 8.29), (800, 9.59), (900, 10.91), (1000, 12.27),
    ),
    "copper": (
        (-200, -1.955), (-100, -1.040), (0, 0.0), (70, 0.79), (100, 1.13), (200, 2.30), (300, 3.46), (400, 4.67),
        (500, 5.91), (600, 7.18), (700, 8.47), (800, 9.79), (900, 11.16), (1000, 12.54),
    ),
    "aluminium": (
        (-200, -2.69), (-100, -1.40), (0, 0.0), (100, 1.53), (200, 3.08), (300, 4.74), (400, 6.47), (500, 8.25),
    ),
}  # fmt: skip

IN_PER_100FT_TO_MM_PER_M = 25.4 / 30.48


def expansion_from_zero(material: str, temp_c: float, calc_id: str) -> float:
    """Expansion from 0 °F in mm/m at a temperature in °C."""
    points = EXPANSION_IN_PER_100FT[material]
    temp_f = temp_c * 1.8 + 32.0
    low, high = points[0][0], points[-1][0]
    if not low - 1.0 <= temp_f <= high + 1.0:  # ends are whole °F; accept them quoted as rounded °C
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: {temp_c:g} °C is outside the tabulated range for "
            f"{material}, {(low - 32) / 1.8:.0f} to {(high - 32) / 1.8:.0f} °C. No result is returned.",
            hint="Use the governing code table or the material maker's data for this temperature.",
        )
    temp_f = min(max(temp_f, low), high)
    for (t0, e0), (t1, e1) in zip(points, points[1:], strict=False):
        if temp_f <= t1:
            return (e0 + (e1 - e0) * (temp_f - t0) / (t1 - t0)) * IN_PER_100FT_TO_MM_PER_M
    return points[-1][1] * IN_PER_100FT_TO_MM_PER_M


def _formula(v, ctx):
    t1, t2 = v["installation_temperature"], v["operating_temperature"]
    unit = expansion_from_zero(v["material"], t2, CALC_ID) - expansion_from_zero(v["material"], t1, CALC_ID)
    out = {"unit_expansion": unit, "temperature_change": t2 - t1}
    if t2 != t1:
        out["mean_expansion_coefficient"] = unit * 1e-3 / (t2 - t1)
    if v["length"] is not None:
        out["expansion"] = unit * v["length"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal expansion data for piping materials",
        version="1.1.0",
        summary=(
            "Expansion per metre of carbon steel, austenitic stainless steel, copper and aluminium pipe between "
            "an installation and an operating temperature, from tabulated total expansion data, with the mean "
            "expansion coefficient over that range and the change of length of a given run."
        ),
        keywords=(
            "thermal expansion table",
            "expansion per 100 ft",
            "mean coefficient of thermal expansion",
            "pipe expansion carbon steel stainless",
            "线膨胀系数",
            "管道热膨胀量表",
            "平均线膨胀系数",
        ),
        inputs=(
            Param(
                "material",
                "Pipe material: carbon steel (also carbon-molybdenum steel), austenitic stainless steel (18Cr-8Ni, "
                "type 304), copper or aluminium.",
                kind="choice",
                choices=tuple(EXPANSION_IN_PER_100FT),
            ),
            Param(
                "operating_temperature",
                "Metal temperature in operation (or the coldest temperature, for contraction).",
                unit="degC",
                symbol="T_op",
                hard_min=-273.15,
            ),
            Param(
                "installation_temperature",
                "Metal temperature when the line was installed and closed.",
                unit="degC",
                symbol="T_inst",
                default=20.0,
                default_reason="a common installation temperature; piping code expansion tables are referred to "
                "21 °C (70 °F)",
                hard_min=-273.15,
            ),
            Param(
                "length",
                "Length of the pipe run, to get its change of length. Optional.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output(
                "unit_expansion", "Expansion per metre between the two temperatures; negative for cooling.", "mm/m", "e"
            ),
            Output("mean_expansion_coefficient", "Mean linear expansion coefficient over the range.", "1/K", "α"),
            Output("expansion", "Change of length of the given run.", "mm", "ΔL"),
            Output(
                "temperature_change", "Operating minus installation temperature.", "delta_degC", "ΔT", intermediate=True
            ),
        ),
        formulas=(
            "e = e₀(T_op) − e₀(T_inst), with e₀ the tabulated expansion from −18 °C (0 °F), interpolated linearly",
            "α = e/(T_op − T_inst)",
            "ΔL = e·L",
        ),
        assumptions=(
            "Typical values for the material group; individual grades differ by a few percent.",
            "Linear interpolation between tabulated points, which are up to 100 °F (56 K) apart.",
        ),
        limitations=(
            "Tabulated range: −129 to 538 °C for carbon steel, stainless steel and copper, −129 to 260 °C for "
            "aluminium. No extrapolation.",
            "The data come from public reproductions of handbook tables, not from the code that governs a "
            "particular job; check against that code for final design.",
            "Low-alloy, chromium and nickel steels, duplex stainless steel and plastics are not included.",
        ),
        sources=(ASHRAE_TABLE, TOOLBOX_TABLE),
        related=("mechanical/P-601", "mechanical/P-110", "mechanical/P-613", "mechanical/P-614"),
        formula=_formula,
    )
)
