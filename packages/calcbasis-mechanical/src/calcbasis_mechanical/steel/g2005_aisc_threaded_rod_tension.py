"""mechanical/G-2005 — tensile strength of round rods and threaded tension rods, AISC 360 chapter D and section J3.7."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2005"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J3 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, section J3.7 and table J3.2 "
    "(tensile strength of threaded parts) and section D2 (tensile yielding)",
    publisher="AISC",
    license_status="method_cited",
    note="Threaded parts: R_n = F_nt·A_b with F_nt = 0.75·F_u on the nominal unthreaded body area, φ = 0.75, "
    "Ω = 2.00. Tensile yielding of the body: P_n = F_y·A_g, φ_t = 0.90, Ω_t = 1.67. Method cited; text "
    "not reproduced. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in "
    "January 2025) on 2026-12-25.",
)


def _formula(v, ctx):
    area = math.pi * v["diameter"] ** 2 / 4.0
    lrfd = v["design_basis"] == "LRFD"
    yield_nominal = v["yield_strength"] * area / 1000.0
    yield_available = 0.90 * yield_nominal if lrfd else yield_nominal / 1.67
    out = {"body_area": area, "yield_strength_available": yield_available}
    if v["threaded"] == "threaded":
        thread_nominal = 0.75 * v["tensile_strength"] * area / 1000.0
        thread_available = 0.75 * thread_nominal if lrfd else thread_nominal / 2.00
        out["thread_strength_available"] = thread_available
        available = min(yield_available, thread_available)
    else:
        available = yield_available
    out["available_strength"] = available
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / available
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required tension is {out['utilization']:.2f} times the available strength.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tensile strength of round and threaded rods (AISC 360 D2, J3.7)",
        version="1.1.0",
        summary=(
            "Available tensile strength of a round steel rod used as a hanger, tie or bracing rod, by AISC 360. "
            "For a rod with cut or rolled threads the threaded part is checked with the nominal stress "
            "0.75·F_u on the body area, alongside yielding of the body. Rods with upset ends, whose threads are "
            "larger than the body, are governed by the body."
        ),
        keywords=(
            "AISC 360",
            "threaded rod",
            "tension rod",
            "hanger rod",
            "tie rod",
            "sag rod",
            "J3.6",
            "turnbuckle",
            "LRFD",
            "ASD",
            "美标",
            "受拉圆钢",
            "带螺纹拉杆",
            "拉杆",
            "花篮螺栓",
        ),
        inputs=(
            Param("diameter", "Nominal diameter of the rod body.", unit="mm", symbol="d", **_POS, metric_thread=True),
            Param(
                "yield_strength",
                "Specified minimum yield stress of the rod. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                **_POS,
            ),
            Param(
                "tensile_strength",
                "Specified minimum tensile strength of the rod. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_u",
                **_POS,
            ),
            Param(
                "threaded",
                "threaded: threads cut or rolled into a rod of this diameter, so the thread check applies. "
                "plain_or_upset: no threads in the load path, or upset ends whose threaded part is stronger than "
                "the body.",
                kind="choice",
                choices=("threaded", "plain_or_upset"),
            ),
            Param(
                "design_basis",
                "LRFD: design strength, to compare with factored loads. ASD: allowable strength, to compare with "
                "service loads. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "required_strength",
                "Required tensile strength on the same basis. Optional.",
                unit="kN",
                symbol="P_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "Governing available tensile strength.", "kN", "P_c"),
            Output("utilization", "required_strength / available strength (when the tension is given).", "1"),
            Output(
                "yield_strength_available",
                "Tensile yielding of the body: 0.90·F_y·A_b or F_y·A_b/1.67.",
                "kN",
                intermediate=True,
            ),
            Output(
                "thread_strength_available",
                "Threaded part: 0.75·(0.75·F_u·A_b) or 0.75·F_u·A_b/2.00.",
                "kN",
                intermediate=True,
            ),
            Output("body_area", "Nominal area of the unthreaded body.", "mm**2", "A_b", intermediate=True),
        ),
        formulas=(
            "A_b = π·d²/4",
            "yielding: P_n = F_y·A_b,   φ_t = 0.90,   Ω_t = 1.67",
            "threads: R_n = 0.75·F_u·A_b,   φ = 0.75,   Ω = 2.00",
        ),
        assumptions=(
            "The rod carries tension only and is straight; the 0.75 factor on F_u allows for the thread root area.",
        ),
        limitations=(
            "Clevises, turnbuckles, nuts and the connected plates must be at least as strong; they are rated by "
            "their makers or checked separately.",
            "Rods that also bend or carry shear, and anchor rods in concrete, are not covered.",
            "Fatigue is not checked.",
        ),
        sources=(AISC_J3,),
        related=("mechanical/G-2002", "mechanical/G-2003"),
        formula=_formula,
    )
)
