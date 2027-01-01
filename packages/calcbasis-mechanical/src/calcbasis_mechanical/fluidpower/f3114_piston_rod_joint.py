"""mechanical/F-3114 — piston held on the rod by a shoulder and a nut."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import BORE, ROD, ROD_FITS
from ._oil import positive
from .f3109_cylinder_head_thread import PROFILE

CALC_ID = "mechanical/F-3114"

JOINT = Source(
    title="CalcBasis derivation: piston between the shoulder of the rod and a nut",
    license_status="own_derivation",
    note="Pulling in, the pressure on the ring area pushes the piston against the nut; pushing out, the pressure on the piston "
    "presses it against the shoulder.",
)


def _formula(v, ctx):
    bore, rod, spigot = v["bore_diameter"], v["rod_diameter"], v["spigot_diameter"]
    major, pitch = v["thread_diameter"], v["thread_pitch"]
    core = major - 1.2269 * pitch
    if not core > 0.0 or major > spigot or spigot >= rod:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the sizes must fall from the rod to the spigot to the thread. No result is returned.",
            hint="thread_diameter must not be larger than spigot_diameter, and that must be smaller than rod_diameter.",
        )
    quarter = math.pi / 4.0
    pull = v["retract_pressure"] / 10.0 * quarter * (bore**2 - rod**2)  # N
    push = v["extend_pressure"] / 10.0 * quarter * (bore**2 - spigot**2)
    tension = pull / (quarter * core**2)
    minor = major - 1.0825 * pitch
    shear = pull / (0.75 * math.pi * minor * v["engaged_length"])
    contact = push / (quarter * (rod**2 - spigot**2))
    out = {
        "pull_force": pull / 1000.0,
        "push_force": push / 1000.0,
        "thread_stress": tension,
        "thread_shear": shear,
        "shoulder_pressure": contact,
        "least_preload": pull / 1000.0,
    }
    strength = v["rod_yield"]
    if strength is not None:
        piston = v["piston_yield"] if v["piston_yield"] is not None else strength
        used = {
            "thread_safety": tension / strength,
            "thread_shear_safety": math.sqrt(3.0) * shear / strength,
            "shoulder_safety": contact / min(strength, piston),
        }
        for name, share in used.items():
            if share > 0.0:
                out[name] = 1.0 / share
        if max(used.values()) > 1.0 + 1e-9:
            ctx.warn("joint_yields", "One of the stresses is above the yield strength: see the safeties.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Piston on the rod: thread, nut and shoulder strength",
        version="1.0.0",
        summary=(
            "Strength of the joint between piston and rod of a hydraulic cylinder: tension in the rod thread when "
            "it pulls, shear in the thread, pressure on the shoulder when it pushes, and the preload that keeps "
            "the piston from moving."
        ),
        keywords=(
            "piston to rod joint",
            "piston nut thread stress",
            "rod shoulder bearing pressure",
            "piston nut preload",
            "piston comes loose",
            "活塞与活塞杆连接",
            "活塞螺母",
            "杆端螺纹拉应力",
            "轴肩压应力",
            "活塞松动",
        ),
        inputs=(
            BORE,
            ROD,
            positive("spigot_diameter", "Diameter of the rod inside the piston.", "mm", "d_Z"),
            positive(
                "thread_diameter",
                "Nominal (major) diameter of the metric thread for the nut.",
                "mm",
                "d_G",
                metric_thread=True,
                thread_pitch_input="thread_pitch",
            ),
            positive("thread_pitch", "Pitch.", "mm", "P"),
            positive("engaged_length", "Length over which nut and rod thread carry.", "mm", "l_G"),
            positive("retract_pressure", "Highest pressure on the rod side.", "bar", "p_2"),
            positive("extend_pressure", "Highest pressure on the piston side.", "bar", "p_1"),
            positive("rod_yield", "Yield strength of the rod, to get the safeties.", "MPa", "R_e", required=False),
            positive(
                "piston_yield",
                "Yield strength of the piston; without it that of the rod is used.",
                "MPa",
                "R_K",
                required=False,
            ),
        ),
        checks=(ROD_FITS,),
        outputs=(
            Output("thread_stress", "Tension in the core of the rod thread.", "MPa", "σ_z"),
            Output("thread_shear", "Mean shear stress in the rod thread.", "MPa", "τ_e"),
            Output("shoulder_pressure", "Pressure between piston and shoulder.", "MPa", "p_c"),
            Output("pull_force", "Force on the nut when the cylinder pulls.", "kN", "F_z"),
            Output("push_force", "Force on the shoulder when it pushes.", "kN", "F_D"),
            Output("least_preload", "Preload of the nut that keeps the piston on the shoulder.", "kN", "F_V"),
            Output("thread_safety", "Yield strength over the tension.", "1", "S_F"),
            Output("thread_shear_safety", "Safety of the rod thread against shear.", "1", "S_G"),
            Output("shoulder_safety", "Smaller yield strength over the pressure on the shoulder.", "1", "S_c"),
        ),
        formulas=(
            "F_z = p_2·π/4·(D² − d²), F_D = p_1·π/4·(D² − d_Z²)",
            "d_3 = d_G − 1.2269·P, D_1 = d_G − 1.0825·P",
            "σ_z = 4·F_z/(π·d_3²), τ_e = F_z/(0.75·π·D_1·l_G)",
            "p_c = 4·F_D/[π·(d² − d_Z²)]",
            "F_V = F_z",
            "S_F = R_e/σ_z, S_G = R_e/(√3·τ_e), S_c = min(R_e, R_K)/p_c",
        ),
        assumptions=(
            ("The nut and the shoulder carry evenly, and the piston is sealed on the spigot."),
            ("Metric thread with the 60° basic profile."),
        ),
        limitations=(
            ("The preload adds to the tension while the nut is tightened: check the thread with that force too."),
            ("For many load cycles the notch at the last thread and at the shoulder decides, not the yield strength."),
            ("The rod itself is checked in mechanical/F-3113."),
        ),
        sources=(
            JOINT,
            PROFILE,
        ),
        related=(
            "mechanical/F-3113",
            "mechanical/F-3109",
            "mechanical/F-3002",
        ),
        formula=_formula,
    )
)
