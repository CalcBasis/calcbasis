"""mechanical/V-1001 — design pressure from the working pressure and the relief device (GB/T 150.1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1001"

GB150 = Source(
    title="GB/T 150.1-2011 Pressure vessels, Part 1: General requirements, 4.3.3 and Annex B (B.3.2.1, B.4.6, B.4.7)",
    license_status="method_cited",
    note="B.4.7: the set pressure of a safety valve is generally p_z = (1.05 to 1.1)·p_w and the design pressure "
    "is equal to or slightly above it, p ≥ p_z. B.4.6: the set pressure deviation is within ±3 % of the set "
    "pressure or ±0.015 MPa, whichever is larger. B.3.2.1: with a single relief device the overpressure is not "
    "more than 10 % of the design pressure or 20 kPa, whichever is larger. 4.3.3: a vacuum vessel is designed for "
    "external pressure, 1.25 times the largest pressure difference or 0.1 MPa, whichever is lower, with a safety "
    "control device such as a vacuum relief valve, and 0.1 MPa without one. Read in the public copy at "
    "law.resource.org (2011 edition; the 2024 edition was not read).",
)

MODES = ("safety_valve", "vacuum_with_relief", "vacuum_without_relief")


def _need(v, name: str, mode: str) -> float:
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: {name} is needed for {mode}.", hint=f"Give {name}.")
    return v[name]


def _formula(v, ctx):
    mode = v["case"]
    if mode == "vacuum_without_relief":
        return {"design_pressure": 0.1}
    if mode == "vacuum_with_relief":
        difference = _need(v, "pressure_difference", mode)
        return {"design_pressure": min(1.25 * difference, 0.1)}
    working = _need(v, "working_pressure", mode)
    factor = _need(v, "set_factor", mode)
    set_pressure = factor * working
    return {
        "set_pressure": set_pressure,
        "design_pressure": set_pressure,
        "set_tolerance": max(0.03 * set_pressure, 0.015),
        "accumulated_pressure": set_pressure + max(0.1 * set_pressure, 0.02),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design pressure from working pressure and relief device (GB/T 150.1)",
        version="1.0.0",
        summary=(
            "Safety valve set pressure and the lowest design pressure for a given working pressure, with the set "
            "tolerance and the pressure reached at the allowed overpressure, or the external design pressure of "
            "a vacuum vessel with and without a vacuum relief device, by GB/T 150.1."
        ),
        keywords=(
            "design pressure",
            "set pressure",
            "working pressure margin",
            "vacuum vessel design pressure",
            "overpressure limit",
            "设计压力确定",
            "安全阀整定压力",
            "工作压力",
            "真空容器设计压力",
        ),
        inputs=(
            Param(
                "case",
                "Vessel with a safety valve, or vacuum vessel with or without a safety control device.",
                kind="choice",
                choices=MODES,
            ),
            Param(
                "working_pressure",
                "Highest working pressure at the top of the vessel (safety valve case).",
                unit="MPa",
                symbol="p_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "set_factor",
                "Set pressure over working pressure (safety valve case); GB/T 150.1 gives 1.05 to 1.1 as usual.",
                unit="1",
                symbol="k",
                required=False,
                hard_min=1.0,
                soft_min=1.05,
                soft_max=1.1,
                range_reason="GB/T 150.1 B.4.7 gives 1.05 to 1.1 as the usual range",
            ),
            Param(
                "pressure_difference",
                "Largest difference between outside and inside pressure in normal operation (vacuum with relief).",
                unit="MPa",
                symbol="Δp",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_pressure", "Lowest design pressure (external for a vacuum vessel).", "MPa", "p"),
            Output("set_pressure", "Safety valve set pressure.", "MPa", "p_z"),
            Output("set_tolerance", "Allowed deviation of the set pressure, plus or minus.", "MPa", "Δp_z"),
            Output(
                "accumulated_pressure",
                "Pressure at the allowed overpressure with a single relief device, for a design pressure equal "
                "to the set pressure.",
                "MPa",
                "p_max",
            ),
        ),
        formulas=(
            "p_z = k·p_w, p ≥ p_z",
            "Δp_z = max(0.03·p_z, 0.015 MPa); p_max = p + max(0.1·p, 0.02 MPa)",
            "p = min(1.25·Δp, 0.1 MPa) for a vacuum vessel with a relief device, 0.1 MPa without",
        ),
        assumptions=("The design pressure is taken equal to the set pressure, the lowest value the clause allows.",),
        limitations=(
            "Liquid static head, liquefied gases, rupture discs and multi-chamber vessels are not covered.",
            "The design temperature is not derived here.",
        ),
        sources=(GB150,),
        related=("mechanical/V-1002", "mechanical/V-1313", "mechanical/V-1305", "mechanical/V-3014"),
        formula=_formula,
    )
)
