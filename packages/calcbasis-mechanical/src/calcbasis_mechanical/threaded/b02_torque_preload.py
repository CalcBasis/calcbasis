"""mechanical/B-02 — tightening torque and preload (short and long form)."""

from __future__ import annotations

from dataclasses import replace

from calcbasis import Calculation, Check, Output, Param, Source, register

from ._common import (
    ISO_68_1,
    MACHINE_DESIGN_TEXTS,
    NASA_RP_1228,
    NASA_STD_5020,
    VDI_2230,
    pitch_diameter,
    pitch_plausible,
    resolve_pitch,
    torque_lever_arms,
)

MOTOSH = Source(
    title="N. Motosh, Development of Design Charts for Bolts Preloaded up to the Plastic Range, "
    "Journal of Engineering for Industry 98(3)",
    publisher="ASME",
    year=1976,
    license_status="method_cited",
    note="Three-term torque equation (pitch, thread friction, bearing friction). Equation cited, restated in our own words.",
)
ISO_16047 = Source(
    title="ISO 16047, Fasteners — Torque/clamp force testing",
    publisher="ISO",
    license_status="method_cited",
    note="Uses the same three-term relation between tightening torque and clamp force. Method cited; text not reproduced.",
)

_SCATTER_NOTE = (
    "Friction varies from joint to joint, so the preload actually reached by torque control scatters widely "
    "around this value. Evaluate the minimum and maximum friction you expect, not just one value."
)


def _exactly_one_of_torque_preload(v) -> bool:
    return (v.get("torque") is None) != (v.get("preload") is None)


_ONE_OF = Check(
    "torque_xor_preload",
    "hard",
    'give exactly one of "torque" or "preload"; the other one is calculated',
    _exactly_one_of_torque_preload,
    hint='To find the preload from a tightening torque pass only "torque". '
    'To find the tightening torque for a target preload pass only "preload".',
)

