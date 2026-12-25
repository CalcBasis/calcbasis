"""mechanical/Q-4001 — flow of a piston or plunger pump."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import KINEMATICS, circle

CALC_ID = "mechanical/Q-4001"


def ripple(cylinders: int, back: float) -> tuple[float, float]:
    """Ripple and peak of the momentary flow; back is the area of the rod side over that of the front, 0 if idle."""
    steps = 360 * cylinders
    flows = []
    for j in range(steps):
        total = 0.0
        for i in range(cylinders):
            x = math.sin(2.0 * math.pi * (j / steps + i / cylinders))
            total += x if x > 0.0 else -back * x
        flows.append(total)
    mean = cylinders * (1.0 + back) / math.pi
    return (max(flows) - min(flows)) / mean, max(flows) / mean


def _formula(v, ctx):
    bore, rod, z = v["bore"], v["rod_diameter"], int(v["cylinders"])
    double = v["acting"] == "double"
    if rod >= bore:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the rod must be thinner than the piston.", hint="Check the units."
        )
    if rod > 0.0 and not double:
        ctx.warn("rod_not_used", "The rod has no effect on a single acting pump.")
    back = 1.0 - (rod / bore) ** 2 if double else 0.0
    volume = z * circle(bore) * (1.0 + back) * v["stroke"] / 1000.0
    flow = volume * v["speed"] * 60.0
    delta, peak = ripple(z, back)
    return {
        "flow": flow * v["volumetric_efficiency"],
        "displacement": 1000.0 * volume,
        "theoretical_flow": flow,
        "piston_speed": 2.0 * v["stroke"] / 1000.0 * v["speed"] / 60.0,
        "flow_ripple": delta,
        "peak_ratio": peak,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flow of a piston or plunger pump",
        version="1.0.0",
        summary="Displacement and flow of a reciprocating pump with one or more cylinders, single or double acting, with the mean piston speed and the ripple of the flow from the crank motion.",
        keywords=(
            "reciprocating pump capacity",
            "plunger pump flow",
            "triplex pump",
            "double acting piston pump",
            "flow ripple",
            "往复泵流量",
            "柱塞泵排量",
            "三缸泵",
            "双作用活塞泵",
            "流量脉动",
        ),
        inputs=(
            Param(
                "bore",
                "Diameter of the piston or plunger.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("stroke", "Stroke.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "cylinders",
                "Number of cylinders on the crankshaft, evenly spaced.",
                symbol="z",
                hard_min=1.0,
                whole=True,
                hard_max=20.0,
            ),
            Param("speed", "Speed of the crankshaft.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "acting",
                "single: one side pumps. double: both sides pump.",
                kind="choice",
                choices=("single", "double"),
                required=False,
                default="single",
                default_reason="plunger pump",
            ),
            Param(
                "rod_diameter",
                "Diameter of the piston rod, for a double acting pump.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="no rod area taken off",
                hard_min=0.0,
            ),
            Param(
                "volumetric_efficiency",
                "Delivered flow over swept volume.",
                symbol="η_v",
                required=False,
                default=1.0,
                default_reason="flow without slip; ask the maker",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("flow", "Delivered flow.", "m**3/h", "Q"),
            Output("displacement", "Volume swept per turn.", "L", "V_g"),
            Output("theoretical_flow", "Flow without slip.", "m**3/h", "Q_t"),
            Output("piston_speed", "Mean speed of the piston.", "m/s", "u_m"),
            Output("flow_ripple", "Largest minus smallest momentary flow over the mean.", "1", "δ_Q"),
            Output("peak_ratio", "Largest momentary flow over the mean.", "1", "r_Q"),
        ),
        formulas=(
            "V_g = z·(π/4)·D²·s, double: z·(π/4)·(2·D² − d²)·s",
            "Q_t = V_g·N, Q = η_v·Q_t",
            "u_m = 2·s·N/60",
            "q(θ) = Σ max(0, sin(θ + 2π·i/z)) with the area of each side",
            "δ_Q = (q_max − q_min)/q_m, r_Q = q_max/q_m",
        ),
        assumptions=(
            "The connecting rod is long, so the piston follows a sine.",
            "Valves open and close at the dead centres.",
        ),
        limitations=(
            "A short connecting rod and late valves raise the ripple.",
            "A hydraulic axial piston pump is in the F calculations.",
        ),
        sources=(KINEMATICS,),
        related=(
            "mechanical/P-345",
            "mechanical/P-338",
            "mechanical/Q-4008",
        ),
        formula=_formula,
    )
)
