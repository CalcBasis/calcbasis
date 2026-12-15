"""mechanical/P-807 — critical radius of insulation on a small pipe, tube or wire."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p802_insulated_pipe_heat_loss import PIPE_DIAMETER

CALC_ID = "mechanical/P-807"

CRITICAL_RADIUS = Source(
    title="Critical radius of insulation for a cylinder, r_c = k/h",
    license_status="public_domain",
    note="Per unit length the resistance of an insulated cylinder is ln(r/r₀)/(2πk) + 1/(2π·r·h). Its "
    "derivative with respect to r is zero at r = k/h, where the resistance is a minimum and the heat flow a "
    "maximum. A standard heat transfer textbook result, derived here from the two resistances; the surface "
    "coefficient is taken as constant.",
)


def _resistance(r: float, r0: float, k: float, h: float) -> float:
    return math.log(r / r0) / (2.0 * math.pi * k) + 1.0 / (2.0 * math.pi * r * h)


def _formula(v, ctx):
    k = v["insulation_conductivity"]
    h = v["surface_coefficient"]
    r_c = k / h
    out = {"critical_diameter": 2.0 * r_c * 1e3}
    if v["outside_diameter"] is None:
        return out
    r0 = v["outside_diameter"] * 1e-3 / 2.0
    bare = 1.0 / (2.0 * math.pi * r0 * h)
    if r0 >= r_c:
        out.update(critical_thickness=0.0, maximum_heat_loss_ratio=1.0, break_even_thickness=0.0)
        return out
    # Radius beyond r_c at which the resistance is back to the bare value.
    lo, hi = r_c, r_c * 2.0
    while _resistance(hi, r0, k, h) < bare:
        hi *= 2.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if _resistance(mid, r0, k, h) < bare:
            lo = mid
        else:
            hi = mid
    r_even = 0.5 * (lo + hi)
    out.update(
        critical_thickness=(r_c - r0) * 1e3,
        maximum_heat_loss_ratio=bare / _resistance(r_c, r0, k, h),
        break_even_thickness=(r_even - r0) * 1e3,
    )
    ctx.warn(
        "insulation_increases_heat_loss",
        f"The pipe is smaller than the critical diameter. Insulation up to {(r_even - r0) * 1e3:.1f} mm thick "
        "loses more heat than the bare pipe at the same surface coefficient; only a thicker layer saves heat.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Critical radius of insulation",
        version="1.0.0",
        summary=(
            "Critical radius of insulation on a cylinder, r_c = k/h. On a pipe, tube or wire smaller than this, "
            "adding insulation first increases the heat flow, because the larger surface outweighs the added "
            "resistance. Gives the critical diameter, the largest increase in heat flow and the thickness at "
            "which the heat flow is back to the bare value."
        ),
        keywords=(
            "critical radius of insulation",
            "critical insulation thickness",
            "small tube insulation increases heat loss",
            "instrument tubing insulation",
            "k/h",
            "临界保温半径",
            "临界热绝缘直径",
            "小管保温",
        ),
        inputs=(
            Param(
                "insulation_conductivity",
                "Thermal conductivity of the insulation or covering. No default.",
                unit="W/(m*K)",
                symbol="k",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=5.0,
                range_reason="insulation and plastic coverings lie well below 1 W/(m·K); check the unit.",
            ),
            Param(
                "surface_coefficient",
                "Combined convection and radiation coefficient at the outer surface (mechanical/P-801 and "
                "P-802 report it; still indoor air gives roughly 5 to 12 W/(m²·K)). No default.",
                unit="W/(m**2*K)",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                PIPE_DIAMETER.name,
                "Outside diameter of the bare pipe, tube or wire. Leave out to get only the critical diameter.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("critical_diameter", "Outside diameter of insulation at which the heat flow peaks.", "mm", "D_c"),
            Output(
                "critical_thickness",
                "Insulation thickness that gives the peak heat flow; 0 when the pipe is already larger than the "
                "critical diameter.",
                "mm",
                "s_c",
            ),
            Output(
                "maximum_heat_loss_ratio",
                "Peak heat flow divided by the heat flow of the bare pipe.",
                "1",
                "q_max/q_0",
            ),
            Output(
                "break_even_thickness",
                "Thickness at which the heat flow is back to the bare value; thicker insulation saves heat.",
                "mm",
                "s_e",
            ),
        ),
        formulas=(
            "r_c = k/h, D_c = 2·k/h",
            "R(r) = ln(r/r₀)/(2·π·k) + 1/(2·π·r·h)",
            "q_max/q_0 = R(r₀)/R(r_c)",
            "R(r₀ + s_e) = R(r₀), with r₀ + s_e > r_c",
        ),
        assumptions=(
            "The surface coefficient is the same for the bare and the insulated cylinder.",
            "The bare surface is at the fluid temperature; pipe wall and inside film have no resistance.",
            "Steady state, constant conductivity.",
        ),
        limitations=(
            "The surface coefficient really falls as the diameter grows and changes with surface temperature "
            "and emissivity, so this is a screening result; compare mechanical/P-801 with P-802 for a full "
            "calculation.",
            "For a sphere the critical radius is 2·k/h, which this calculation does not give.",
            "With common insulation in still air the critical diameter is about 10 mm or less, so the effect "
            "matters for instrument tubing, tracing tube and electric wire, not for process pipe.",
        ),
        sources=(CRITICAL_RADIUS,),
        related=("mechanical/P-802", "mechanical/P-801", "mechanical/P-804"),
        formula=_formula,
    )
)
