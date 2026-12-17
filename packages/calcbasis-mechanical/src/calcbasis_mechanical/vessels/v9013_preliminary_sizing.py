"""mechanical/V-9013 — preliminary sizing of a tubular exchanger: area, number of tubes and tube length."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9013"

RATE = Source(
    title="Heat exchanger rate equation Q = U·A·ΔT_m and the surface of plain tubes (standard heat transfer "
    "theory; the first step of the design procedure in Kern, Process Heat Transfer, and in Coulson and "
    "Richardson's Chemical Engineering, volume 6, chapter 12)",
    license_status="public_domain",
    note="A = Q/(U·ΔT_m) with an assumed overall coefficient, and A = N_t·π·d_o·L for N_t plain tubes of "
    "outside diameter d_o and length L. The books were not read for this entry; the two equations are "
    "definitions.",
)


def _formula(v, ctx):
    area = v["heat_duty"] * 1e3 / (v["overall_coefficient"] * v["mean_temperature_difference"])
    per_metre = math.pi * v["tube_outside_diameter"] / 1e3
    length, count = v["tube_length"], v["tube_count"]
    if (length is None) == (count is None):
        raise CalcError(
            "invalid_value" if length is not None else "missing_input",
            f"{CALC_ID}: give either tube_length (to get the number of tubes) or tube_count (to get the "
            "length), not both and not neither.",
            hint="Leave out the one to be calculated.",
        )
    if length is not None:
        exact = area / (per_metre * length)
        count = float(math.ceil(exact - 1e-9))
    else:
        length = area / (per_metre * count)
    installed = count * per_metre * length
    ratio = length * 1e3 / v["tube_outside_diameter"]
    if length > 12.0:
        ctx.warn(
            "long_tubes",
            f"The tube length is {length:.3g} m; straight tubes longer than about 6 to 9 m are unusual. Use "
            "more tubes, or several shells.",
        )
    out = {
        "required_area": area,
        "tube_count_result": count,
        "tube_length_result": length,
        "installed_area": installed,
        "area_margin": installed / area - 1.0,
        "area_per_tube": per_metre * length,
        "length_to_diameter": ratio,
    }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Preliminary exchanger sizing: area, number of tubes and tube length",
        version="1.0.0",
        summary=(
            "First estimate of a tubular heat exchanger: the heat transfer area from the duty, an assumed "
            "overall coefficient and the mean temperature difference, A = Q/(U·ΔT_m), and the number of "
            "plain tubes of a chosen length, or the length for a chosen number of tubes."
        ),
        keywords=(
            "heat exchanger sizing",
            "required heat transfer area",
            "number of tubes",
            "tube length",
            "preliminary design",
            "Q = U A dT",
            "换热面积",
            "所需面积",
            "换热管数量",
            "管数",
            "管长",
            "换热器初步选型",
        ),
        inputs=(
            Param("heat_duty", "Heat to be transferred.", unit="kW", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "overall_coefficient",
                "Overall heat transfer coefficient on the outside tube surface: assumed from experience for a "
                "first estimate, or calculated (mechanical/V-9008). No default.",
                unit="W/(m**2*K)",
                symbol="U",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=5.0,
                soft_max=6000.0,
                range_reason="tubular exchangers run from about 10 (gas to gas) to about 5000 W/(m²·K) "
                "(condensing steam to water); check the unit.",
            ),
            Param(
                "mean_temperature_difference",
                "Effective mean temperature difference: the log mean difference times the correction factor "
                "F (mechanical/V-9002, V-9003).",
                unit="delta_degC",
                symbol="ΔT_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_outside_diameter",
                "Outside diameter of the tubes.",
                unit="mm",
                symbol="d_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=6.0,
                soft_max=60.0,
                range_reason="exchanger tubes are mostly 12 to 51 mm.",
            ),
            Param(
                "tube_length",
                "Heated length of one straight tube, between the tubesheets. Give this or tube_count, not both.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tube_count",
                "Number of tubes (for U-tubes count each leg). Give this or tube_length, not both.",
                unit="1",
                symbol="N_t",
                whole=True,
                required=False,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("required_area", "Heat transfer area required, on the outside tube surface.", "m**2", "A"),
            Output("tube_count_result", "Number of tubes, rounded up.", "1", "N_t"),
            Output("tube_length_result", "Length of one tube.", "m", "L"),
            Output("installed_area", "Area of that number of tubes of that length.", "m**2", "A_inst"),
            Output("area_margin", "Installed over required area, less one.", "1", "m_A"),
            Output("area_per_tube", "Outside surface of one tube.", "m**2", "a_t", intermediate=True),
            Output("length_to_diameter", "Tube length over tube outside diameter.", "1", "L/d_o", intermediate=True),
        ),
        formulas=(
            "A = Q/(U·ΔT_m)",
            "N_t = A/(π·d_o·L), rounded up; or L = A/(N_t·π·d_o)",
            "A_inst = N_t·π·d_o·L",
        ),
        assumptions=(
            "Plain tubes; the whole length between the tubesheets transfers heat.",
            "U is on the outside tube surface and already includes the fouling allowance wanted.",
        ),
        limitations=(
            "A first estimate only: the overall coefficient depends on the velocities that follow from the "
            "layout, so the estimate is repeated once the film coefficients are calculated.",
            "Shell diameter, tube pitch, number of passes, velocities and pressure drops are not covered.",
        ),
        sources=(RATE,),
        related=(
            "mechanical/V-9008",
            "mechanical/V-9002",
            "mechanical/V-9003",
            "mechanical/V-9011",
            "mechanical/V-9001",
        ),
        formula=_formula,
    )
)
