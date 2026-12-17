"""mechanical/V-1001 — design pressure from the working pressure and the relief device (GB/T 150.1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1001"

GB150 = Source(
    title="GB/T 150.1-2024 Pressure vessels, Part 1: General requirements, 5.3.3 and Annex B (B.3.3, B.4.8)",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. B.4.8: with a "
    "conventional or balanced safety valve as the basic relief device the set pressure p_z leaves an operating "
    "margin above the working pressure p_w: at least 0.05 MPa for 0.1 MPa ≤ p_w < 0.5 MPa (set pressure "
    "deviation within ±0.015 MPa), at least 10 % of p_w for 0.5 MPa ≤ p_w < 10 MPa and at least 7 % of p_w "
    "for 10 MPa ≤ p_w < 35 MPa (deviation within ±3 %); toxic, explosive or very valuable contents may take a "
    "larger margin and a pilot-operated valve a smaller one; the design pressure is not below the set "
    "pressure, p ≥ p_z. B.3.3: with a single relief device the accumulated pressure may exceed the design "
    "pressure by 10 % or 20 kPa, whichever is larger, and by 21 % in a fire. 5.3.3: a vacuum vessel is "
    "designed for external pressure, 1.25 times the largest pressure difference or 0.1 MPa, whichever is "
    "lower, with a safety control device such as a vacuum relief valve, and 0.1 MPa without one. The 2011 "
    "edition (B.4.7, read in the public copy at law.resource.org) gave p_z = (1.05 to 1.1)·p_w and a deviation "
    "of ±3 % or ±0.015 MPa, whichever is larger; version 1.0.0 of this calculation followed it. The vacuum "
    "rule and the 10 %/20 kPa limit are the same in both editions.",
)

MODES = ("safety_valve", "vacuum_with_relief", "vacuum_without_relief")


def _need(v, name: str, mode: str) -> float:
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: {name} is needed for {mode}.", hint=f"Give {name}.")
    return v[name]


def margin_rule(working: float) -> tuple[float | None, float | None]:
    """(lowest set pressure, set pressure deviation in MPa; 0.0 stands for 3 % of the set pressure)."""
    if 0.1 * (1.0 - 1.0e-9) <= working < 0.5:
        return working + 0.05, 0.015
    if 0.5 <= working < 10.0:
        return 1.10 * working, 0.0
    if 10.0 <= working < 35.0:
        return 1.07 * working, 0.0
    return None, None


def _formula(v, ctx):
    mode = v["case"]
    if mode == "vacuum_without_relief":
        return {"design_pressure": 0.1}
    if mode == "vacuum_with_relief":
        difference = _need(v, "pressure_difference", mode)
        return {"design_pressure": min(1.25 * difference, 0.1)}
    working = _need(v, "working_pressure", mode)
    minimum, tolerance = margin_rule(working)
    factor = v["set_factor"]
    if factor is None:
        if minimum is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: annex B gives an operating margin only for working pressures from 0.1 MPa to below "
                "35 MPa.",
                hint="Give set_factor for this working pressure.",
            )
        set_pressure = minimum
    else:
        set_pressure = factor * working
        if minimum is not None and set_pressure < minimum * (1.0 - 1.0e-9):
            ctx.warn(
                "operating_margin_below_minimum",
                f"The set pressure {set_pressure:.4g} MPa leaves less than the margin of annex B.4.8; the lowest "
                f"set pressure for this working pressure is {minimum:.4g} MPa (a pilot-operated valve may go lower).",
            )
    out = {
        "set_pressure": set_pressure,
        "design_pressure": set_pressure,
        "accumulated_pressure": set_pressure + max(0.1 * set_pressure, 0.02),
        "accumulated_pressure_fire": 1.21 * set_pressure,
    }
    if tolerance is None:
        ctx.warn("outside_annex_b_tiers", "No set pressure deviation is given outside 0.1 MPa to 35 MPa.")
    else:
        out["set_tolerance"] = tolerance if tolerance > 0.0 else 0.03 * set_pressure
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Design pressure from working pressure and relief device (GB/T 150.1)",
        version="1.1.0",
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
                "Set pressure over working pressure (safety valve case). Leave out to use the lowest set pressure of "
                "annex B.4.8.",
                unit="1",
                symbol="k",
                required=False,
                hard_min=1.0,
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
                "accumulated_pressure_fire",
                "Pressure at the 21 % accumulation allowed in a fire, for the same design pressure.",
                "MPa",
                "p_max,fire",
            ),
            Output(
                "accumulated_pressure",
                "Pressure at the allowed overpressure with a single relief device, for a design pressure equal "
                "to the set pressure.",
                "MPa",
                "p_max",
            ),
        ),
        formulas=(
            "p_z = k·p_w, or the lowest value: p_w + 0.05 MPa (0.1 ≤ p_w < 0.5 MPa), 1.10·p_w (0.5 ≤ p_w < 10 MPa), "
            "1.07·p_w (10 ≤ p_w < 35 MPa); p ≥ p_z",
            "Δp_z = 0.015 MPa below 0.5 MPa working pressure, 0.03·p_z above; p_max = p + max(0.1·p, 0.02 MPa), "
            "1.21·p in a fire",
            "p = min(1.25·Δp, 0.1 MPa) for a vacuum vessel with a relief device, 0.1 MPa without",
        ),
        assumptions=("The design pressure is taken equal to the set pressure, the lowest value the clause allows.",),
        limitations=(
            "Liquid static head, liquefied gases, rupture discs, pilot-operated valves, several relief devices and "
            "multi-chamber vessels are not covered.",
            "The design temperature is not derived here.",
        ),
        sources=(GB150,),
        related=("mechanical/V-1002", "mechanical/V-1313", "mechanical/V-1305", "mechanical/V-3014"),
        formula=_formula,
    )
)
