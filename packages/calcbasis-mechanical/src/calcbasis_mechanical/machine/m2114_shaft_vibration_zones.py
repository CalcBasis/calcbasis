"""mechanical/M-2114 — evaluation zones for the shaft vibration of machines (ISO 7919-3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-2114"
ISO_7919 = Source(
    title="ISO 7919-3:1996, Mechanical vibration of non-reciprocating machines — Measurements on rotating shafts and evaluation criteria, "
    "Part 3: Coupled industrial machines (as IS 14773 (Part 3):2000)",
    publisher="ISO, 1996; Bureau of Indian Standards, 2000",
    license_status="cite_only",
    section="Annex A",
    url="https://law.resource.org/pub/in/bis/S08/is.14773.3.2000.pdf",
    note="Read in the identical Indian Standard: zone limits of A.2.2, change of vibration of A.3, setting of alarms of A.4.1. ISO 20816-3 "
    "has replaced this standard and was not read.",
)


def _formula(v, ctx):
    n = v["speed"]
    if not 1000.0 * (1.0 - 1e-9) <= n <= 30000.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a speed of {n:g} r/min is outside 1000 to 30000 r/min.",
            hint="The limits hold for 1000 to 30000 r/min only.",
        )
    root = math.sqrt(n)
    first, second, third = 4800.0 / root, 9000.0 / root, 13200.0 / root
    out = {"limit_ab": first, "limit_bc": second, "limit_cd": third, "significant_change": 0.25 * second}
    now, base = v["vibration"], v["baseline"]
    if base is not None:
        out["alarm"] = base + 0.25 * second
    if now is None:
        return out
    out["zone"] = 1.0 + (now > first * (1.0 + 1e-9)) + (now > second * (1.0 + 1e-9)) + (now > third * (1.0 + 1e-9))
    out["utilization"] = now / second
    if now > third:
        ctx.warn("zone_d", "Zone D: vibration of this size is normally severe enough to damage the machine.")
    elif now > second:
        ctx.warn("zone_c", "Zone C: not good enough for long running. Plan a repair at a suitable time.")
    if base is not None:
        out["change"] = abs(now - base)
        if out["change"] > 0.25 * second:
            ctx.warn(
                "large_change", "The vibration has changed by more than a quarter of the limit of zone B. Find out why."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shaft vibration limits: evaluation zones A to D (ISO 7919-3)",
        version="1.0.0",
        summary="Limits of the relative shaft vibration of turbines, compressors, motors and pumps with fluid-film bearings, the zone of a "
        "measured value, and the alarm value.",
        keywords=(
            "shaft vibration limit",
            "ISO 7919-3",
            "relative shaft displacement peak to peak",
            "vibration zone A B C D",
            "vibration alarm setting",
            "proximity probe limit",
            "ISO 20816-3",
            "轴振动限值",
            "轴振动评定区域",
            "轴振 报警值",
            "峰峰值 微米",
            "GB/T 11348.3",
        ),
        inputs=(
            positive("speed", "Speed of the shaft.", "rpm", "n"),
            optional(
                "vibration",
                "Largest measured displacement of the shaft against the bearing, peak to peak.",
                "um",
                "S_pp",
            ),
            optional("baseline", "Usual value of this machine in steady running, peak to peak.", "um", "S_0"),
        ),
        outputs=(
            Output("limit_ab", "Limit between the zones A and B.", "um", "S_AB"),
            Output("limit_bc", "Limit between the zones B and C.", "um", "S_BC"),
            Output("limit_cd", "Limit between the zones C and D.", "um", "S_CD"),
            Output("zone", "Zone of the measured value: 1 is A, 2 is B, 3 is C, 4 is D."),
            Output("utilization", "Measured value over the limit of zone B.", "1", "S_pp/S_BC"),
            Output("alarm", "Recommended alarm value.", "um", "S_al"),
            Output("change", "Change from the usual value.", "um", "ΔS"),
            Output("significant_change", "Change that calls for an inspection.", "um", "ΔS_zul"),
        ),
        formulas=(
            "S_AB = 4800/√n, S_BC = 9000/√n, S_CD = 13200/√n, n in r/min, S in µm",
            "zone 1 up to S_AB, 2 up to S_BC, 3 up to S_CD, 4 above",
            "ΔS = |S_pp − S_0|, ΔS_zul = 0.25·S_BC",
            "S_al = S_0 + 0.25·S_BC",
        ),
        assumptions=(
            "Coupled industrial machine with fluid-film bearings, in steady running at its rated speed.",
            "The value is the larger one of two probes at right angles close to the bearing.",
        ),
        limitations=(
            "Not for large steam turbine sets on land, gas turbine sets and hydraulic machines. They have their own parts of the standard.",
            "Run-up and run-down through critical speeds may shake more.",
            "Small bearing clearances can ask for lower limits. Compare the value with the clearance of the bearing.",
            "ISO 7919-3 has been replaced by ISO 20816-3. Use that standard where the contract names it.",
        ),
        sources=(ISO_7919,),
        related=("mechanical/M-2107", "mechanical/M-3301"),
        formula=_formula,
    )
)