_TORQUE = Param(
    "torque",
    "Tightening torque T applied to the nut or head. Give either this or preload.",
    unit="N*m",
    symbol="T",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
_PRELOAD = Param(
    "preload",
    "Bolt preload (clamp force) F. Give either this or torque.",
    unit="N",
    symbol="F",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)
_DIAMETER = Param(
    "nominal_diameter",
    "Nominal (major) thread diameter d, for example 12 mm for M12.",
    unit="mm",
    symbol="d",
    hard_min=0.0,
    hard_min_exclusive=True,
    metric_thread=True,
)


# --------------------------------------------------------------------------- short form


def _short(v, ctx):
    d = v["nominal_diameter"]
    k = v["nut_factor"]
    if v["torque"] is not None:
        torque = v["torque"]
        preload = torque * 1000.0 / (k * d)
    else:
        preload = v["preload"]
        torque = k * preload * d / 1000.0
    ctx.warn(
        "preload_scatter",
        "A nut factor gives the nominal preload only. Under torque control the preload of single bolts scatters: "
        "NASA-STD-5020 allows for ±25 % with lubricated and ±35 % with unlubricated or as-received fasteners. "
        "For the lowest and highest preload use mechanical/B-52 or, from friction values, mechanical/B-03.",
    )
    return {"torque": torque, "preload": preload}


register(
    Calculation(
        id="mechanical/B-02-short",
        name="Bolt torque–preload with a nut factor K (short form)",
        version="1.0.1",
        summary=(
            "Relates tightening torque and bolt preload with a single experimental nut factor K: T = K·F·d. "
            "Use when only an overall nut factor is known. Works in both directions (torque → preload or "
            "preload → torque). If thread and bearing friction coefficients are known separately, "
            "use mechanical/B-02-long instead."
        ),
        keywords=(
            "torque",
            "preload",
            "clamp force",
            "nut factor",
            "K factor",
            "tightening",
            "bolt",
            "拧紧力矩",
            "预紧力",
            "扭矩系数",
        ),  # fmt: skip
        inputs=(
            _DIAMETER,
            Param(
                "nut_factor",
                "Nut factor (torque coefficient) K. It lumps thread friction, bearing friction and thread "
                "geometry and depends strongly on finish and lubrication. There is no safe default: "
                "take it from tests or supplier data for the actual fastener condition.",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.08,
                soft_max=0.35,
                range_reason="Nut factors of real fasteners usually lie between about 0.08 (well lubricated) and 0.35 (dry or galled).",
            ),
            _TORQUE,
            _PRELOAD,
        ),
        checks=(_ONE_OF,),
        outputs=(
            Output("torque", "Tightening torque T.", "N*m", "T"),
            Output("preload", "Bolt preload F.", "N", "F"),
        ),
        formulas=("T = K · F · d",),
        assumptions=(
            "K is constant and was determined for the same thread size, finish and lubrication.",
            _SCATTER_NOTE,
        ),
        limitations=(
            "Does not separate thread and bearing friction; cannot predict the effect of changing only one of them.",
            "Elastic tightening only; not valid for yield-controlled or angle-controlled tightening.",
        ),
        sources=(NASA_RP_1228, NASA_STD_5020, MACHINE_DESIGN_TEXTS),
        related=("mechanical/B-02-long", "mechanical/B-05", "mechanical/B-03", "mechanical/B-52"),
        formula=_short,
    )
)


# ---------------------------------------------------------------------------- long form


def _long(v, ctx):
    d = v["nominal_diameter"]
    pitch = resolve_pitch(d, v["pitch"], ctx)
    d2 = pitch_diameter(d, pitch)
    d_km = (v["bearing_outer_diameter"] + v["hole_diameter"]) / 2.0

    # Torque per unit preload, in mm (lever arms).
    arm_pitch, arm_thread, arm_bearing = torque_lever_arms(d2, pitch, v["thread_friction"], v["bearing_friction"], d_km)
    arm_total = arm_pitch + arm_thread + arm_bearing

    if v["torque"] is not None:
        torque = v["torque"]
        preload = torque * 1000.0 / arm_total
    else:
        preload = v["preload"]
        torque = preload * arm_total / 1000.0

    return {
        "torque": torque,
        "preload": preload,
        "pitch": pitch,
        "pitch_diameter": d2,
        "bearing_mean_diameter": d_km,
        "torque_pitch": preload * arm_pitch / 1000.0,
        "torque_thread_friction": preload * arm_thread / 1000.0,
        "torque_bearing_friction": preload * arm_bearing / 1000.0,
        "thread_torque": preload * (arm_pitch + arm_thread) / 1000.0,
        "equivalent_nut_factor": arm_total / d,
    }


_FRICTION_RANGE = dict(
    hard_min=0.0,
    hard_min_exclusive=True,
    hard_max=1.0,
    soft_min=0.04,
    soft_max=0.40,
    range_reason="Friction coefficients of fastener surfaces usually lie between about 0.04 and 0.40.",
)

register(
    Calculation(
        id="mechanical/B-02-long",
        name="Bolt torque–preload with separate thread and bearing friction (long form)",
        version="1.0.0",
        summary=(
            "Relates tightening torque and bolt preload for ISO metric threads using separate friction "
            "coefficients in the thread and under the head or nut. Splits the torque into the part that "
            "stretches the bolt (pitch), thread friction and bearing friction, and returns the equivalent "
            "nut factor K. Works in both directions (torque → preload or preload → torque)."
        ),
        keywords=(
            "torque",
            "preload",
            "clamp force",
            "friction",
            "thread friction",
            "bearing friction",
            "under-head friction",
            "tightening",
            "bolt",
            "nut factor",
            "拧紧力矩",
            "预紧力",
            "摩擦系数",
        ),  # fmt: skip
        inputs=(
            replace(_DIAMETER, thread_pitch_input="pitch"),
            Param(
                "pitch",
                "Thread pitch P. Optional: defaults to the ISO coarse pitch for standard sizes.",
                unit="mm",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thread_friction",
                "Coefficient of friction in the thread μ_th. No default: it depends on coating and lubrication.",
                symbol="μ_th",
                **_FRICTION_RANGE,
            ),
            Param(
                "bearing_friction",
                "Coefficient of friction under the turned head or nut μ_b. No default: it depends on coating and lubrication.",
                symbol="μ_b",
                **_FRICTION_RANGE,
            ),
            Param(
                "bearing_outer_diameter",
                "Outer diameter of the bearing surface under the turned head or nut d_w "
                "(for a hexagon head roughly the width across flats; use the washer-face diameter if known).",
                unit="mm",
                symbol="d_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hole_diameter",
                "Inner diameter of the bearing surface: the clearance-hole diameter d_h (or washer bore).",
                unit="mm",
                symbol="d_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _TORQUE,
            _PRELOAD,
        ),
        checks=(
            _ONE_OF,
            Check(
                "pitch_too_large",
                "hard",
                "pitch must not exceed 0.3 × nominal_diameter (no ISO metric thread is that coarse)",
                pitch_plausible,
                hint="Check that pitch and nominal_diameter are not swapped and that both carry the right unit.",
            ),
            Check(
                "bearing_annulus",
                "hard",
                "bearing_outer_diameter must be larger than hole_diameter (the bearing surface is an annulus)",
                lambda v: v["bearing_outer_diameter"] > v["hole_diameter"],
                hint="d_w is the outside of the contact ring under the head or nut, d_h the hole it sits over.",
            ),
            Check(
                "hole_smaller_than_bolt",
                "hard",
                "hole_diameter must not be smaller than nominal_diameter (the bolt has to pass through)",
                lambda v: v["hole_diameter"] >= v["nominal_diameter"],
                hint="Use the clearance-hole diameter, for example 13.5 mm for M12 medium fit.",
            ),
            Check(
                "bearing_surface_unusually_large",
                "soft",
                "bearing_outer_diameter is more than 3 × nominal_diameter, which is unusual for a head, nut or washer.",
                lambda v: v["bearing_outer_diameter"] <= 3.0 * v["nominal_diameter"],
                hint="Confirm d_w is the contact diameter under the turned element, not a plate or flange dimension.",
            ),
        ),
        outputs=(
            Output("torque", "Tightening torque T.", "N*m", "T"),
            Output("preload", "Bolt preload F.", "N", "F"),
            Output("equivalent_nut_factor", "Equivalent nut factor K = T / (F·d).", "1", "K"),
            Output(
                "thread_torque",
                "Torque carried by the thread (pitch + thread friction). This twists the bolt shank; "
                "pass it to mechanical/B-05 for the as-tightened equivalent stress.",
                "N*m",
                "M_th",
            ),
            Output("torque_pitch", "Torque share that stretches the bolt.", "N*m", intermediate=True),
            Output("torque_thread_friction", "Torque share lost to thread friction.", "N*m", intermediate=True),
            Output("torque_bearing_friction", "Torque share lost to under-head friction.", "N*m", intermediate=True),
            Output("pitch", "Pitch used (given, or the ISO coarse default).", "mm", "P", intermediate=True),
            Output("pitch_diameter", "Basic pitch diameter d2.", "mm", "d2", intermediate=True),
            Output(
                "bearing_mean_diameter", "Mean bearing diameter D_km = (d_w + d_h)/2.", "mm", "D_km", intermediate=True
            ),
        ),
        formulas=(
            "T = F · [ P / (2π) + μ_th · d2 / (2 · cos 30°) + μ_b · D_km / 2 ]",
            "d2 = d − 0.649519 · P",
            "D_km = (d_w + d_h) / 2",
            "M_th = F · [ P / (2π) + μ_th · d2 / (2 · cos 30°) ]",
            "K = T / (F · d)",
        ),
        assumptions=(
            "ISO metric thread, 60° flank angle (half angle 30°).",
            "Small-lead-angle (linearised) form of the screw torque equation.",
            "Bearing friction acts at the mean bearing diameter D_km = (d_w + d_h)/2.",
            "Friction coefficients are constant during tightening.",
            _SCATTER_NOTE,
        ),
        limitations=(
            "Elastic tightening only; not valid for yield-controlled or angle-controlled tightening.",
            "No prevailing torque (locking elements) is included; add it to the torque separately.",
            "Not valid for non-60° threads (trapezoidal, buttress) without changing the flank angle.",
        ),
        sources=(MOTOSH, ISO_16047, VDI_2230, ISO_68_1),
        related=("mechanical/B-01", "mechanical/B-02-short", "mechanical/B-03", "mechanical/B-05"),
        formula=_long,
    )
)
