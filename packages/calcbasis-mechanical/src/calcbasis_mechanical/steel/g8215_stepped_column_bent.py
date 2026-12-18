"""mechanical/G-8215 — single-bay bent with stepped columns under crane and top loads."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8215"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Bent of stepped columns joined by a pin-ended strut, by the force method with displacements from "
    "virtual work (structural analysis texts; the shear-distribution method for mill bents)",
    license_status="public_domain",
    note="Each column is a cantilever fixed at the base with second moment of area I_u above the step and I_l "
    "below. The top displacement under a unit top force is H_u³/(3·E·I_u) + (H³ − H_u³)/(3·E·I_l); the "
    "displacements under a couple or a horizontal force part-way down follow from the same integrals. The "
    "strut force makes the two tops move together.",
)


def _piece(lower: float, upper: float, c: float) -> tuple[float, float]:
    """∫x dx and ∫(x − c)·x dx between two distances from the top."""
    if upper <= lower:
        return 0.0, 0.0
    first = (upper**2 - lower**2) / 2.0
    second = (upper**3 - lower**3) / 3.0 - c * (upper**2 - lower**2) / 2.0
    return first, second


def top_displacements(
    height: float, upper: float, ei_upper: float, ei_lower: float, moment: float, force: float, level: float
) -> tuple[float, float]:
    """Flexibility of the column top, and its displacement under a couple at the step and a horizontal force
    at the given distance below the top (both for the free-standing cantilever)."""
    flexibility = upper**3 / (3.0 * ei_upper) + (height**3 - upper**3) / (3.0 * ei_lower)
    couple, _ = _piece(upper, height, 0.0)
    delta = moment * couple / ei_lower
    _, above = _piece(min(level, upper), upper, level)
    _, below = _piece(max(level, upper), height, level)
    delta += force * (above / ei_upper + below / ei_lower)
    return flexibility, delta


def _formula(v, ctx):
    height = v["height"] * 1.0e3
    upper = v["upper_height"] * 1.0e3
    level = v["crane_force_level"] * 1.0e3
    if upper >= height:
        raise CalcError(
            "invalid_value",
            "The upper column is as long as the whole column.",
            hint="upper_height is the part above the step and must be less than the total height.",
        )
    if level > height:
        raise CalcError(
            "invalid_value",
            "The crane force level is below the column base.",
            hint="crane_force_level is measured down from the column top and cannot exceed the height.",
        )
    e = v["elastic_modulus"]
    ei_u, ei_l = e * v["upper_inertia"], e * v["lower_inertia"]
    top = v["top_force"] * 1.0e3
    loads = {
        "left": (v["left_moment"] * 1.0e6, v["left_force"] * 1.0e3),
        "right": (v["right_moment"] * 1.0e6, v["right_force"] * 1.0e3),
    }
    if top == 0.0 and all(x == 0.0 for pair in loads.values() for x in pair):
        raise CalcError(
            "invalid_value",
            "No load is given.",
            hint="Give a top force, a couple at a step or a crane lateral force on at least one column.",
        )
    free = {}
    flexibility = 0.0
    for side, (moment, force) in loads.items():
        flexibility, free[side] = top_displacements(height, upper, ei_u, ei_l, moment, force, level)
    free["left"] += top * flexibility
    strut = (free["left"] - free["right"]) / (2.0 * flexibility)  # compression positive: left pushes right
    out = {
        "strut_force": strut / 1.0e3,
        "top_displacement": free["left"] - strut * flexibility,
        "top_stiffness": 1.0 / flexibility / 1.0e3,
    }
    for side, sign in (("left", -1.0), ("right", 1.0)):
        moment, force = loads[side]
        head = sign * strut + (top if side == "left" else 0.0)
        above = head * upper + force * max(0.0, upper - level)
        out[f"{side}_moment_above_step"] = above / 1.0e6
        out[f"{side}_moment_below_step"] = (above + moment) / 1.0e6
        out[f"{side}_base_moment"] = (head * height + force * (height - level) + moment) / 1.0e6
        out[f"{side}_base_shear"] = (head + force) / 1.0e3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bent with stepped columns under crane loads",
        version="1.0.0",
        summary=(
            "Forces in a single-bay bent of two identical stepped columns fixed at the base and joined at the "
            "top by a pin-ended roof member, under a horizontal force at the top, couples at the steps from "
            "eccentric crane loads and lateral crane forces. Returns the force in the top member, the column "
            "moments above and below the steps and at the bases, the base shears and the sway of the top."
        ),
        keywords=(
            "stepped column",
            "mill bent",
            "crane column",
            "bent analysis",
            "crane bracket moment",
            "shear distribution",
            "阶形柱",
            "排架内力",
            "厂房柱",
            "吊车荷载排架",
            "剪力分配法",
            "单阶柱",
        ),
        inputs=(
            Param("height", "Total height of the columns from base to top.", unit="m", symbol="H", **_POS),
            Param("upper_height", "Height of the upper column, above the step.", unit="m", symbol="H_u", **_POS),
            Param("upper_inertia", "Second moment of area of the upper column.", unit="mm**4", symbol="I_u", **_POS),
            Param("lower_inertia", "Second moment of area of the lower column.", unit="mm**4", symbol="I_l", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param(
                "top_force",
                "Horizontal force at the top of the left column, positive to the right.",
                unit="kN",
                symbol="F",
                default=0.0,
                default_reason="No force at the top.",
            ),
            Param(
                "left_moment",
                "Couple on the left column at the step, positive clockwise.",
                unit="kN*m",
                symbol="M_1",
                default=0.0,
                default_reason="No couple on the left column.",
            ),
            Param(
                "right_moment",
                "Couple on the right column at the step, positive clockwise.",
                unit="kN*m",
                symbol="M_2",
                default=0.0,
                default_reason="No couple on the right column.",
            ),
            Param(
                "left_force",
                "Lateral crane force on the left column, positive to the right.",
                unit="kN",
                symbol="T_1",
                default=0.0,
                default_reason="No lateral crane force on the left column.",
            ),
            Param(
                "right_force",
                "Lateral crane force on the right column, positive to the right.",
                unit="kN",
                symbol="T_2",
                default=0.0,
                default_reason="No lateral crane force on the right column.",
            ),
            Param(
                "crane_force_level",
                "Distance from the column top down to the lateral crane forces.",
                unit="m",
                symbol="c",
                hard_min=0.0,
                default=0.0,
                default_reason="Lateral crane forces act at the column top.",
            ),
        ),
        outputs=(
            Output("strut_force", "Force in the top member; positive is compression.", "kN", "X"),
            Output("left_base_moment", "Moment at the base of the left column, positive clockwise.", "kN*m", "M_A"),
            Output("right_base_moment", "Moment at the base of the right column, positive clockwise.", "kN*m", "M_B"),
            Output("left_base_shear", "Horizontal force carried to the left base, positive to the right.", "kN", "V_A"),
            Output(
                "right_base_shear", "Horizontal force carried to the right base, positive to the right.", "kN", "V_B"
            ),
            Output("top_displacement", "Sway of the column tops, positive to the right.", "mm", "Δ"),
            Output("left_moment_above_step", "Left column moment just above the step.", "kN*m", intermediate=True),
            Output("left_moment_below_step", "Left column moment just below the step.", "kN*m", intermediate=True),
            Output("right_moment_above_step", "Right column moment just above the step.", "kN*m", intermediate=True),
            Output("right_moment_below_step", "Right column moment just below the step.", "kN*m", intermediate=True),
            Output("top_stiffness", "Force at the top of one column for unit sway.", "kN/mm", "k", intermediate=True),
        ),
        formulas=(
            "δ = H_u³/(3·E·I_u) + (H³ − H_u³)/(3·E·I_l)",
            "Δ_M = M·(H² − H_u²)/(2·E·I_l)",
            "X = (Δ_left − Δ_right)/(2·δ)",
            "M_A = M_1 + T_1·(H − c) + (F − X)·H",
            "M_B = M_2 + T_2·(H − c) + X·H",
        ),
        assumptions=(
            "Both columns are the same, fixed at the base, with one step; the roof member is pin-ended and "
            "axially rigid, so the two column tops sway together.",
            "Couples act at the level of the step. A crane load D on a bracket at eccentricity e gives the "
            "couple D·e, with its sign set by which side of the column the bracket is on.",
            "Moments and base moments are positive clockwise; forces positive to the right. A positive base "
            "moment is the overturning moment the base must resist.",
        ),
        limitations=(
            "Multi-bay bents, columns of different size, pinned bases and space action of the building "
            "(roof bracing sharing crane loads between bents) are not covered.",
            "Axial forces in the columns and second-order effects are not calculated.",
            "Load values and combinations come from the design standard.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-9104", "mechanical/G-8205", "mechanical/G-9101"),
        formula=_formula,
    )
)
