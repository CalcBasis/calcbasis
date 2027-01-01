"""mechanical/F-3109 — threaded joint between barrel and head."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import BORE
from ._oil import positive

CALC_ID = "mechanical/F-3109"

HEAD_THREAD = Source(
    title="CalcBasis derivation: barrel and thread under the pressure force on the head",
    license_status="own_derivation",
    note="Tension in the barrel behind the thread and shear along the engaged thread. The widths 3/4·P at the minor and "
    "7/8·P at the major diameter follow from the 60° basic profile; the shear strength is that of the distortion energy "
    "hypothesis, 1/√3 of the yield strength.",
)
PROFILE = Source(
    title="ISO 68-1, ISO general purpose screw threads — Basic profile — Part 1: Metric screw threads",
    publisher="ISO",
    license_status="method_cited",
    note="Basic profile only: minor diameter D − 1.0825·P, and root of an external thread D − 1.2269·P.",
)


def _formula(v, ctx):
    bore, outer = v["bore_diameter"], v["barrel_outer_diameter"]
    major, pitch, engaged = v["thread_diameter"], v["thread_pitch"], v["engaged_length"]
    minor, root = major - 1.25 * math.sqrt(0.75) * pitch, major - 17.0 / 12.0 * math.sqrt(0.75) * pitch
    seal = bore if v["seal_diameter"] is None else v["seal_diameter"]
    force = v["pressure"] / 10.0 * math.pi / 4.0 * seal**2  # N
    if v["thread_position"] == "inside":
        area = math.pi / 4.0 * (outer**2 - major**2)
    else:
        area = math.pi / 4.0 * (root**2 - bore**2) if root > bore else 0.0
    if area <= 0.0 or minor <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the thread leaves no wall of the barrel. No result is returned.",
            hint="A thread inside must be smaller than the outer diameter; a thread outside must lie well above the bore.",
        )
    # the external thread shears at the minor diameter, the internal one at the major diameter
    external = math.pi * minor * 0.75 * engaged
    internal = math.pi * major * 0.875 * engaged
    out = {
        "pressure_force": force / 1000.0,
        "barrel_stress": force / area,
        "external_shear": force / external,
        "internal_shear": force / internal,
        "barrel_area": area,
    }
    if v["barrel_yield"] is not None:
        head = v["barrel_yield"] if v["head_yield"] is None else v["head_yield"]
        inside = v["thread_position"] == "inside"
        shear = 1.0 / math.sqrt(3.0)
        ext_yield, int_yield = (head, v["barrel_yield"]) if inside else (v["barrel_yield"], head)
        thread = min(shear * ext_yield / out["external_shear"], shear * int_yield / out["internal_shear"])
        out["barrel_safety"] = v["barrel_yield"] / out["barrel_stress"]
        out["thread_safety"] = thread
        out["length_for_equal_strength"] = engaged * out["barrel_safety"] / thread
        if min(out["barrel_safety"], thread) < 1.0 - 1e-9:
            ctx.warn("joint_yields", "The joint yields at this pressure.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cylinder head screwed to the barrel: thread and barrel stress",
        version="1.0.0",
        summary=(
            "Stress in the barrel of a hydraulic cylinder behind the thread of its head, shear in the engaged "
            "thread of head and barrel, both safeties against yield, and the thread length that makes the thread "
            "as strong as the barrel."
        ),
        keywords=(
            "threaded cylinder head",
            "gland thread strength",
            "barrel thread stress",
            "screwed gland",
            "thread engagement cylinder",
            "缸盖螺纹连接",
            "缸筒螺纹强度",
            "导向套螺纹",
            "螺纹连接缸盖",
            "旋合长度 缸筒",
        ),
        inputs=(
            BORE,
            positive("barrel_outer_diameter", "Outer diameter of the barrel.", "mm", "D_a"),
            positive("pressure", "Highest gauge pressure, also from peaks.", "bar", "p"),
            Param(
                "thread_position",
                "inside: thread in the bore of the barrel. outside: thread on the barrel.",
                kind="choice",
                choices=("inside", "outside"),
            ),
            positive(
                "thread_diameter",
                "Nominal (major) diameter of the metric thread.",
                "mm",
                "D_G",
                metric_thread=True,
                thread_pitch_input="thread_pitch",
            ),
            positive("thread_pitch", "Pitch.", "mm", "P"),
            positive("engaged_length", "Length over which both threads carry.", "mm", "l_G"),
            positive(
                "seal_diameter",
                "Diameter of the seal of the head; without it the bore is used.",
                "mm",
                "D_s",
                required=False,
            ),
            positive(
                "barrel_yield", "Yield strength of the barrel, to get the safeties.", "MPa", "R_e", required=False
            ),
            positive(
                "head_yield",
                "Yield strength of the head; without it that of the barrel is used.",
                "MPa",
                "R_K",
                required=False,
            ),
        ),
        outputs=(
            Output("barrel_stress", "Tension in the barrel behind the thread.", "MPa", "σ_z"),
            Output("external_shear", "Mean shear stress in the external thread.", "MPa", "τ_e"),
            Output("internal_shear", "Mean shear stress in the internal thread.", "MPa", "τ_i"),
            Output("barrel_safety", "Yield strength of the barrel over its stress.", "1", "S_B"),
            Output("thread_safety", "Smaller safety of the two threads against shear.", "1", "S_G"),
            Output(
                "length_for_equal_strength",
                "Engaged length at which thread and barrel are equally strong.",
                "mm",
                "l_g",
            ),
            Output("pressure_force", "Force on the head.", "kN", "F"),
            Output("barrel_area", "Section of the barrel behind the thread.", "mm**2", "A_z", intermediate=True),
        ),
        formulas=(
            "F = p·π·D_s²/4, with D_s = D where none is given",
            "D_1 = D_G − 1.0825·P, d_3 = D_G − 1.2269·P",
            "inside: A_z = π·(D_a² − D_G²)/4; outside: A_z = π·(d_3² − D²)/4",
            "σ_z = F/A_z",
            "τ_e = F/(0.75·π·D_1·l_G), τ_i = F/(0.875·π·D_G·l_G)",
            "S_B = R_e/σ_z, S_G = min[R_ext/(√3·τ_e), R_int/(√3·τ_i)]",
            "l_g = l_G·S_B/S_G",
        ),
        assumptions=(
            ("The force spreads evenly over all engaged threads."),
            ("Metric thread with the 60° basic profile, without clearance."),
        ),
        limitations=(
            (
                "The first threads carry more than the mean: keep the engaged length short of one thread diameter "
                "and leave a good reserve."
            ),
            ("The notch at the last thread, the hoop stress next to it and the tightening torque are not included."),
            ("For alternating pressure the notch decides, not the yield strength."),
        ),
        sources=(
            HEAD_THREAD,
            PROFILE,
        ),
        related=(
            "mechanical/F-3102",
            "mechanical/F-3111",
            "mechanical/F-3108",
            "mechanical/F-3113",
        ),
        formula=_formula,
    )
)
