"""mechanical/P-601 — thermal expansion of a pipe run."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-601"

LINEAR_EXPANSION = Source(
    title="Linear thermal expansion, ΔL = α·L·ΔT with the mean coefficient between the two temperatures",
    license_status="public_domain",
    note="Elementary. Piping codes tabulate the total expansion from 21 °C (70 °F) per unit length, which is the "
    "same quantity as α_mean·ΔT.",
)

LENGTH = Param("length", "Length of the pipe run.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True)
ALPHA = Param(
    "mean_expansion_coefficient",
    "Mean coefficient of linear thermal expansion between the installation and operating temperatures: about "
    "12e-6 1/K for carbon steel and 17e-6 1/K for austenitic stainless steel near ambient, rising with "
    "temperature. No default.",
    unit="1/K",
    symbol="α",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_max=3.0e-4,
    range_reason="metals lie below about 25e-6 1/K and plastics below about 200e-6 1/K; check the unit.",
)
OPERATING_TEMPERATURE = Param(
    "operating_temperature",
    "Metal temperature in operation (or the coldest temperature, for contraction).",
    unit="degC",
    symbol="T_op",
    hard_min=-273.15,
)
INSTALLATION_TEMPERATURE = Param(
    "installation_temperature",
    "Metal temperature when the line was installed and closed.",
    unit="degC",
    symbol="T_inst",
    default=20.0,
    default_reason="a common installation temperature; piping code expansion tables are referred to 21 °C (70 °F)",
    hard_min=-273.15,
)


def _formula(v, ctx):
    dt = v["operating_temperature"] - v["installation_temperature"]
    strain = v["mean_expansion_coefficient"] * dt
    return {
        "expansion": strain * v["length"] * 1e3,
        "unit_expansion": strain * 1e3,
        "temperature_change": dt,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thermal expansion of a pipe run",
        version="1.0.0",
        summary=(
            "Change of length of a pipe run between installation and operating temperature, ΔL = α·L·ΔT, with "
            "the mean expansion coefficient over that range. A negative result is a contraction."
        ),
        keywords=(
            "pipe thermal expansion",
            "thermal growth",
            "expansion per metre",
            "linear expansion",
            "管道热膨胀量",
            "热伸长",
            "线膨胀",
        ),
        inputs=(LENGTH, ALPHA, OPERATING_TEMPERATURE, INSTALLATION_TEMPERATURE),
        outputs=(
            Output("expansion", "Change of length; negative for contraction.", "mm", "ΔL"),
            Output("unit_expansion", "Expansion per metre of pipe.", "mm/m"),
            Output(
                "temperature_change", "Operating minus installation temperature.", "delta_degC", "ΔT", intermediate=True
            ),
        ),
        formulas=("ΔT = T_op − T_inst", "ΔL = α·L·ΔT"),
        assumptions=(
            "The run is free to expand and at uniform temperature.",
            "α is the mean value over the temperature range, not the instantaneous value at one temperature.",
        ),
        limitations=(
            "Does not include pressure elongation or movement of connected equipment nozzles.",
            "Plastic pipe expands five to fifteen times more than steel; use the maker's coefficient.",
        ),
        sources=(LINEAR_EXPANSION,),
        related=("mechanical/P-602", "mechanical/P-613", "mechanical/P-614"),
        formula=_formula,
    )
)
