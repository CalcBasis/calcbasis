"""mechanical/Y-4201 — clamping force of a lathe chuck."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SCHUNK, STATICS, need, reject_unused

CALC_ID = "mechanical/Y-4201"


_CUT = ("cutting_force", "cutting_diameter", "grip_diameter", "friction")


def _formula(v, ctx):
    grip = v["machining_grip"]
    if grip is None:
        need(CALC_ID, v, _CUT, "the force without machining_grip")
        around = v["cutting_force"] * v["cutting_diameter"] / v["grip_diameter"]
        grip = math.hypot(around, v["axial_force"]) / v["friction"]
    else:
        reject_unused(CALC_ID, v, _CUT, "a given machining_grip")
        if v["axial_force"] > 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: axial_force is already part of machining_grip.",
                hint="Leave out one of them.",
            )
    working = v["force_safety"] * grip
    away = v["jaws"] * v["jaw_moment"] * (math.pi * v["speed"] / 30.0) ** 2
    still = v["clamping_safety"] * (working + (away if v["gripping"] == "outside" else -away))
    if still < working:
        # from inside the jaws press harder at speed; the work must still be held while it starts
        still = working
        ctx.warn(
            "standstill_governs", "The centrifugal force adds to the grip: the force at standstill is not reduced."
        )
    out = {
        "machining_force": grip,
        "working_force": working,
        "centrifugal_force": away,
        "standstill_force": still,
        "force_per_jaw": still / v["jaws"],
        "centrifugal_share": away / still,
    }
    if min(v["force_safety"], v["clamping_safety"]) < 1.5:
        ctx.warn("low_safety", "A safety factor is below 1.5, the least value in VDI 3106.")
    if v["gripping"] == "outside" and out["centrifugal_share"] > 0.67:
        ctx.warn(
            "centrifugal_force", "The jaws lose more than 67 % of the grip at this speed, the limit of DIN EN 1550."
        )
    if v["greatest_force"] is not None:
        out["chuck_use"] = still / v["greatest_force"]
        if out["chuck_use"] > 1.0:
            ctx.warn("chuck_too_weak", "The chuck cannot give this force: slow down, use lighter jaws or a tailstock.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Clamping force of a lathe chuck",
        version="1.0.0",
        summary="Clamping force that the jaws need at speed to hold the work against the cutting forces, and the force to set at standstill so that the centrifugal force of the jaws is covered.",
        keywords=(
            "chuck",
            "clamping force",
            "jaw force",
            "VDI 3106",
            "卡盘",
            "夹紧力",
            "夹爪",
            "车削装夹",
        ),
        inputs=(
            Param(
                "machining_grip",
                "Clamping force needed for the cutting forces alone; leave out to have it computed.",
                unit="N",
                symbol="F_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cutting_force",
                "Main cutting force.",
                unit="N",
                symbol="F_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cutting_diameter",
                "Diameter that is turned.",
                unit="mm",
                symbol="d_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "grip_diameter",
                "Diameter at which the jaws hold.",
                unit="mm",
                symbol="d_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_force",
                "Force along the axis that pushes the work through the jaws.",
                unit="N",
                symbol="F_a",
                required=False,
                default=0.0,
                default_reason="an axial stop takes it",
                hard_min=0.0,
            ),
            Param(
                "friction",
                "Friction coefficient between jaw and work.",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "force_safety",
                "Safety factor on the machining force, at least 1.5.",
                symbol="S_z",
                required=False,
                default=1.5,
                default_reason="VDI 3106, as cited by the chuck maker",
                hard_min=1.0,
            ),
            Param(
                "clamping_safety",
                "Safety factor on the clamping force, at least 1.5.",
                symbol="S_s",
                required=False,
                default=1.5,
                default_reason="VDI 3106, as cited by the chuck maker",
                hard_min=1.0,
            ),
            Param("speed", "Spindle speed.", unit="rpm", symbol="n", hard_min=0.0),
            Param(
                "jaw_moment",
                "Mass times radius of the centre of mass, for one complete set of base jaw and top jaw.",
                unit="kg*m",
                symbol="M_j",
                hard_min=0.0,
            ),
            Param(
                "jaws",
                "Number of jaws.",
                symbol="j",
                required=False,
                default=3,
                default_reason="three-jaw chuck",
                hard_max=12.0,
                hard_min=2.0,
                whole=True,
            ),
            Param(
                "gripping",
                "Whether the jaws hold the work from outside or from inside.",
                kind="choice",
                choices=("outside", "inside"),
            ),
            Param(
                "greatest_force",
                "Largest total clamping force of the chuck.",
                unit="N",
                symbol="F_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("machining_force", "Clamping force needed for the cutting forces alone.", "N", "F_z"),
            Output("working_force", "Clamping force needed while turning.", "N", "F_s"),
            Output("centrifugal_force", "Centrifugal force of all jaws.", "N", "F_f"),
            Output("standstill_force", "Total clamping force to set at standstill.", "N", "F_0"),
            Output("force_per_jaw", "The same for each jaw.", "N", "F_j"),
            Output("centrifugal_share", "Centrifugal force over the standstill force.", "1", "r_f"),
            Output("chuck_use", "Standstill force over the largest force of the chuck.", "1", "u_F"),
        ),
        formulas=(
            "F_z = √((F_c·d_z/d_s)² + F_a²)/μ",
            "F_s = S_z·F_z",
            "F_f = j·M_j·(π·n/30)²",
            "F_0 = S_s·(F_s + F_f) outside, F_0 = S_s·(F_s − F_f) inside",
        ),
        assumptions=(
            "Friction alone holds the work; the total force of all jaws counts, not the force of one.",
            "The cutting force and the axial force add as a resultant at the jaws.",
        ),
        limitations=(
            "Long work without a tailstock is also levered out of the jaws; that is not included.",
            "The standard text of VDI 3106 was not read; its factors come from the manual of a chuck maker.",
            "Thin work may not stand the force: see mechanical/Y-4208.",
        ),
        sources=(
            SCHUNK,
            STATICS,
        ),
        related=(
            "mechanical/Y-4202",
            "mechanical/Y-4208",
            "mechanical/Y-2001",
        ),
        formula=_formula,
    )
)
