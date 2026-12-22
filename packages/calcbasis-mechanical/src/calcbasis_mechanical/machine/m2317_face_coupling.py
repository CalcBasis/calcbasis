"""mechanical/M-2317 — face coupling with radial teeth (Hirth coupling)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-2317"
TEETH = Source(
    title="Radial wedge teeth under torque and clamping force",
    license_status="own_derivation",
    note="On a flank that leans by half the tooth angle a tangential force F_t pushes the halves apart with F_t·tan θ, less with friction. The "
    "flanks of one side, all teeth together, have the area π·(D² − d²)/(8·sin θ), whatever the number of teeth, because the teeth get wider "
    "with the radius. Clamping loads both flanks of each tooth, the torque loads one and unloads the other.",
)


def _formula(v, ctx):
    outer, inner = v["outer_diameter"], v["inner_diameter"]
    if inner >= outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there are no teeth between {inner:g} and {outer:g} mm.",
            hint="inner_diameter has to be below outer_diameter.",
        )
    teeth = whole(CALC_ID, v["tooth_count"], "the number of teeth", 3)
    lean = math.radians(v["tooth_angle"]) / 2.0
    friction = math.atan(v["friction_coefficient"])
    mean = 2.0 / 3.0 * (outer**3 - inner**3) / (outer**2 - inner**2)
    tangential = 2.0 * v["torque"] * 1e3 / mean
    axial = tangential * math.tan(max(lean - friction, 0.0))
    needed = v["safety_factor"] * axial
    clamp = v["clamping_force"] * 1e3 if v["clamping_force"] is not None else needed
    share = v["contact_share"] / 100.0
    area = share * math.pi * (outer**2 - inner**2) / (8.0 * math.sin(lean))
    driving = (clamp / math.sin(lean) + tangential / math.cos(lean)) / 2.0
    idle = (clamp / math.sin(lean) - tangential / math.cos(lean)) / 2.0
    if idle < 0.0:  # held by friction or open
        driving, idle = tangential / math.cos(lean), 0.0
    out = {
        "axial_force": axial / 1e3,
        "needed_clamping": needed / 1e3,
        "flank_pressure": driving / area,
        "idle_flank_pressure": idle / area,
        "tangential_force": tangential / 1e3,
        "mean_diameter": mean,
        "root_shear": tangential / (math.pi / 4.0 * (outer**2 - inner**2)),
        "tooth_height": math.pi * outer / teeth / 2.0 / math.tan(lean),
    }
    if axial > 0.0:
        out["opening_safety"] = clamp / axial
        if clamp < axial * (1.0 - 1e-9):
            ctx.warn("opens", "The torque pushes the halves apart. Tighten the screws more.")
    else:
        ctx.warn(
            "friction_holds", "The teeth are so steep that friction alone keeps the halves together. Do not rely on it."
        )
    if v["bolt_count"] is not None:
        out["bolt_force"] = clamp / 1e3 / whole(CALC_ID, v["bolt_count"], "the number of screws", 1)
    if v["allowable_pressure"] is not None:
        out["utilization"] = 100.0 * out["flank_pressure"] / v["allowable_pressure"]
        if out["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", "The flanks are pressed too hard.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hirth face coupling: clamping force and flank pressure",
        version="1.0.0",
        summary="Axial force with which the torque pushes a face coupling with radial teeth apart, the clamping force it needs, the pressure on "
        "the flanks and the shear in the tooth roots.",
        keywords=(
            "hirth coupling",
            "hirth joint",
            "face spline",
            "face gear coupling",
            "radial teeth coupling",
            "curvic coupling",
            "端面齿",
            "端齿盘",
            "鼠牙盘",
            "端面花键",
            "赫斯齿",
            "端面齿联轴器",
        ),
        inputs=(
            positive("torque", "Largest torque.", "N*m", "T"),
            positive("outer_diameter", "Outer diameter of the teeth.", "mm", "D"),
            positive("inner_diameter", "Inner diameter of the teeth.", "mm", "d"),
            positive("tooth_count", "Number of teeth.", None, "z"),
            Param(
                "tooth_angle",
                "Full angle between the two flanks of a tooth.",
                unit="deg",
                symbol="φ",
                default=60.0,
                default_reason="usual tooth angle",
                hard_min=10.0,
                hard_max=150.0,
            ),
            positive(
                "contact_share",
                "Share of the flanks that really touches, from the grinding and the contact pattern.",
                "percent",
                "η",
                hard_max=100.0,
            ),
            optional(
                "clamping_force",
                "Clamping force of all screws together. Left out: the force that is needed.",
                "kN",
                "F_V",
            ),
            Param(
                "friction_coefficient",
                "Friction coefficient on the flanks that helps against opening.",
                symbol="μ",
                default=0.0,
                default_reason="friction not counted, safe side",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "safety_factor",
                "Wanted clamping force over opening force.",
                symbol="S",
                default=1.5,
                default_reason="common choice for steady torque",
                hard_min=1.0,
            ),
            optional("bolt_count", "Number of clamping screws.", None, "i"),
            optional("allowable_pressure", "Allowable pressure on the flanks.", "MPa", "p_zul"),
        ),
        outputs=(
            Output("needed_clamping", "Clamping force for the wanted safety.", "kN", "F_req"),
            Output("axial_force", "Force that pushes the halves apart.", "kN", "F_a"),
            Output("opening_safety", "Clamping force over opening force.", "1", "S_o"),
            Output("flank_pressure", "Pressure on the driving flanks.", "MPa", "p"),
            Output("idle_flank_pressure", "Pressure on the other flanks.", "MPa", "p_r"),
            Output("utilization", "Pressure over allowable pressure.", "percent", "U"),
            Output("root_shear", "Mean shear stress in the tooth roots.", "MPa", "τ"),
            Output("bolt_force", "Clamping force of each screw.", "kN", "F_b"),
            Output("tangential_force", "Tangential force at the mean diameter.", "kN", "F_t"),
            Output("mean_diameter", "Diameter at which even pressure acts.", "mm", "d_m"),
            Output("tooth_height", "Height of the full tooth at the outside.", "mm", "h"),
        ),
        formulas=(
            "θ = φ/2, d_m = (2/3)·(D³ − d³)/(D² − d²), F_t = 2·T/d_m",
            "F_a = F_t·tan(θ − arctan μ), F_req = S·F_a, S_o = F_V/F_a",
            "A = η·π·(D² − d²)/(8·sin θ)",
            "p = (F_V/sin θ + F_t/cos θ)/(2·A), p_r = (F_V/sin θ − F_t/cos θ)/(2·A) ≥ 0",
            "τ = 4·F_t/[π·(D² − d²)], h = π·D/(2·z·tan θ), F_b = F_V/i",
        ),
        assumptions=(
            "All teeth carry equally and the pressure is even over the flanks.",
            "The tooth tips do not touch the opposite roots.",
        ),
        limitations=(
            "Bending moments open one side of the coupling first; they are not included.",
            "Fatigue of the tooth roots needs the root radius and a notch factor.",
        ),
        sources=(TEETH,),
        related=("mechanical/M-2307", "mechanical/M-7001", "mechanical/M-7003"),
        formula=_formula,
    )
)
