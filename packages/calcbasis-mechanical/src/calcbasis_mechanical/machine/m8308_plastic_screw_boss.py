"""mechanical/M-8308 — thread-forming screw in a plastic boss: clamp force, tightening and stripping torque."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-8308"
SCREW = Source(
    title="Screw thread as an inclined plane with friction, in a boss that is sheared and stretched",
    license_status="own_derivation",
    note="Torque in the thread F·[P/(2·π) + μ_t·d_2/(2·cos α)] and under the head F·μ_h·r_h. The plastic shears on the cylinder of the outer diameter. The flanks press the boss apart with F·tan α, "
    "which stretches it like a pressed cylinder.",
)
FORMING = Source(
    title="Torque that presses the thread into the hole",
    license_status="own_derivation",
    note="Estimate: the plastic flows with its yield strength on the flanks of the turns that form the thread, and friction acts there on the mean radius.",
)


def _formula(v, ctx):
    d, core, pitch, hole, boss = (
        v["thread_diameter"],
        v["core_diameter"],
        v["pitch"],
        v["hole_diameter"],
        v["boss_diameter"],
    )
    if not core <= hole < d < boss:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the diameters do not follow each other: core, hole, thread, boss.",
            hint="The hole has to be between core and outer diameter of the screw, and the boss larger than the screw.",
        )
    if v["head_diameter"] <= v["head_hole"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the head does not cover its hole.",
            hint="head_diameter is the outer, head_hole the inner diameter of the ring on which the head presses.",
        )
    flank = math.radians(v["thread_angle"]) / 2.0
    mean = (d + hole) / 2.0
    depth = (d - hole) / 2.0
    engaged = v["engagement"]
    shear = v["yield_strength"] / math.sqrt(3.0) if v["shear_strength"] is None else v["shear_strength"]
    pull = math.pi * d * engaged * shear
    head = (v["head_diameter"] ** 3 - v["head_hole"] ** 3) / (v["head_diameter"] ** 2 - v["head_hole"] ** 2) / 3.0
    in_thread = pitch / (2.0 * math.pi) + v["thread_friction"] * mean / (2.0 * math.cos(flank))
    under_head = v["head_friction"] * head
    arm = in_thread + under_head
    face = depth / math.cos(flank) * math.pi * mean * v["forming_turns"] * 2.0  # both flanks of the forming turns
    forming = v["yield_strength"] * face * (v["thread_friction"] + pitch / (math.pi * mean)) * mean / 2e3
    strip = forming + pull * arm / 1e3
    out = {
        "pull_out_force": pull,
        "forming_torque": forming,
        "stripping_torque": strip,
        "torque_ratio": strip / forming,
        "torque_arm": arm,
        "engaged_turns": engaged / pitch,
        "thread_cover": 100.0 * (d - hole) / (d - core),
    }
    if v["tightening_torque"] is None:
        torque = forming + v["torque_share"] * (strip - forming)
    else:
        torque = v["tightening_torque"]
    out["tightening_torque_used"] = torque
    if torque <= forming * (1.0 + 1e-12):
        ctx.warn(
            "not_seated",
            "The torque is used up by forming the thread. The head does not reach the part or does not press on it.",
        )
        return out
    clamp = (torque - forming) * 1e3 / arm
    if torque >= strip * (1.0 - 1e-12):
        ctx.warn("strips", "The thread in the plastic is torn out at this torque.")
    spread = clamp * math.tan(flank) / (math.pi * mean * engaged)
    hoop = spread * (boss**2 + mean**2) / (boss**2 - mean**2)
    out.update(
        clamp_force=clamp,
        stripping_safety=strip / torque,
        lasting_clamp_force=clamp * (1.0 - v["relaxation"] / 100.0),
        thread_shear=clamp / (math.pi * d * engaged),
        flank_pressure=clamp / (math.pi / 4.0 * (d**2 - hole**2) * engaged / pitch),
        head_pressure=clamp / (math.pi / 4.0 * (v["head_diameter"] ** 2 - v["head_hole"] ** 2)),
        hoop_stress=hoop,
        core_stress=4.0 * clamp / (math.pi * core**2),
        loosening_torque=max(
            (in_thread - pitch / math.pi + under_head) * clamp * (1.0 - v["relaxation"] / 100.0) / 1e3, 0.0
        ),
    )
    if v["working_load"] is not None:
        out["pull_out_safety"] = pull / v["working_load"]
        if out["lasting_clamp_force"] < v["working_load"]:
            ctx.warn(
                "joint_opens",
                "After relaxation the clamp force is smaller than the working load. The parts come apart.",
            )
    if hoop > v["yield_strength"]:
        ctx.warn("boss_bursts", "The hoop stress in the boss is above the yield strength. Use a thicker boss.")
    if out["torque_ratio"] < 3.0:
        ctx.warn(
            "narrow_window",
            "Stripping torque and forming torque are close together. A deeper engagement or a wider hole gives more room for the screwdriver.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thread-forming screw in a plastic boss",
        version="1.0.0",
        summary="Forming, tightening and stripping torque of a thread-forming screw in a plastic boss, the clamp force now and after relaxation, and the stress in the boss.",
        keywords=(
            "thread-forming screw plastic",
            "self-tapping screw boss",
            "screw boss plastic",
            "stripping torque plastic",
            "plastic screw pull-out",
            "screw driving torque",
            "塑料自攻螺钉",
            "螺钉凸台",
            "螺丝柱",
            "塑料螺纹脱扣扭矩",
            "自攻螺钉拧紧扭矩",
        ),
        inputs=(
            positive("thread_diameter", "Outer diameter of the screw thread.", "mm", "d"),
            positive("core_diameter", "Core diameter of the screw.", "mm", "d_k"),
            positive("pitch", "Pitch of the thread.", "mm", "P"),
            Param(
                "thread_angle",
                "Angle between the two flanks.",
                unit="deg",
                symbol="α",
                default=30.0,
                default_reason="screws made for plastics",
                hard_min=0.0,
                hard_max=90.0,
            ),
            positive("hole_diameter", "Diameter of the hole in the boss.", "mm", "d_b"),
            positive("boss_diameter", "Outer diameter of the boss.", "mm", "D"),
            positive("engagement", "Length over which the thread carries.", "mm", "l_e"),
            positive("head_diameter", "Outer diameter of the ring on which the head presses.", "mm", "d_h"),
            positive("head_hole", "Diameter of the hole in the clamped part.", "mm", "d_c"),
            positive("yield_strength", "Yield strength of the plastic at the working temperature.", "MPa", "R_e"),
            optional(
                "shear_strength",
                "Shear strength of the plastic. Left out, it is the yield strength over √3.",
                "MPa",
                "τ_B",
            ),
            Param(
                "thread_friction",
                "Friction coefficient in the thread.",
                symbol="μ_t",
                default=0.3,
                default_reason="steel on dry plastic",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "head_friction",
                "Friction coefficient under the head.",
                symbol="μ_h",
                default=0.2,
                default_reason="steel on plastic or metal",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "forming_turns",
                "Turns of the screw tip that press the thread into the plastic.",
                symbol="z_f",
                default=1.0,
                default_reason="short tip",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            optional(
                "tightening_torque",
                "Tightening torque. Left out, it is set between forming and stripping torque.",
                "N*m",
                "T_A",
            ),
            Param(
                "torque_share",
                "Where the tightening torque lies between forming (0) and stripping (1).",
                symbol="k_T",
                default=0.5,
                default_reason="middle of the window",
                hard_min=0.05,
                hard_max=0.95,
            ),
            Param(
                "relaxation",
                "Clamp force lost by creep during the life.",
                unit="percent",
                symbol="q_r",
                default=50.0,
                default_reason="plastic under steady load, assumed",
                hard_min=0.0,
                hard_max=99.0,
            ),
            optional("working_load", "Load that pulls on the screw in use.", "N", "F_B"),
        ),
        outputs=(
            Output("tightening_torque_used", "Tightening torque.", "N*m", "T_u"),
            Output("forming_torque", "Torque that forms the thread.", "N*m", "T_f"),
            Output("stripping_torque", "Torque at which the thread in the plastic is torn out.", "N*m", "T_s"),
            Output("torque_ratio", "Stripping over forming torque.", "1", "r_T"),
            Output("stripping_safety", "Stripping over tightening torque.", "1", "S_T"),
            Output("clamp_force", "Clamp force after tightening.", "N", "F_V"),
            Output("lasting_clamp_force", "Clamp force after relaxation.", "N", "F_K"),
            Output("pull_out_force", "Force that pulls the screw out.", "N", "F_s"),
            Output("pull_out_safety", "This force over the working load.", "1", "S_F"),
            Output("thread_shear", "Shear stress in the plastic at the thread.", "MPa", "τ"),
            Output("flank_pressure", "Pressure on the flanks.", "MPa", "p_f"),
            Output("head_pressure", "Pressure under the head.", "MPa", "p_h"),
            Output("hoop_stress", "Hoop stress at the inside of the boss.", "MPa", "σ_t"),
            Output("core_stress", "Tensile stress in the core of the screw.", "MPa", "σ_k"),
            Output("loosening_torque", "Torque that loosens the screw after relaxation.", "N*m", "T_L"),
            Output("engaged_turns", "Turns of the thread that carry.", "1", "z"),
            Output("thread_cover", "Depth of the thread in the plastic over its full depth.", "percent", "q_d"),
            Output("torque_arm", "Torque over clamp force.", "mm", "K_T"),
        ),
        formulas=(
            "d_2 = (d + d_b)/2, r_h = (d_h³ − d_c³)/[3·(d_h² − d_c²)], F_s = π·d·l_e·τ_B",
            "K_T = P/(2·π) + μ_t·d_2/[2·cos(α/2)] + μ_h·r_h",
            "T_f = R_e·A_f·[μ_t + P/(π·d_2)]·d_2/2, A_f = (d − d_b)·π·d_2·z_f/cos(α/2)",
            "T_s = T_f + F_s·K_T, T_u = T_f + k_T·(T_s − T_f), F_V = (T_u − T_f)/K_T",
            "F_K = F_V·(1 − q_r), T_L = F_K·(K_T − P/π)",
            "p_t = F_V·tan(α/2)/(π·d_2·l_e), σ_t = p_t·(D² + d_2²)/(D² − d_2²)",
            "τ = F_V/(π·d·l_e), p_f = 4·F_V·P/[π·(d² − d_b²)·l_e], p_h = 4·F_V/[π·(d_h² − d_c²)]",
        ),
        assumptions=(
            "All engaged turns carry the same load, and the plastic shears on the outer diameter of the thread.",
            "The forming torque stays while the screw is tightened.",
            "The hole is round and has no draft.",
        ),
        limitations=(
            "Forming and stripping torque of real screws scatter widely with material, moisture, speed and heat. Always confirm them with screwing tests.",
            "Weld lines and sharp corners in the boss lower its strength.",
            "Repeated screwing wears the thread and lowers the stripping torque.",
        ),
        sources=(SCREW, FORMING),
        related=("mechanical/M-8310", "mechanical/M-8307", "mechanical/M-8305"),
        formula=_formula,
    )
)
