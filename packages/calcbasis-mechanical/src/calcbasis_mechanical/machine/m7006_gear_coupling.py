"""mechanical/M-7006 — gear coupling with crowned teeth under misalignment."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-7006"
TEETH = Source(
    title="Teeth of a tilted gear coupling",
    license_status="own_derivation",
    note="In a hub that is tilted by θ, a tooth at the angle ψ moves to and fro along the sleeve by r·θ·sin ψ, once in each turn. Its friction gives the lost power 4·μ·T·θ·n and a moment of 2·μ·T/π on the shafts. "
    "On crowned teeth the contact moves by R_c·θ·cos ψ, which gives the moment T·R_c·θ/d at right angles to it.",
)


def _formula(v, ctx):
    d, b = v["pitch_diameter"], v["face_width"]
    torque, turns = v["torque"], v["speed"] / 60.0
    theta = math.radians(v["misalignment"])
    force = 2e3 * torque / d
    pressure = force / (v["load_share"] * v["teeth"] * b * v["contact_height"])
    stroke = d * theta  # full stroke of a tooth in one turn
    mean, peak = 2.0 * stroke * turns / 1e3, math.pi * stroke * turns / 1e3
    rub = 2.0 * v["friction_coefficient"] * torque / math.pi
    out = {
        "tooth_pressure": pressure,
        "tangential_force": force,
        "stroke": stroke,
        "mean_sliding_speed": mean,
        "peak_sliding_speed": peak,
        "pressure_velocity": pressure * mean,
        "friction_moment": rub,
        "lost_power": 4.0 * v["friction_coefficient"] * torque * theta * turns,
        "axial_friction_force": v["friction_coefficient"] * force,
    }
    out["efficiency"] = 100.0 * (1.0 - 4.0 * v["friction_coefficient"] * theta / (2.0 * math.pi))
    crown = 0.0
    if v["crown_radius"] is not None:
        shift = v["crown_radius"] * theta
        crown = torque * shift / d
        out["contact_shift"], out["crown_moment"] = shift, crown
        if shift > b / 2.0 * (1.0 + 1e-9):
            ctx.warn(
                "edge_contact",
                "The contact moves over the end of the teeth. The edges carry, and the teeth wear quickly.",
            )
        if theta > 0.0:
            out["largest_crown_radius"] = b / (2.0 * theta)
    elif theta > 0.0:
        ctx.warn(
            "no_crowning",
            "Without crowning the ends of the teeth carry as soon as the hub is tilted. The pressure is then much higher.",
        )
    out["bending_moment"] = math.hypot(rub if theta > 0.0 else 0.0, crown)
    if v["allowable_pressure"] is not None:
        out["utilization"] = pressure / v["allowable_pressure"]
        out["allowable_torque"] = torque / out["utilization"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("pressure_high", "The pressure on the teeth is above the allowable one.")
    if v["allowable_sliding_speed"] is not None:
        out["sliding_utilization"] = peak / v["allowable_sliding_speed"]
        if out["sliding_utilization"] > 1.0 + 1e-9:
            ctx.warn(
                "fast_sliding",
                "The teeth slide faster than allowed. Align the shafts better or bring more oil to the teeth.",
            )
    if v["spacer_length"] is not None:
        out["shaft_offset"] = v["spacer_length"] * math.tan(theta)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gear coupling: tooth pressure, sliding and moments",
        version="1.0.0",
        summary="Pressure on the teeth of a gear coupling, how far and fast they slide when the shafts are out of line, the lost power and the moment on the shafts.",
        keywords=(
            "gear coupling",
            "crowned tooth coupling",
            "tooth coupling misalignment",
            "curved tooth coupling",
            "gear spindle",
            "coupling tooth wear",
            "齿式联轴器",
            "鼓形齿联轴器",
            "齿轮联轴器",
            "联轴器齿面压力",
        ),
        inputs=(
            positive("torque", "Torque with the service factor.", "N*m", "T"),
            positive("speed", "Speed of the shafts.", "rpm", "n"),
            positive("pitch_diameter", "Pitch diameter of the teeth.", "mm", "d"),
            Param("teeth", "Number of teeth.", symbol="z", whole=True, required=True, hard_min=6, hard_max=300),
            positive("face_width", "Width of the teeth of the hub.", "mm", "b"),
            positive("contact_height", "Height over which the teeth touch, mostly near twice the module.", "mm", "h"),
            Param(
                "misalignment",
                "Tilt between hub and sleeve.",
                unit="deg",
                symbol="θ",
                required=True,
                hard_min=0.0,
                hard_max=6.0,
            ),
            positive(
                "load_share",
                "Share of the teeth and of their surface that carries. 1 would be perfect; tilt and pitch errors lower it.",
                None,
                "φ",
                hard_max=1.0,
            ),
            Param(
                "friction_coefficient",
                "Friction coefficient of the teeth.",
                symbol="μ",
                default=0.1,
                default_reason="greased steel teeth",
                hard_min=0.0,
                hard_max=1.0,
            ),
            optional("crown_radius", "Radius of the crowning along the tooth.", "mm", "R_c"),
            optional("spacer_length", "Distance of the two tooth rings of a full coupling.", "mm", "l_s"),
            optional("allowable_pressure", "Allowable pressure on the teeth.", "MPa", "p_zul"),
            optional("allowable_sliding_speed", "Largest sliding speed that the lubrication allows.", "m/s", "v_zul"),
        ),
        outputs=(
            Output("tooth_pressure", "Mean pressure on the teeth that carry.", "MPa", "p"),
            Output("utilization", "Pressure over allowable pressure.", "1", "u"),
            Output("allowable_torque", "Torque at the allowable pressure.", "N*m", "T_zul"),
            Output("tangential_force", "Tangential force of all teeth.", "N", "F_t"),
            Output("stroke", "Way of a tooth along the sleeve from end to end.", "mm", "s"),
            Output("mean_sliding_speed", "Mean sliding speed.", "m/s", "v_m"),
            Output("peak_sliding_speed", "Largest sliding speed.", "m/s", "v_max"),
            Output("sliding_utilization", "Largest sliding speed over the allowed one.", "1", "u_v"),
            Output("pressure_velocity", "Pressure times mean sliding speed.", "MPa*m/s", "pv"),
            Output("friction_moment", "Moment on the shafts from friction.", "N*m", "M_μ"),
            Output("crown_moment", "Moment from the shifted contacts on crowned teeth.", "N*m", "M_c"),
            Output("bending_moment", "Both moments together.", "N*m", "M"),
            Output("contact_shift", "Largest shift of the contact along a tooth.", "mm", "e"),
            Output("largest_crown_radius", "Crown radius at which the contact just stays on the tooth.", "mm", "R_max"),
            Output("lost_power", "Power lost to friction.", "W", "P_v"),
            Output("efficiency", "Efficiency.", "percent", "η"),
            Output("axial_friction_force", "Axial force that moves the coupling under torque.", "N", "F_a"),
            Output("shaft_offset", "Offset of the shafts that a coupling with two tooth rings takes.", "mm", "Δ r"),
        ),
        formulas=(
            "F_t = 2·T/d, p = F_t/(φ·z·b·h), T_zul = T·p_zul/p",
            "s = d·θ, v_m = 2·s·n, v_max = π·s·n (n in turns per second)",
            "M_μ = 2·μ·T/π, P_v = 4·μ·T·θ·n, η = 1 − 2·μ·θ/π, F_a = μ·F_t",
            "e = R_c·θ, M_c = T·e/d, R_max = b/(2·θ)",
            "M = √(M_μ² + M_c²), Δr = l_s·tan θ",
        ),
        assumptions=(
            "All teeth that carry have the same force, given by the load share.",
            "The teeth slide along the sleeve during the whole turn with one friction coefficient.",
            "The tilt is small.",
        ),
        limitations=(
            "The values are for one tooth ring. A full coupling has two of them.",
            "The largest pressure on crowned teeth is higher than the mean one; check it as a line contact if the load is high.",
            "The strength of hub, bolts and sleeve is not checked.",
        ),
        sources=(TEETH,),
        related=("mechanical/M-7008", "mechanical/M-7009", "mechanical/M-7001"),
        formula=_formula,
    )
)
