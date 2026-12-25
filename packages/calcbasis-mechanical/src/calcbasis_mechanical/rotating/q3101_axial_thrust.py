"""mechanical/Q-3101 — axial thrust of a closed impeller."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SHROUDS, circle, scope_error

CALC_ID = "mechanical/Q-3101"


def _formula(v, ctx):
    outer, ring, inner, shaft = (
        v[n] / 2000.0 for n in ("impeller_diameter", "ring_diameter", "inner_diameter", "shaft_diameter")
    )
    if max(ring, inner) >= outer or shaft > inner:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the shaft must fit into the inner diameter and both rings into the impeller.",
            hint="Check the diameters and their units.",
        )
    if (v["flow"] is None) != (v["eye_diameter"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the momentum needs flow and eye_diameter.", hint="Give both or none."
        )
    turning = 0.5 * v["density"] * (v["rotation_factor"] * v["speed"] * math.pi / 30.0) ** 2 / 1000.0  # kPa/m²

    def pressure(r2):
        return v["static_rise"] - turning * (outer**2 - r2)

    if pressure(min(ring, inner) ** 2) < 0.0:
        raise scope_error(
            CALC_ID,
            "the liquid in the side gaps would fall below the inlet pressure.",
            "Check the static pressure rise against the speed and the diameter.",
        )
    mean = pressure(0.5 * (ring**2 + inner**2))
    shroud = math.pi * (ring**2 - inner**2) * mean
    momentum = 0.0
    if v["flow"] is not None:
        if v["eye_diameter"] / 2000.0 > ring:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the eye is wider than the front ring.", hint="Check the units."
            )
        momentum = v["density"] * (v["flow"] / 3600.0) ** 2 / circle(v["eye_diameter"]) / 1000.0
    push = v["suction_pressure"] * math.pi * shaft**2
    total = v["stages"] * (shroud - momentum) - push
    if total < 0.0:
        ctx.warn(
            "reversed", "The force points away from the suction side: the bearing must hold it in this direction too."
        )
    return {
        "thrust": total,
        "shroud_force": shroud,
        "momentum_force": momentum,
        "shaft_force": push,
        "pressure_at_ring": pressure(ring**2),
        "mean_pressure": mean,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Axial thrust of a closed impeller",
        version="1.0.0",
        summary="Axial force of a single suction closed impeller from the pressure in the side gaps, the turning of the liquid there, the flow through the eye and the suction pressure on the shaft, with or without a wear ring at the back.",
        keywords=(
            "axial thrust",
            "hydraulic thrust impeller",
            "balance holes",
            "back wear ring",
            "thrust bearing load pump",
            "轴向力",
            "叶轮轴向推力",
            "平衡孔",
            "后密封环",
        ),
        inputs=(
            Param(
                "impeller_diameter",
                "Outer diameter of the shrouds.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ring_diameter",
                "Diameter of the front wear ring.",
                unit="mm",
                symbol="D_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_diameter",
                "Diameter inside which the back shroud sees suction pressure: the back wear ring with balance holes, or the shaft at the seal.",
                unit="mm",
                symbol="D_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_diameter",
                "Diameter of the shaft at the seal to the outside; 0 for a shaft end inside the pump.",
                unit="mm",
                symbol="D_s",
                hard_min=0.0,
            ),
            Param(
                "static_rise",
                "Static pressure at the edge of the impeller over the pressure at the inlet.",
                unit="kPa",
                symbol="Δp_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "rotation_factor",
                "Angular speed of the liquid in the side gaps over that of the shaft.",
                symbol="k",
                required=False,
                default=0.5,
                default_reason="equal wall friction on both sides of the gap",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "flow", "Flow, for the momentum at the eye.", unit="m**3/h", symbol="Q", required=False, hard_min=0.0
            ),
            Param(
                "eye_diameter",
                "Diameter of the impeller eye.",
                unit="mm",
                symbol="D_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_pressure",
                "Gauge pressure at the inlet, which pushes the shaft out.",
                unit="kPa",
                symbol="p_s",
                required=False,
                default=0.0,
                default_reason="atmospheric pressure at the inlet",
                hard_min=-101.325,
            ),
            Param(
                "stages",
                "Equal impellers that face the same way.",
                symbol="i",
                required=False,
                default=1,
                default_reason="one impeller",
                hard_min=1.0,
                whole=True,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("thrust", "Axial force on the shaft, positive towards the suction side.", "kN", "F_a"),
            Output("shroud_force", "Force from the pressure on the shrouds, for one impeller.", "kN", "F_1"),
            Output(
                "momentum_force",
                "Force of the stream that turns in the eye, away from the suction side, for one impeller.",
                "kN",
                "F_m",
            ),
            Output(
                "shaft_force", "Force of the suction pressure on the shaft, away from the suction side.", "kN", "F_s"
            ),
            Output("pressure_at_ring", "Pressure at the front wear ring over the inlet.", "kPa", "Δp_w"),
            Output("mean_pressure", "Mean pressure on the area that is not balanced.", "kPa", "Δp_m"),
        ),
        formulas=(
            "Δp(r) = Δp_2 − ρ/2·(k·ω)²·(r_2² − r²)",
            "F_1 = π·(r_w² − r_b²)·[Δp_2 − ρ/2·(k·ω)²·(r_2² − (r_w² + r_b²)/2)]",
            "F_m = ρ·Q²/(π/4·D_0²)",
            "F_a = i·(F_1 − F_m) − p_s·π/4·D_s²",
        ),
        assumptions=(
            "The liquid turns with the same share of the speed in front of and behind the impeller, so the outer parts of the shrouds balance.",
            "The pressure at the edge is the same on both sides.",
            "The shaft leaves the pump on one side only.",
        ),
        limitations=(
            "Leakage changes the turning of the liquid: worn rings and flow through the gaps shift the thrust by a good part, so give the bearing a reserve.",
            "Open impellers and pumps with a balance drum or disc are not covered.",
            "Away from the best point the pressure at the edge varies around the casing.",
        ),
        sources=(SHROUDS,),
        related=(
            "mechanical/Q-3002",
            "mechanical/Q-3009",
            "mechanical/M-5001",
        ),
        formula=_formula,
    )
)
