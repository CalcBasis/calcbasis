"""mechanical/P-630 — sound power level downstream of a gas pressure letdown, for acoustic induced vibration screening."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-630"

T0 = 273.15

CARUCCI_MUELLER = Source(
    title="V. A. Carucci and R. T. Mueller, Acoustically induced piping vibration in high capacity pressure "
    "reducing systems, ASME 82-WA/PVP-8 (1982); F. L. Eisinger, J. Pressure Vessel Technology 119 (1997)",
    license_status="method_cited",
    note="PWL = 10·log10[((p_1 − p_2)/p_1)^3.6·W²·(T_1/M)^1.2] + 126.1 dB (re 10⁻¹² W), with W in kg/s, T_1 in "
    "K and M in kg/kmol, plus 6 dB where the flow at the restriction is sonic. The constants were checked "
    "against a published worked example of this formula and against an article that states the 6 dB sonic "
    "term; the papers and the Energy Institute guideline that uses them were not consulted. The decay of "
    "3 dB per 50 pipe diameters and the screening level of 155 dB mentioned with the inputs are quoted "
    "from memory of that guideline, so both are inputs.",
    url="https://webwormcpt.blogspot.com/2009/04/prediction-of-sound-power-level-pwl.html",
)


def source_power_level(p1: float, p2: float, mass_flow: float, temp_k: float, molar_mass: float) -> float:
    return 10.0 * math.log10(((p1 - p2) / p1) ** 3.6 * mass_flow**2 * (temp_k / molar_mass) ** 1.2) + 126.1


def _formula(v, ctx):
    p1, p2 = v["upstream_pressure"], v["downstream_pressure"]
    if p2 >= p1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the downstream pressure ({p2:g} kPa) must be below the upstream pressure ({p1:g} kPa).",
            hint="Both are absolute pressures.",
        )
    base = source_power_level(p1, p2, v["mass_flow"], v["upstream_temperature"] + T0, v["molar_mass"])
    sonic = 6.0 if v["flow_regime"] == "sonic" else 0.0
    source = base + sonic
    out = {"source_power_level": source, "sonic_correction": sonic, "pressure_drop_ratio": (p1 - p2) / p1}
    distance, diameter, rate = v["distance"], v["pipe_inside_diameter"], v["decay_per_50_diameters"]
    level = source
    if distance is not None:
        if diameter is None or rate is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a distance needs pipe_inside_diameter and decay_per_50_diameters.",
                hint="The decay is commonly taken as 3 dB per 50 inside diameters.",
            )
        level = source - rate * distance / (50.0 * diameter * 1e-3)
        out["power_level_at_distance"] = level
        out["diameters_from_source"] = distance / (diameter * 1e-3)
    limit = v["allowable_power_level"]
    if limit is not None:
        out["margin"] = limit - level
        if level > limit:
            ctx.warn(
                "power_level_above_allowable",
                f"The sound power level {level:.1f} dB exceeds the allowable {limit:g} dB. The line needs a "
                "detailed assessment of each branch and welded attachment, a thicker wall, full-encirclement "
                "reinforcement, or a low-noise letdown device.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Acoustic induced vibration screening (sound power level)",
        version="1.0.0",
        summary=(
            "Sound power level generated in the pipe downstream of a gas pressure-reducing valve, relief "
            "valve or restriction orifice by the Carucci-Mueller expression, with the level remaining at a "
            "distance along the pipe and the margin to an allowable level."
        ),
        keywords=(
            "acoustic induced vibration",
            "AIV screening",
            "sound power level PWL",
            "Carucci Mueller",
            "relief valve downstream piping fatigue",
            "声致振动",
            "声功率级",
            "高频声疲劳",
            "减压阀下游振动",
        ),
        inputs=(
            Param(
                "upstream_pressure",
                "Absolute pressure upstream of the letdown device.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "downstream_pressure",
                "Absolute pressure downstream of the device.",
                unit="kPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mass_flow",
                "Gas mass flow through the device.",
                unit="kg/s",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upstream_temperature",
                "Gas temperature upstream of the device.",
                unit="degC",
                symbol="T_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass",
                "Molar mass of the gas.",
                unit="g/mol",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_regime",
                "sonic where the flow chokes at the device (the usual case for relief valves and for pressure "
                "ratios above about 2), otherwise subsonic. Sonic flow adds 6 dB. No default.",
                kind="choice",
                choices=("subsonic", "sonic"),
            ),
            Param(
                "distance",
                "Distance along the pipe from the device to the branch, attachment or other discontinuity "
                "being assessed. Leave out to get the level at the source only.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "pipe_inside_diameter",
                "Inside diameter of the downstream pipe. Needed with a distance.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "decay_per_50_diameters",
                "Decay of the sound power level per 50 inside diameters of pipe. 3 dB is the usual figure "
                "(quoted from memory of the Energy Institute guideline, not checked). Needed with a distance.",
                unit="dB",
                symbol="a",
                required=False,
                hard_min=0.0,
                soft_max=3.0,
                range_reason="A faster decay than 3 dB per 50 diameters is not normally credited.",
            ),
            Param(
                "allowable_power_level",
                "Allowable sound power level for the pipe at the point assessed, from the guideline or the "
                "company standard in use. 155 dB is a common first screening level; limits by diameter to "
                "thickness ratio are higher for small, thick pipe.",
                unit="dB",
                symbol="PWL_allow",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("source_power_level", "Sound power level at the device, re 10⁻¹² W.", "dB", "PWL"),
            Output("power_level_at_distance", "Level remaining at the given distance.", "dB", "PWL_L"),
            Output("margin", "Allowable level less the level at the point assessed.", "dB"),
            Output("sonic_correction", "Addition for sonic flow.", "dB", intermediate=True),
            Output("pressure_drop_ratio", "(p_1 − p_2)/p_1.", "1", intermediate=True),
            Output("diameters_from_source", "L/D.", "1", intermediate=True),
        ),
        formulas=(
            "PWL = 10·log10[((p_1 − p_2)/p_1)^3.6·W²·(T_1/M)^1.2] + 126.1 (+ 6 for sonic flow), W in kg/s, T_1 in K",
            "PWL_L = PWL − a·L/(50·D)",
            "margin = PWL_allow − PWL_L",
        ),
        assumptions=(
            "One source. Where several devices discharge into one header, the levels are combined as "
            "10·log10(Σ10^(PWL/10)) at the point assessed.",
            "The sound travels downstream inside the pipe and decays only with distance.",
        ),
        limitations=(
            "This is a screening value. Whether a given pipe is acceptable depends on its diameter, wall "
            "thickness, material and the type of branch or attachment, by the method of the guideline in "
            "use; those limit curves are not reproduced.",
            "Gas and vapour service only. Low-noise trims lower the source level by an amount the valve "
            "maker states, which is not included.",
            "Flow induced turbulence and pulsation are separate mechanisms with their own screening.",
        ),
        sources=(CARUCCI_MUELLER,),
        related=("mechanical/P-901", "mechanical/P-412", "mechanical/P-629", "mechanical/P-914"),
        formula=_formula,
    )
)
