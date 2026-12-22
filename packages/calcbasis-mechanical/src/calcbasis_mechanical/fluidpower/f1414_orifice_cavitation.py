"""mechanical/F-1414 — cavitation behind an orifice or valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import ATMOSPHERE, positive
from .f1207_dissolved_air import MARTIN_SPOOL

CAVITATION_STAGES = Source(
    title="CalcBasis derivation: pressure limits and stages from the cavitation index",
    license_status="own_derivation",
    note="The definition of the index is solved for either pressure; equal stages all run at the same index.",
)
WORST_INDEX = 0.65
"""Just above the highest index at which cavitation began in the spool valves of the source (0.23 to 0.64)."""

CALC_ID = "mechanical/F-1414"


def _formula(v, ctx):
    patm, vapour = v["atmospheric_pressure"], v["vapour_pressure"]
    before, behind = v["inlet_pressure"] + patm, v["outlet_pressure"] + patm
    limit = v["critical_index"]
    if behind >= before:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the outlet pressure is not below the inlet pressure. No result is returned.",
            hint="Check that the two pressures were not swapped.",
        )
    if behind <= vapour:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the outlet pressure lies below the vapour pressure. No result is returned.",
            hint="Both outlet_pressure and inlet_pressure are gauge pressures; the vapour pressure is absolute.",
        )
    drop = before - behind
    index = (behind - vapour) / drop
    step = (1.0 + limit) / limit
    stages = max(1, math.ceil(math.log((before - vapour) / (behind - vapour)) / math.log(step) - 1e-9))
    first = vapour + (before - vapour) / ((before - vapour) / (behind - vapour)) ** (1.0 / stages)
    out = {
        "cavitation_index": index,
        "reserve": index / limit,
        "least_outlet_pressure": (limit * before + vapour) / (1.0 + limit) - patm,
        "largest_drop": (behind - vapour) / limit,
        "stages": float(stages),
        "first_stage_outlet_pressure": first - patm,
        "jet_velocity": math.sqrt(2.0e5 * drop / v["density"]),
    }
    if index < limit * (1.0 - 1e-9):
        ctx.warn(
            "cavitation_likely",
            "The index is below the critical one: expect noise and, in time, worn edges. Raise the "
            "outlet pressure or share the drop between stages.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cavitation index of a hydraulic orifice or valve and the stages to avoid it",
        version="1.0.0",
        summary=(
            "Tells whether the oil jet behind an orifice, throttle or valve edge is likely to cavitate, from the "
            "pressures before and behind it, with the outlet pressure that prevents it and the number of "
            "throttles in series that share the drop."
        ),
        keywords=(
            "cavitation index orifice oil",
            "hydraulic valve cavitation check",
            "throttle noise cavitation back pressure",
            "multi stage orifice cavitation",
            "cavitation number spool valve",
            "气穴 判据",
            "节流口 气蚀",
            "阀口 空化 系数",
            "多级节流 防气穴",
            "背压 防气蚀",
        ),
        inputs=(
            Param("inlet_pressure", "Gauge pressure before the opening.", unit="bar", symbol="p_1", hard_min=0.0),
            Param(
                "outlet_pressure",
                "Gauge pressure behind the opening; 0 for a free return to the tank.",
                unit="bar",
                symbol="p_2",
            ),
            positive(
                "critical_index",
                "Index below which cavitation begins.",
                "1",
                "σ_c",
                required=False,
                default=WORST_INDEX,
                default_reason="just above the highest value measured in the source",
                soft_min=0.2,
                soft_max=1.5,
                range_reason="the source measured 0.23 to 0.64, rising with the Reynolds number",
            ),
            Param(
                "vapour_pressure",
                "Absolute vapour pressure of the fluid; nearly 0 for mineral oil.",
                unit="bar",
                symbol="p_v",
                required=False,
                default=0.0,
                default_reason="mineral oil",
                hard_min=0.0,
            ),
            positive(
                "density",
                "Density of the fluid.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("cavitation_index", "Cavitation index; the higher, the safer.", "1", "σ"),
            Output("reserve", "Index over the critical one; at least 1.", "1", "S"),
            Output(
                "least_outlet_pressure",
                "Outlet pressure (gauge) that prevents cavitation; negative means none is needed.",
                "bar",
                "p_2min",
            ),
            Output("largest_drop", "Largest drop with your outlet pressure.", "bar", "Δp_max"),
            Output("stages", "Equal throttles in series that share the drop without cavitation.", "1", "z"),
            Output("first_stage_outlet_pressure", "Gauge pressure behind the first of them.", "bar", "p_z1"),
            Output("jet_velocity", "Speed of the jet with a single opening.", "m/s", "v"),
        ),
        formulas=(
            "σ = (p_2 − p_v)/(p_1 − p_2)",
            "S = σ/σ_c",
            "p_2min = (σ_c·p_1 + p_v)/(1 + σ_c)",
            "Δp_max = (p_2 − p_v)/σ_c",
            "z ≥ ln[(p_1 − p_v)/(p_2 − p_v)]/ln[(1 + σ_c)/σ_c]",
            "p_z1 = p_v + (p_1 − p_v)·[(p_2 − p_v)/(p_1 − p_v)]^(1/z)",
            "v = √[2·(p_1 − p_2)/ρ]",
        ),
        assumptions=(
            ("The pressure far behind the opening is the one that counts. All pressures in the formulas are absolute."),
        ),
        limitations=(
            (
                "The preset index comes from two spool valves with sharp edges at Reynolds numbers of about 100 "
                "to 700. Long bores and rounded edges behave differently."
            ),
            (
                "Cavitation at its onset does no harm in most valves. Air that comes out of solution starts "
                "earlier, see mechanical/F-1207."
            ),
            (
                "Every relief valve that opens to the tank runs far below the critical index; there the result "
                "shows why it is noisy, not that it is wrong."
            ),
        ),
        sources=(
            MARTIN_SPOOL,
            CAVITATION_STAGES,
        ),
        related=(
            "mechanical/F-1207",
            "mechanical/F-1401",
            "mechanical/F-1412",
        ),
        formula=_formula,
    )
)
