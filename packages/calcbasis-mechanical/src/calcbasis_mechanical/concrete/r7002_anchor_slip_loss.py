"""mechanical/R-7002 — Prestress loss from slip at the anchor (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._prestress import (
    CONTROL,
    DUCT,
    MODULUS,
    SCOPE,
    duct_friction,
    gb50010,
)

CALC_ID = "mechanical/R-7002"


def _formula(v, ctx):
    slip, modulus, control = v["slip"], v["tendon_modulus"], v["control_stress"]
    length, place = v["length"], v["distance"]
    if place > length * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the section lies beyond the end of the tendon.",
            hint="distance is measured from the jack and is at most length.",
        )
    # area under the diagram of the loss, MPa·m
    area = slip * modulus / 1e3
    shape = v["shape"]
    if shape == "straight":
        return {"loss": area / length, "loss_at_jack": area / length, "stress_after": control - area / length}
    wobble, friction = duct_friction(v, CALC_ID)
    most = 90.0 if v["duct"] == "unbonded" else 45.0

    def need(*names):
        for name in names:
            if v[name] is None:
                raise CalcError("missing_input", f"{CALC_ID}: this shape needs {name}.", hint=f"Enter {name}.")

    def small(angle):
        if angle > most * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the tendon turns by more than {most:g} degrees in one curve.",
                hint="Annex J covers up to 45 degrees, or 90 degrees for unbonded tendons.",
            )

    if shape == "curve":
        need("radius")
        small(math.degrees(length / v["radius"]))
        slope = control * (friction / v["radius"] + wobble)
        reach = math.sqrt(area / slope)
        result = {"slope": slope}
        if reach <= length:
            top = 2.0 * slope * reach
            loss = max(top - 2.0 * slope * place, 0.0)
        else:
            top = area / length + slope * length
            loss = top - 2.0 * slope * place
            ctx.warn(
                "slip_reaches_the_end", "The slip reaches the far anchor, so the loss is spread over the whole tendon."
            )
        result.update(
            {"reach": reach, "loss_at_jack": top, "loss": loss, "stress_after": control - slope * place - loss}
        )
        return result
    need("bend_distance")
    start, bend = v["straight_end"], v["bend_distance"]
    if not start < bend < length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the lengths must grow in the order straight_end, bend_distance, length.",
            hint="Measure all of them from the jack.",
        )
    if shape == "two_curves":
        need("radius", "second_radius")
        small(math.degrees((bend - start) / v["radius"]))
        first = control * (wobble + friction / v["radius"])
        stress = control - first * (bend - start)
        second = stress * (wobble + friction / v["second_radius"])
        drops = (0.0, 0.0)
        square = area / second - first * (bend**2 - start**2) / second + bend**2
    else:
        need("bend_angle")
        small(v["bend_angle"])
        turn = friction * math.radians(v["bend_angle"])
        left = 1.0 - wobble * (bend - start)
        first = control * (1.0 - turn) * wobble
        second = control * left * (1.0 - turn) ** 2 * wobble
        drops = (control * turn, control * left * (1.0 - turn) * turn)
        spent = first * (bend - start) ** 2 + 2.0 * first * start * (bend - start)
        spent += 2.0 * drops[0] * start + 2.0 * drops[1] * bend
        square = area / second - spent / second + bend**2
    if square < bend**2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slip ends before the second part of the tendon.",
            hint="The formulas of Annex J need a slip that reaches beyond bend_distance. For a tendon that is curved from the jack use shape curve.",
        )
    reach = math.sqrt(square)
    if reach > length * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slip reaches the far anchor at {length:g} m.",
            hint="Annex J has no formula for this shape then.",
        )
    beyond = 2.0 * second * (reach - bend)
    top = 2.0 * sum(drops) + 2.0 * first * (bend - start) + beyond

    def loss_at(x):
        if x <= start:
            return top
        if x <= bend:
            return 2.0 * first * (bend - x) + 2.0 * drops[1] + beyond
        return max(2.0 * second * (reach - x), 0.0)

    result = {"slope": first, "second_slope": second, "reach": reach, "loss_at_jack": top, "loss": loss_at(place)}
    rubbed = 0.0
    if place > start:
        rubbed = drops[0] + first * (min(place, bend) - start)
    if place > bend:
        rubbed += drops[1] + second * (place - bend)
    result["stress_after"] = control - rubbed - result["loss"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestress loss from slip at the anchor (GB/T 50010)",
        version="1.0.0",
        summary="Loss when the anchor takes over the force and the tendon slips back, for straight, curved, S-shaped and bent tendons to GB/T 50010, 10.2.2 and Annex J.",
        keywords=(
            "anchorage set",
            "anchor slip",
            "wedge draw-in",
            "reverse friction",
            "prestress loss",
            "GB/T 50010 Annex J",
            "锚具变形损失",
            "内缩",
            "反摩擦",
            "预应力损失",
            "附录J",
        ),
        inputs=(
            Param(
                "shape",
                "straight: no curve and no friction. curve: one arc or parabola from the jack on. two_curves: a straight end, then two arcs that bend opposite ways. bent: a straight end, a bend down, and a second bend back.",
                kind="choice",
                choices=("straight", "curve", "two_curves", "bent"),
            ),
            positive(
                "slip",
                "Slip and squeeze of the anchor. About 1 mm for the gap of a nut and for each extra plate, 5 mm for wedges that a jack presses in, 6 to 8 mm for other wedges.",
                "mm",
                "a",
            ),
            CONTROL,
            positive("length", "Length from the jack to the far anchor.", "m", "l"),
            not_negative("distance", "Distance from the jack to the section.", "m", "x"),
            MODULUS,
            *DUCT,
            positive(
                "radius",
                "Radius of the curve, or of the first curve. A parabola of span l and sag f has about l²/(8·f).",
                "m",
                "r_c",
                False,
            ),
            positive("second_radius", "Radius of the second curve.", "m", "r_c2", False),
            zero(
                "straight_end",
                "Length of the straight part at the jack, for two_curves and bent.",
                "m",
                "l_0",
                "the curve starts at the jack",
            ),
            positive(
                "bend_distance",
                "two_curves: distance from the jack to the point between the curves. bent: distance to the second bend.",
                "m",
                "l_1",
                False,
            ),
            positive("bend_angle", "Angle of each bend, for bent.", "deg", "θ", False),
        ),
        outputs=(
            Output("loss", "Loss at the section.", "MPa", "σ_l1"),
            Output("loss_at_jack", "Loss right behind the anchor.", "MPa", "Δσ"),
            Output("reach", "Length over which the slip is felt.", "m", "l_f"),
            Output("stress_after", "Stress at the section after friction and slip.", "MPa", "σ_x"),
            Output("slope", "Stress that friction takes on each metre, in the first part.", "MPa/m", "i_1"),
            Output("second_slope", "The same in the second part.", "MPa/m", "i_2"),
        ),
        formulas=(
            "Straight: σ_l1 = a·E_p/l",
            "Curve: i_1 = σ_con·(μ/r_c + κ), l_f = √(a·E_p/i_1), σ_l1 = 2·i_1·(l_f − x)",
            "Curve with l_f > l: σ_l1 = a·E_p/l + i_1·l − 2·i_1·x",
            "Two curves: i_1 = σ_con·(κ + μ/r_c), i_2 = [σ_con − i_1·(l_1 − l_0)]·(κ + μ/r_c2), l_f = √[a·E_p/i_2 − i_1·(l_1² − l_0²)/i_2 + l_1²]",
            "Bent: i_1 = σ_con·(1 − μ·θ)·κ, i_2 = σ_con·[1 − κ·(l_1 − l_0)]·(1 − μ·θ)²·κ",
            "Bent: σ_1 = σ_con·μ·θ, σ_2 = σ_con·[1 − κ·(l_1 − l_0)]·(1 − μ·θ)·μ·θ",
            "Bent: l_f = √{a·E_p/i_2 − [i_1·(l_1 − l_0)² + 2·i_1·l_0·(l_1 − l_0) + 2·σ_1·l_0 + 2·σ_2·l_1]/i_2 + l_1²}",
            "x ≤ l_0: σ_l1 = 2·σ_1 + 2·i_1·(l_1 − l_0) + 2·σ_2 + 2·i_2·(l_f − l_1), σ_1 = σ_2 = 0 for two curves",
            "l_0 < x ≤ l_1: σ_l1 = 2·i_1·(l_1 − x) + 2·σ_2 + 2·i_2·(l_f − l_1)",
            "l_1 < x ≤ l_f: σ_l1 = 2·i_2·(l_f − x)",
            "σ_x = σ_con minus the friction up to x, minus σ_l1",
        ),
        assumptions=(
            "Friction on the way back is as large as friction during stressing.",
            "Between the points the stress falls in straight lines, as Annex J does.",
        ),
        limitations=(
            SCOPE,
            "For joints between blocks filled with concrete or mortar add 1 mm of squeeze for each joint (10.2.2).",
            "If the tendon is stressed from both ends and the slips overlap, work out each end and take the larger stress (J.0.2).",
            "The slip here comes from the table of the standard. Test values of your anchor are better.",
        ),
        sources=(
            gb50010("10.2.2, 10.2.3", "Loss of straight tendons and table of slips."),
            gb50010("Annex J", "Curved and bent tendons with friction on the way back."),
        ),
        related=(
            "mechanical/R-7003",
            "mechanical/R-7007",
            "mechanical/R-7013",
        ),
        formula=_formula,
    )
)
