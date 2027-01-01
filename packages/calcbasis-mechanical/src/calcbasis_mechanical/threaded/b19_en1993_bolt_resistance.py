"""mechanical/B-19 — design resistances of one bolt to EN 1993-1-8."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from .b18_tension_shear import EN_1993_1_8

CLASSES = ("4.6", "4.8", "5.6", "5.8", "6.8", "8.8", "10.9")
# Classes for which the shear factor is 0.6 when the threads are in the shear plane; 0.5 for the others.
_ALPHA_06 = ("4.6", "5.6", "8.8")
_PRELOADABLE = ("8.8", "10.9")


def _formula(v, ctx):
    grade = v["property_class"]
    f_ub = 100.0 * int(grade.split(".")[0])
    d, a_s, gamma = v["bolt_diameter"], v["stress_area"], v["partial_factor"]
    gross = math.pi * d * d / 4.0
    if a_s > gross:
        ctx.warn(
            "stress_area_above_shank_area",
            f"The stress area of {a_s:g} mm² is larger than the shank area of a {d:g} mm bolt "
            f"({gross:.1f} mm²). Check the two inputs.",
        )
    if v["shear_plane"] == "threads":
        alpha_v, area = (0.6 if grade in _ALPHA_06 else 0.5), a_s
    else:
        alpha_v, area = 0.6, gross
    k2 = 0.63 if v["head_type"] == "countersunk" else 0.9
    planes = v["shear_planes"]
    shear = planes * alpha_v * f_ub * area / gamma
    tension = k2 * f_ub * a_s / gamma
    out = {
        "shear_resistance": shear,
        "tension_resistance": tension,
        "shear_factor": alpha_v,
        "ultimate_strength": f_ub,
        "shear_area": area,
    }
    if v["slip_factor"] is not None and grade not in _PRELOADABLE:
        ctx.warn(
            "class_not_for_preloading",
            f"No slip resistance is given: EN 1993-1-8, 3.1.2(1) and 3.9.1, allows only bolts of class 8.8 and 10.9 to "
            f"be preloaded, and class {grade} is not one of them. Use class 8.8 or 10.9, or design the joint as "
            "bearing type (category A).",
        )
    elif v["slip_factor"] is not None:
        preload = 0.7 * f_ub * a_s
        out["preload_force"] = preload
        # Applied tension unloads the friction surfaces: only F_p,C − 0.8 · F_t,Ed clamps them.
        clamping = preload - 0.8 * (v["tension_force"] or 0.0)
        if clamping <= 0.0:
            clamping = 0.0
            ctx.warn(
                "no_slip_resistance",
                "The tension given is at least F_p,C / 0.8, so no clamping force is left between the friction "
                "surfaces and the slip resistance is zero.",
            )
        out["slip_resistance"] = (
            v["hole_factor"] * v["friction_surfaces"] * v["slip_factor"] * clamping / v["slip_partial_factor"]
        )
    ratios = []
    if v["shear_force"] is not None:
        out["shear_utilization"] = v["shear_force"] / shear
        ratios.append(out["shear_utilization"])
    if v["tension_force"] is not None:
        out["tension_utilization"] = v["tension_force"] / tension
        ratios.append(out["tension_utilization"])
    if len(ratios) == 2:
        out["combined_utilization"] = max(out["shear_utilization"] + out["tension_utilization"] / 1.4, ratios[1])
        ratios.append(out["combined_utilization"])
    if ratios and max(ratios) > 1.0:
        ctx.warn(
            "resistance_exceeded",
            f"The largest utilization is {max(ratios):.2f}: the bolt does not carry the design forces given.",
        )
    return out


register(
    Calculation(
        id="mechanical/B-19",
        name="Bolt design resistances in shear and tension (EN 1993-1-8)",
        version="1.3.0",
        summary=(
            "Design resistances of one bolt to Eurocode 3: shear resistance per bolt (threads or shank in the "
            "shear plane, one or more shear planes), tension resistance, and, when a slip factor is given, the "
            "preloading force and the slip resistance of a preloaded joint. With the design forces it also "
            "returns the utilizations and the combined shear-and-tension check. The bolt strength comes from "
            "the property class. Bearing on the plate and the hole spacing rules are in mechanical/B-21."
        ),
        keywords=(
            "Eurocode 3",
            "EN 1993-1-8",
            "bolt shear resistance",
            "bolt tension resistance",
            "Fv,Rd",
            "Ft,Rd",
            "slip resistance",
            "Fs,Rd",
            "preloaded bolt",
            "design resistance",
            "category A",
            "category C",
            "螺栓抗剪承载力",
            "螺栓抗拉承载力",
            "抗滑移",
            "欧洲规范",
        ),  # fmt: skip
        inputs=(
            Param("property_class", "Property class of the bolt. No default.", kind="choice", choices=CLASSES),
            Param(
                "bolt_diameter",
                "Nominal bolt diameter d.",
                unit="mm",
                symbol="d",
                hard_min=3.0,
                hard_max=100.0,
                soft_min=12.0,
                soft_max=36.0,
                range_reason="Structural bolting normally uses M12 to M36.",
                metric_thread=True,
            ),
            Param(
                "stress_area",
                "Tensile stress area of the thread, from mechanical/B-01.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_plane",
                "threads: the shear plane passes through the threaded part (uses A_s). shank: it passes through "
                "the unthreaded shank (uses the gross area). No default: it depends on the bolt length and the "
                "grip.",
                kind="choice",
                choices=("threads", "shank"),
            ),
            Param(
                "shear_planes",
                "Number of shear planes through the bolt.",
                symbol="n",
                default=1.0,
                default_reason="Single shear, the lower resistance.",
                hard_min=1.0,
                hard_max=6.0,
                whole=True,
            ),
            Param(
                "head_type",
                "standard, or countersunk (lower tension resistance).",
                kind="choice",
                choices=("standard", "countersunk"),
                default="standard",
                default_reason="Hexagon head bolts are the usual case.",
            ),
            Param(
                "partial_factor",
                "Partial factor γ_M2.",
                symbol="γ_M2",
                default=1.25,
                default_reason="Recommended value of EN 1993-1-8; the National Annex may set another.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "slip_factor",
                "Slip factor μ of the faying surfaces, from tests or from the surface class (preloaded joints "
                "with bolts of class 8.8 or 10.9 only).",
                symbol="μ",
                required=False,
                hard_min=0.05,
                hard_max=1.0,
                soft_min=0.2,
                soft_max=0.5,
                range_reason="Surface classes A to D give 0.5 to 0.2.",
            ),
            Param(
                "friction_surfaces",
                "Number of friction surfaces.",
                symbol="n_f",
                default=1.0,
                default_reason="One friction surface, the lower resistance.",
                hard_min=1.0,
                hard_max=6.0,
                whole=True,
            ),
            Param(
                "hole_factor",
                "Factor k_s for the hole type: 1.0 for normal holes, lower for oversized and slotted holes.",
                symbol="k_s",
                default=1.0,
                default_reason="Normal round holes.",
                hard_min=0.5,
                hard_max=1.0,
            ),
            Param(
                "slip_partial_factor",
                "Partial factor γ_M3 for slip at the ultimate limit state (use γ_M3,ser for a serviceability check).",
                symbol="γ_M3",
                default=1.25,
                default_reason="Recommended value of EN 1993-1-8 for the ultimate limit state.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "shear_force",
                "Design shear force on the bolt.",
                unit="N",
                symbol="F_v,Ed",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "tension_force",
                "Design tension in the bolt, including prying.",
                unit="N",
                symbol="F_t,Ed",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("shear_resistance", "Design shear resistance of the bolt, all shear planes.", "N", "F_v,Rd"),
            Output("tension_resistance", "Design tension resistance.", "N", "F_t,Rd"),
            Output(
                "slip_resistance",
                "Design slip resistance (when slip_factor is given, classes 8.8 and 10.9 only).",
                "N",
                "F_s,Rd",
            ),
            Output(
                "preload_force",
                "Design preloading force 0.7 · f_ub · A_s (when slip_factor is given, classes 8.8 and 10.9 only).",
                "N",
                "F_p,C",
            ),
            Output("shear_utilization", "F_v,Ed / F_v,Rd.", "1"),
            Output("tension_utilization", "F_t,Ed / F_t,Rd.", "1"),
            Output("combined_utilization", "max(F_v,Ed / F_v,Rd + F_t,Ed / (1.4 · F_t,Rd), F_t,Ed / F_t,Rd).", "1"),
            Output("shear_factor", "α_v used.", "1", "α_v", intermediate=True),
            Output("ultimate_strength", "Nominal f_ub of the property class.", "MPa", "f_ub", intermediate=True),
            Output("shear_area", "Area in the shear plane.", "mm**2", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "F_v,Rd = n · α_v · f_ub · A / γ_M2   (A = A_s through the threads, π·d²/4 through the shank)",
            "α_v = 0.6 for classes 4.6, 5.6, 8.8 and for the shank; 0.5 for 4.8, 5.8, 6.8, 10.9 through the threads",
            "F_t,Rd = k_2 · f_ub · A_s / γ_M2   (k_2 = 0.9; 0.63 countersunk)",
            "F_p,C = 0.7 · f_ub · A_s,   F_s,Rd = k_s · n_f · μ · (F_p,C − 0.8 · F_t,Ed) / γ_M3",
        ),
        assumptions=(
            "f_ub is the nominal value of the property class, as EN 1993-1-8 uses it.",
            "The slip resistance is for a joint without applied tension.",
        ),
        limitations=(
            "Bearing resistance, punching shear of the plate and block tearing are not included (bearing: "
            "mechanical/B-21).",
            "Only bolts of class 8.8 and 10.9 may be preloaded (3.1.2(1)). For the other classes no slip resistance is "
            "returned, also when a slip factor is given.",
            "Long joints, packing plates and injection bolts are not covered.",
            "The slip resistance is reduced for tension_force when it is given; that force is taken as the design "
            "tension at the limit state being checked (ultimate for category C, serviceability for category B "
            "with its own partial factor).",
            "Prying forces must already be in tension_force.",
        ),
        sources=(EN_1993_1_8,),
        related=("mechanical/B-01", "mechanical/B-12", "mechanical/B-18", "mechanical/B-21"),
        formula=_formula,
    )
)
