"""mechanical/F-3119 — oil velocity in the ports of a cylinder."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BORE, MECHANICS, ROD, ROD_FITS, areas
from ._lines import MACHINE_DESIGN_VELOCITY
from ._oil import positive

CALC_ID = "mechanical/F-3119"


def _formula(v, ctx):
    piston, ring, _ = areas(v["bore_diameter"], v["rod_diameter"])
    ratio, flow = piston / ring, v["flow"]
    if v["powered_strokes"] == "extend":
        cap, rod = flow, flow / ratio
    else:
        cap, rod = flow * ratio, flow
    allowed = v["allowed_velocity"]

    def bore_for(q: float) -> float:
        return math.sqrt(4.0 * q / (6.0e4 * math.pi * allowed)) * 1000.0

    out = {
        "cap_port_flow": cap,
        "rod_port_flow": rod,
        "cap_port_bore": bore_for(cap),
        "rod_port_bore": bore_for(rod),
        "extend_speed": flow / (6.0 * piston),
    }
    if v["powered_strokes"] == "both":
        out["retract_speed"] = flow / (6.0 * ring)
    fastest = 0.0
    if v["port_bore"] is not None:
        area = math.pi * v["port_bore"] ** 2 / 400.0
        out["cap_port_velocity"], out["rod_port_velocity"] = cap / (6.0 * area), rod / (6.0 * area)
        out["allowed_flow"] = 6.0 * area * allowed * flow / max(cap, rod)
        fastest = max(out["cap_port_velocity"], out["rod_port_velocity"])
    if fastest > allowed * (1.0 + 1e-9):
        ctx.warn(
            "port_too_small", "The oil is faster in the port than you allow: ask for a larger port or two of them."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder port size from the oil velocity",
        version="1.0.0",
        summary=(
            "Oil flow and velocity in the two ports of a single-rod cylinder on both strokes, the smallest port "
            "bore for the velocity you allow, and the largest flow the ports of a catalogue cylinder let pass. "
            "While the rod retracts, the cap port passes more oil than the pump gives."
        ),
        keywords=(
            "cylinder port size",
            "port velocity hydraulic cylinder",
            "oversize ports",
            "cylinder port diameter",
            "return flow cap port",
            "油口尺寸",
            "液压缸 油口流速",
            "油口直径",
            "缸 进出油口",
            "无杆腔 回油 流速",
        ),
        inputs=(
            BORE,
            ROD,
            positive("flow", "Flow of the pump to the cylinder.", "L/min", "Q"),
            positive(
                "allowed_velocity",
                "Oil velocity you allow in the ports.",
                "m/s",
                "v_a",
                soft_max=15.0,
                range_reason="lines are laid out for about 9 m/s at most; check the unit",
            ),
            positive("port_bore", "Free bore of the ports, not the size of the thread.", "mm", "d_p", required=False),
            Param(
                "powered_strokes",
                "both: the pump moves the cylinder both ways. extend: the load brings it back slowly.",
                kind="choice",
                choices=("both", "extend"),
                required=False,
                default="both",
                default_reason="same pump flow on both strokes",
            ),
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("cap_port_flow", "Largest flow through the port at the cap end.", "L/min", "Q_c"),
            Output("rod_port_flow", "Largest flow through the port at the rod end.", "L/min", "Q_r"),
            Output("cap_port_bore", "Smallest bore of the port at the cap end.", "mm", "d_c"),
            Output("rod_port_bore", "Smallest bore of the port at the rod end.", "mm", "d_r"),
            Output("cap_port_velocity", "Largest velocity in the port at the cap end.", "m/s", "v_c"),
            Output("rod_port_velocity", "Largest velocity in the port at the rod end.", "m/s", "v_r"),
            Output("allowed_flow", "Largest pump flow for these ports.", "L/min", "Q_max"),
            Output("extend_speed", "Speed of the piston extending.", "m/s", "v_1"),
            Output("retract_speed", "Speed of the piston retracting.", "m/s", "v_2"),
        ),
        formulas=(
            "φ = D²/(D² − d²)",
            "both strokes: Q_c = φ·Q, Q_r = Q",
            "extending only: Q_c = Q, Q_r = Q/φ",
            "d_c = √[4·Q_c/(π·v_a)], d_r = √[4·Q_r/(π·v_a)]",
            "v_c = 4·Q_c/(π·d_p²), v_r = 4·Q_r/(π·d_p²)",
            "Q_max = π·d_p²/4·v_a·Q/max(Q_c, Q_r)",
            "v_1 = Q/A, v_2 = φ·Q/A",
        ),
        assumptions=(("The oil does not give way, and the piston seal is tight."),),
        limitations=(
            (
                "Take the free bore from the drawing: a fitting or an adapter in the port is often narrower than "
                "the port."
            ),
            ("With a regenerative circuit or an accumulator the flow in the ports is larger, see mechanical/F-3005."),
        ),
        sources=(
            MECHANICS,
            MACHINE_DESIGN_VELOCITY,
        ),
        related=(
            "mechanical/F-3003",
            "mechanical/F-3004",
            "mechanical/F-5002",
            "mechanical/F-3005",
        ),
        formula=_formula,
    )
)
