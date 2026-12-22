"""mechanical/M-2210 — feather key on which a hub slides."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._press_fit import friction
from ._strength import optional

CALC_ID = "mechanical/M-2210"
FEATHER = Source(
    title="Hub that slides on a shaft with feather keys",
    license_status="own_derivation",
    note="The torque puts the force 2·T/d on the flanks of the keys. One key also presses the hub against the shaft on the other side with the "
    "same force; two or more keys spread around the shaft carry a pure torque. Both contacts rub when the hub is moved. A shift fork that "
    "pushes beside the axis tilts the hub, which gives a pressure that rises linearly to the ends of the bore.",
)


def _formula(v, ctx):
    d, length, contact = v["shaft_diameter"], v["hub_length"], v["contact_height"]
    keys = whole(CALC_ID, v["keys"], "the number of keys", 1)
    if contact >= d / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a key that bears over {contact:g} mm does not fit a shaft of {d:g} mm.",
            hint="contact_height is the depth over which key and hub touch, a few millimetres.",
        )
    force = 2e3 * v["torque"] / d
    area = keys * v["carrying_share"] / 100.0 * contact * length
    if keys == 1:
        area = contact * length
    pressure = force / area
    bore = force if keys == 1 else 0.0
    shift = v["key_friction"] * force + v["shaft_friction"] * bore
    out = {
        "key_pressure": pressure,
        "flank_force": force / 1e3,
        "shift_force": shift,
        "bore_force": bore / 1e3,
        "bore_pressure": bore / (d * length),
        "shift_ratio": shift / force,
    }
    if v["fork_radius"] is not None:
        out["edge_pressure"] = bore / (d * length) + 6.0 * shift * v["fork_radius"] / (d * length**2)
        # without any torque: the hub jams when friction at the two ends of the bore outruns the push
        out["jam_radius"] = length / (2.0 * v["shaft_friction"]) if v["shaft_friction"] > 0.0 else math.inf
        if out["jam_radius"] == math.inf:
            del out["jam_radius"]
        elif v["fork_radius"] > out["jam_radius"]:
            ctx.warn(
                "jams", "The fork pushes so far beside the axis that the hub jams on the shaft even without torque."
            )
    limit = v["allowable_pressure"]
    if limit is not None:
        out["utilization"] = 100.0 * pressure / limit
        out["allowable_torque"] = v["torque"] * limit / pressure
        out["length_needed"] = length * pressure / limit
        if pressure > limit * (1.0 + 1e-9):
            ctx.warn(
                "pressure_high", "The pressure is above the allowable one. The flanks wear or gall when the hub slides."
            )
    if length < d:
        ctx.warn("short_hub", "The hub is shorter than the shaft diameter and tilts easily while it slides.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sliding hub on a feather key",
        version="1.0.0",
        summary="Pressure on the key and force to shift a hub that slides on feather keys, with the edge pressure from a fork beside the axis.",
        keywords=(
            "feather key",
            "sliding key",
            "sliding hub",
            "gear shift force key",
            "axial shift under torque",
            "guide key",
            "导向键",
            "滑键",
            "滑移齿轮",
            "动连接",
            "轴上滑移",
        ),
        inputs=(
            positive("torque", "Torque that the key carries while the hub is moved.", "N*m", "T"),
            positive("shaft_diameter", "Diameter of the shaft.", "mm", "d"),
            positive("hub_length", "Length over which hub and key touch.", "mm", "l"),
            positive("contact_height", "Height of the key that bears in the hub, without chamfers.", "mm", "t"),
            positive(
                "keys",
                "Number of keys, spread evenly around the shaft.",
                None,
                "z",
                required=False,
                default=1.0,
                default_reason="one key",
            ),
            Param(
                "carrying_share",
                "Share of the keys that carries, if there are two or more.",
                unit="percent",
                symbol="φ",
                default=75.0,
                default_reason="keys never fit equally well",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            friction("key_friction", "Friction coefficient on the flanks of the key.", "μ_k", required=True),
            friction("shaft_friction", "Friction coefficient between hub and shaft.", "μ_s", required=True),
            optional("fork_radius", "Distance from the axis at which a fork pushes the hub on one side.", "mm", "r_f"),
            optional("allowable_pressure", "Allowable pressure for a joint that slides under load.", "MPa", "p_zul"),
        ),
        outputs=(
            Output("shift_force", "Force that moves the hub along the shaft.", "N", "F_a"),
            Output("key_pressure", "Pressure on the flank of the key.", "MPa", "p"),
            Output("flank_force", "Force on all flanks.", "kN", "F_t"),
            Output("shift_ratio", "Shift force over flank force.", "1", "f"),
            Output("bore_force", "Force between hub and shaft.", "kN", "N"),
            Output("bore_pressure", "Mean pressure between hub and shaft.", "MPa", "p_b"),
            Output("edge_pressure", "Pressure at the end of the bore while the fork pushes.", "MPa", "p_e"),
            Output("jam_radius", "Fork distance at which the hub jams without torque.", "mm", "r_max"),
            Output("allowable_torque", "Torque at the allowable pressure.", "N*m", "T_zul"),
            Output("length_needed", "Length for the allowable pressure.", "mm", "l_req"),
            Output("utilization", "Pressure over allowable pressure.", "percent", "U"),
        ),
        formulas=(
            "F_t = 2·T/d, p = F_t/(z·φ·t·l), φ = 1 for one key",
            "one key: N = F_t; two or more keys: N = 0",
            "F_a = μ_k·F_t + μ_s·N, f = F_a/F_t",
            "p_b = N/(d·l), p_e = p_b + 6·F_a·r_f/(d·l²)",
            "r_max = l/(2·μ_s)",
            "T_zul = T·p_zul/p, l_req = l·p/p_zul",
        ),
        assumptions=(
            "The flank force acts at the shaft surface and is spread evenly over the length.",
            "The hub moves slowly; the weight of the hub is left out.",
        ),
        limitations=(
            "The allowable pressure of a sliding joint is much lower than that of a fixed key; take it from a standard or from experience.",
            "Shear of the key and the strength of the shaft are not checked.",
        ),
        sources=(FEATHER,),
        related=("mechanical/M-2205", "mechanical/M-2307", "mechanical/M-3410"),
        formula=_formula,
    )
)
