"""mechanical/B-51 — friction coefficients and nut factor from a torque/clamp-force test."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Check, Output, Param, register

from ._common import pitch_diameter, pitch_plausible, resolve_pitch, torque_lever_arms
from .b02_torque_preload import ISO_16047, MOTOSH


def _formula(v, ctx):
    d = v["nominal_diameter"]
    pitch = resolve_pitch(d, v["pitch"], ctx)
    d2 = pitch_diameter(d, pitch)
    d_km = (v["bearing_outer_diameter"] + v["hole_diameter"]) / 2.0
    force = v["clamp_force"]
    torque = v["torque"] * 1000.0  # N·mm
    # Lever arms per unit friction coefficient (mm).
    arm_pitch, arm_thread, arm_bearing = torque_lever_arms(d2, pitch, 1.0, 1.0, d_km)
    friction_arm = torque / force - arm_pitch
    if friction_arm <= 0.0:
        raise CalcError(
            "out_of_scope",
            "mechanical/B-51 does not apply to these inputs: the torque is not larger than the frictionless "
            "torque F · P / (2π) for this clamp force, so the friction would be zero or negative. No result is "
            "returned.",
            hint="Check the units of torque and clamp_force and that both belong to the same instant of the test.",
        )
    out = {
        "nut_factor": torque / (force * d),
        "total_friction": friction_arm / (arm_thread + arm_bearing),
        "pitch": pitch,
        "pitch_diameter": d2,
        "bearing_mean_diameter": d_km,
    }
    if out["total_friction"] > 0.5:
        ctx.warn(
            "friction_implausibly_high",
            f"The total friction coefficient comes out as {out['total_friction']:.2f}. Threaded fasteners "
            "rarely exceed 0.4 unless they gall: check the units of torque and clamp_force and that both "
            "belong to the same instant.",
        )
    if v["thread_torque"] is not None:
        thread_torque = v["thread_torque"] * 1000.0
        problems = []
        if thread_torque >= torque:
            problems.append("thread_torque is not smaller than torque")
        if thread_torque / force <= arm_pitch:
            problems.append("thread_torque is not larger than the frictionless torque F · P / (2π)")
        if problems:
            raise CalcError(
                "out_of_scope",
                "mechanical/B-51 does not apply to these inputs: " + "; ".join(problems) + ". No result is returned.",
                hint="thread_torque is the part of the tightening torque that passes through the thread; the rest "
                "is friction under the head or nut.",
                details={"violations": problems},
            )
        out["thread_friction"] = (thread_torque / force - arm_pitch) / arm_thread
        out["bearing_friction"] = (torque - thread_torque) / force / arm_bearing
    return out


register(
    Calculation(
        id="mechanical/B-51",
        name="Friction coefficients from a torque/clamp-force test",
        version="1.1.0",
        summary=(
            "Evaluates a tightening test in which torque and clamp force were measured together: returns the nut "
            "factor K and the total friction coefficient, and, when the thread torque was measured too, the "
            "friction coefficients of the thread and of the bearing face separately. These are the inputs of "
            "mechanical/B-02-short and B-02-long, so measured values can replace assumed ones. Uses the same "
            "three-term torque relation as B-02, inverted."
        ),
        keywords=(
            "torque tension test",
            "ISO 16047",
            "nut factor",
            "K factor",
            "friction coefficient",
            "thread friction",
            "bearing friction",
            "torque clamp force",
            "摩擦系数",
            "扭矩系数",
            "扭拉试验",
        ),  # fmt: skip
        inputs=(
            Param(
                "torque", "Tightening torque measured.", unit="N*m", symbol="T", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "clamp_force",
                "Clamp force (bolt tension) measured at the same instant.",
                unit="N",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nominal_diameter",
                "Nominal thread diameter d.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
                thread_pitch_input="pitch",
            ),
            Param(
                "pitch",
                "Thread pitch P. Optional for ISO coarse sizes: defaults to the ISO coarse pitch.",
                unit="mm",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_outer_diameter",
                "Outer diameter of the bearing face under the turned head or nut.",
                unit="mm",
                symbol="D_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hole_diameter",
                "Diameter of the clearance hole (inner diameter of the bearing face).",
                unit="mm",
                symbol="d_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thread_torque",
                "Part of the torque that passes through the thread, if it was measured. "
                "Optional: gives thread and bearing friction separately.",
                unit="N*m",
                symbol="T_th",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        checks=(
            Check(
                "pitch_too_large",
                "hard",
                "pitch is larger than 0.3 of the nominal diameter, which is not a fastener thread",
                pitch_plausible,
                hint="Check the pitch and its unit.",
            ),
            Check(
                "bearing_face",
                "hard",
                "bearing_outer_diameter must be larger than hole_diameter",
                lambda v: v["bearing_outer_diameter"] > v["hole_diameter"],
                hint="The bearing face is the ring between the hole and the outside of the head or nut face.",
            ),
        ),
        outputs=(
            Output("nut_factor", "K = T / (F · d).", "1", "K"),
            Output("total_friction", "Single coefficient for thread and bearing face together.", "1", "μ_tot"),
            Output("thread_friction", "Friction coefficient in the thread (needs thread_torque).", "1", "μ_th"),
            Output("bearing_friction", "Friction coefficient under the head or nut (needs thread_torque).", "1", "μ_b"),
            Output("pitch", "Pitch used.", "mm", "P", intermediate=True),
            Output("pitch_diameter", "Basic pitch diameter d_2.", "mm", "d_2", intermediate=True),
            Output("bearing_mean_diameter", "D_b = (D_o + d_h) / 2.", "mm", "D_b", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "K = T / (F · d)",
            "μ_tot = (T / F − P / (2π)) / (d_2 / (2 · cos 30°) + D_b / 2)",
            "μ_th = (T_th / F − P / (2π)) / (d_2 / (2 · cos 30°))",
            "μ_b = (T − T_th) / (F · D_b / 2),   D_b = (D_o + d_h) / 2",
        ),
        assumptions=(
            "60° thread with basic pitch diameter; uniform pressure on the bearing face, so friction acts at its "
            "mean diameter.",
            "Torque and clamp force are simultaneous readings in the elastic range.",
        ),
        limitations=(
            "One reading gives one value; friction scatters, so evaluate several specimens and use the range "
            "(mechanical/B-03).",
            "Prevailing torque of locking elements must be subtracted from the torque first.",
        ),
        sources=(ISO_16047, MOTOSH),
        related=("mechanical/B-02-short", "mechanical/B-02-long", "mechanical/B-03"),
        formula=_formula,
    )
)
