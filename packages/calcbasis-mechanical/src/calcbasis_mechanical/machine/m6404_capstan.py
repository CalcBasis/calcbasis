"""mechanical/M-6404 — rope around a drum, bollard or friction sheave (capstan)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import EYTELWEIN, positive
from ._strength import optional

CALC_ID = "mechanical/M-6404"
WRAP = Source(
    title="Rope wrapped around a round body",
    license_status="own_derivation",
    note="Without motion the rope force can rise by e^(μ·β) at most along the wrap. Solved for the smaller force, for the wrap or for "
    "the reserve. The pressure in a groove or on a drum is the rope force over radius and rope diameter.",
)


def _formula(v, ctx):
    high, low = v["load_force"], v["holding_force"]
    turns = v["turns"]
    mu = v["friction_coefficient"]
    if v["groove_angle"] is not None:
        mu /= math.sin(math.radians(v["groove_angle"]) / 2.0)
    if low is None and turns is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: neither holding_force nor turns is given.",
            hint="Give the turns to get the holding force, the holding force to get the turns, or both for a check.",
        )
    if low is not None and low >= high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the holding force is not below the load.",
            hint="load_force is the larger of the two rope forces; then the rope needs no friction to hold.",
        )
    out = {"effective_friction": mu}
    if turns is not None:
        ratio = math.exp(mu * 2.0 * math.pi * turns)
        out |= {
            "force_ratio": ratio,
            "least_holding_force": 1e3 * high / ratio,
            "hauling_force": high * ratio,
        }
        if low is not None:
            out["slip_safety"] = low * ratio / high
            if out["slip_safety"] < 1.0:
                ctx.warn("rope_slips", "The rope slips: the holding force is too small for this wrap.")
    if low is not None:
        out["required_turns"] = math.log(high / low) / (mu * 2.0 * math.pi)
    if v["drum_diameter"] is not None:
        held = low if low is not None else high / ratio
        out["drum_torque"] = (high - held) * v["drum_diameter"] / 2.0
        if v["rope_diameter"] is not None:
            out["rope_pressure"] = 2e3 * high / (v["drum_diameter"] * v["rope_diameter"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rope on a capstan, bollard or friction sheave",
        version="1.0.0",
        summary="Holding force, number of turns or slip safety of a rope around a drum, bollard or friction sheave, with the torque and the "
        "rope pressure.",
        keywords=(
            "capstan equation",
            "capstan",
            "bollard",
            "friction winch",
            "traction sheave",
            "rope turns on drum",
            "dead turns",
            "摩擦卷筒",
            "绞盘",
            "欧拉公式 绳",
            "曳引轮",
            "缠绕圈数",
        ),
        inputs=(
            positive("load_force", "Larger rope force, on the side of the load.", "kN", "S_1"),
            optional("holding_force", "Smaller rope force, on the side of the hand or the counterweight.", "kN", "S_2"),
            optional("turns", "Turns of the rope around the drum; 0.5 for half a turn.", None, "n"),
            positive("friction_coefficient", "Friction coefficient between rope and drum.", None, "μ"),
            Param(
                "groove_angle",
                "Included angle of a V-groove. Leave out for a smooth drum or a round groove.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=180.0,
            ),
            optional("drum_diameter", "Diameter of the drum at the middle of the rope.", "mm", "D"),
            optional("rope_diameter", "Diameter of the rope.", "mm", "d"),
        ),
        outputs=(
            Output("least_holding_force", "Smallest holding force at which the rope does not slip.", "N", "S_min"),
            Output("required_turns", "Turns needed for the given holding force.", "1", "n_req"),
            Output("slip_safety", "Holding force over the least holding force.", "1", "S_r"),
            Output("force_ratio", "Largest ratio of the two rope forces.", "1", "m"),
            Output("hauling_force", "Force to pull the load over a drum that stands still.", "kN", "S_h"),
            Output("effective_friction", "Friction coefficient with the effect of the groove.", "1", "μ_e"),
            Output("drum_torque", "Torque that the rope puts on the drum.", "N*m", "T"),
            Output("rope_pressure", "Pressure of the rope on the drum.", "MPa", "p"),
        ),
        formulas=(
            "μ_e = μ/sin(φ/2), without a groove μ_e = μ",
            "m = e^(2·π·n·μ_e), S_min = S_1/m, S_h = S_1·m",
            "n_req = ln(S_1/S_2)/(2·π·μ_e)",
            "S_r = m·S_2/S_1",
            "T = (S_1 − S_2)·D/2, p = 2·S_1/(D·d)",
        ),
        assumptions=(
            "The rope is fully flexible and the friction coefficient is the same everywhere.",
            "Without holding_force the torque is that at the point of slipping.",
        ),
        limitations=(
            "The result reacts strongly to the friction coefficient; use a low value to hold and a high value to haul.",
            "Several layers, or turns that ride on each other, are not covered.",
            "Lifts and friction hoists need more checks by their standards.",
        ),
        sources=(EYTELWEIN, WRAP),
        related=("mechanical/M-6003", "mechanical/M-7203", "mechanical/M-6407"),
        formula=_formula,
    )
)
