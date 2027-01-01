"""mechanical/P-225 — target bolt load and assembly torque for a flange joint (nut factor method)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-225"

PCC_1 = Source(
    title="ASME PCC-1, Guidelines for Pressure Boundary Bolted Flange Joint Assembly: target torque from a "
    "target bolt stress and a nut factor, and the joint component approach for choosing the bolt stress",
    license_status="method_cited",
    note="T = K·D·F with F = S_b·A_b. PCC-1 was not read. Stated from memory and marked as such: its torque "
    "tables are built on the thread root area, and its joint component approach usually ends with an "
    "assembly bolt stress between 40 % and 70 % of the bolt yield strength. The 70 % warning here follows "
    "that recollection; it is not a code limit.",
)
NUT_FACTOR = Source(
    title="Brown, Morrow, Durbin, Baca: Guideline for Bolted Joint Design and Analysis, Version 1.0, Sandia "
    "report SAND2008-0371 (2008)",
    license_status="public_domain",
    note="Read 2026-12-15 for T = K·d·F_p, the thread stress area formulas (d − 0.9743/n for unified, "
    "d − 0.9382·P for metric) and its table of measured nut factors: about 0.20 for as-received steel "
    "(0.16 to 0.27), 0.14 for molybdenum disulphide grease (0.10 to 0.16), 0.09 to 0.11 for baked-on PTFE. "
    "Its appendix repeats a textbook example used as a check case here.",
    url="https://www.osti.gov/servlets/purl/929124",
)
THREAD_GEOMETRY = Source(
    title="Basic profile of 60° unified (ASME B1.1) and ISO metric (ISO 68-1) threads",
    license_status="method_cited",
    note="Root diameter of the external thread: d − 1.3·P for unified threads (the convention behind the "
    "root areas quoted for flange bolting, the same as mechanical/B-15) and d_3 = d − 1.22687·P for metric "
    "threads (the same as mechanical/B-01).",
)

FORMS = ("unified", "metric")
BASES = ("root", "tensile_stress")
ROOT = {"unified": 1.3, "metric": 1.226869}
STRESS = {"unified": 0.9743, "metric": 0.9382}


def bolt_area(diameter: float, pitch: float, form: str, basis: str) -> float:
    """Thread area in the units of diameter squared."""
    factor = ROOT[form] if basis == "root" else STRESS[form]
    return math.pi / 4.0 * (diameter - factor * pitch) ** 2


def _formula(v, ctx):
    d, pitch, form, basis = v["bolt_diameter"], v["thread_pitch"], v["thread_form"], v["area_basis"]
    if pitch > 0.3 * d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the pitch ({pitch:g} mm) is more than 0.3 times the bolt "
            f"diameter ({d:g} mm). No result is returned.",
            hint="thread_pitch is the distance between threads: 3.175 mm (0.125 in) for 8 threads per inch.",
        )
    area = bolt_area(d, pitch, form, basis)
    stress = v["target_bolt_stress"]
    load = stress * area
    torque = v["nut_factor"] * d * 1e-3 * load
    out = {"bolt_area": area, "bolt_load": load / 1e3, "target_torque": torque}
    n, gasket = v["bolt_count"], v["gasket_area"]
    if gasket is not None and n is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: gasket_area needs bolt_count.",
            hint="Give the number of bolts in the flange to get the gasket stress.",
        )
    if n is not None:
        if n != round(n) or n < 1:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: bolt_count must be a whole number of at least 1, got {n:g}.",
                hint="Give the number of bolts in the flange, for example 8.",
            )
        out["total_bolt_load"] = n * load / 1e3
        if gasket is not None:
            out["gasket_stress"] = n * load / gasket
    sy = v["bolt_yield_strength"]
    if sy is not None:
        ratio = stress / sy
        out["yield_utilisation"] = ratio
        if ratio > 1.0:
            ctx.warn(
                "above_yield",
                f"The target bolt stress is {ratio * 100:.0f} % of the bolt yield strength: the bolts would yield "
                "during assembly.",
            )
        elif ratio > 0.7:
            ctx.warn(
                "above_70_percent_yield",
                f"The target bolt stress is {ratio * 100:.0f} % of the bolt yield strength, above the 40 % to "
                "70 % range usual for flange assembly. Check the flange and gasket limits.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flange bolt target load and torque",
        version="1.0.0",
        summary=(
            "Bolt load and assembly torque for a flange joint from a target bolt stress and a nut factor, the "
            "method of ASME PCC-1. Optionally the total bolt load, the resulting gasket stress and the share "
            "of bolt yield strength used."
        ),
        keywords=(
            "flange bolt torque",
            "target torque",
            "nut factor",
            "ASME PCC-1",
            "bolt stress 50 ksi",
            "gasket stress",
            "stud bolt B7",
            "法兰螺栓扭矩",
            "螺栓预紧力",
        ),
        inputs=(
            Param(
                "bolt_diameter",
                "Nominal bolt diameter, for example 25.4 mm (1 in) or 24 mm.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=10.0,
                soft_max=110.0,
                range_reason="flange bolting usually lies between 1/2 in and 4 in; check the unit.",
                metric_thread=True,
                thread_pitch_input="thread_pitch",
            ),
            Param(
                "thread_pitch",
                "Distance between threads. Inch flange bolts above 1 in use 8 threads per inch (3.175 mm); "
                "1 in and below use the coarse series. No default.",
                unit="mm",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thread_form",
                "unified for inch threads (UNC, 8UN), metric for ISO M threads. It sets the area formula. No default.",
                kind="choice",
                choices=FORMS,
            ),
            Param(
                "target_bolt_stress",
                "Bolt stress to reach at assembly, on the area chosen in area_basis. No default: it follows "
                "from the gasket, flange and bolt limits of the joint (345 MPa, 50 ksi, is a common starting "
                "value for B7 studs).",
                unit="MPa",
                symbol="S_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nut_factor",
                "Nut factor K for the lubricant and coating actually used, from test or the lubricant maker. "
                "No default, because it changes the bolt load in direct proportion.",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.08,
                soft_max=0.30,
                range_reason="measured nut factors lie between about 0.08 (PTFE coated) and 0.30 (dry, plated).",
            ),
            Param(
                "area_basis",
                "Area the bolt stress refers to: root (thread root area) or tensile_stress (tensile stress area).",
                kind="choice",
                choices=BASES,
                default="root",
                default_reason="flange bolting practice quotes bolt stress on the root area; the tensile stress "
                "area is 6 % to 10 % larger and gives a higher load for the same stress",
            ),
            Param(
                "bolt_count",
                "Number of bolts in the flange. Optional, for the total load.",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gasket_area",
                "Gasket contact area under compression. Optional, with bolt_count, for the gasket stress.",
                unit="mm**2",
                symbol="A_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_yield_strength",
                "Yield strength of the bolt material at assembly temperature (724 MPa for B7 up to 2.5 in). "
                "Optional, for the utilisation.",
                unit="MPa",
                symbol="S_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("target_torque", "Assembly torque per bolt.", "N*m", "T"),
            Output("bolt_load", "Target load per bolt.", "kN", "F"),
            Output("bolt_area", "Thread area used.", "mm**2", "A_b", intermediate=True),
            Output("total_bolt_load", "Load of all bolts (when bolt_count is given).", "kN", "W"),
            Output("gasket_stress", "Total bolt load over the gasket area, without pressure.", "MPa", "S_g"),
            Output("yield_utilisation", "Target bolt stress over bolt yield strength.", "1", "S_b/S_y"),
        ),
        formulas=(
            "A_b = π/4·(D − c·P)²",
            "F = S_b·A_b",
            "T = K·D·F",
            "W = n·F",
            "S_g = W/A_g",
        ),
        assumptions=(
            "c is 1.3 (unified) or 1.2269 (metric) for the root area, 0.9743 or 0.9382 for the tensile stress area.",
            "All bolts reach the same load: tightening in a cross pattern with several passes, as assembly "
            "guidelines require.",
            "The gasket stress is the assembly value; internal pressure unloads the gasket in service.",
        ),
        limitations=(
            "Torque controls bolt load only within about ±30 %, because the nut factor scatters; use tensioning "
            "or elongation measurement where the load matters.",
            "It does not choose the target bolt stress. Gasket seating and crushing limits, flange rotation and "
            "flange strength must be checked separately.",
            "Not a code calculation of flange strength (ASME VIII Appendix 2, EN 1591).",
        ),
        sources=(PCC_1, NUT_FACTOR, THREAD_GEOMETRY),
        related=("mechanical/B-02", "mechanical/B-15", "mechanical/B-01", "mechanical/P-113"),
        formula=_formula,
    )
)
