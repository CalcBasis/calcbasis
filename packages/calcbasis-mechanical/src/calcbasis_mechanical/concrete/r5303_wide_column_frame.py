"""mechanical/R-5303 — Wall with openings as a frame of wide columns (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    jgj3,
    statics,
)

CALC_ID = "mechanical/R-5303"

SHARE = 1.2
"""shear shape factor of a rectangle"""


def bar(e, thick, deep, span, first, second, poisson):
    """Stiffness i of the clear bar, its shear factor, and the end stiffnesses for one turn at both ends"""
    clear = span - first - second
    inertia = thick * deep**3 / 12.0
    shear = 12.0 * SHARE * inertia * 2.0 * (1.0 + poisson) / (thick * deep * clear**2)
    size = 6.0 * e * inertia / (clear * (1.0 + shear))
    # both ends turn by one: the clear bar bends as if its ends turned by span/clear
    return (
        clear,
        shear,
        size * span / clear * (1.0 + 2.0 * first / clear),
        size * span / clear * (1.0 + 2.0 * second / clear),
    )


def _formula(v, ctx):
    b, e = v["thickness"] / 1000.0, 1e6 * v["concrete_modulus"]
    pier, beam, height = v["pier_width"], v["beam_depth"], v["storey_height"]
    stub = max(beam / 2.0 - 0.25 * pier, 0.0)
    if 2.0 * stub >= height:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the beams are as deep as the storey.",
            hint="Give storey_height from beam axis to beam axis in m.",
        )
    clear, factor, low, _ = bar(e, b, pier, height, stub, stub, v["poisson"])
    # half of the sum of the end moments for a unit drift of the storey, over the height
    sway = 12.0 * e * b * pier**3 / 12.0 / (clear**3 * (1.0 + factor))
    turn = low
    around = 0.0
    result = {}
    for side in ("left", "right"):
        span, other = v[f"{side}_span"], v[f"{side}_pier_width"]
        if span is None:
            continue
        if other is None:
            other = pier
        near, far = max(pier / 2.0 - 0.25 * beam, 0.0), max(other / 2.0 - 0.25 * beam, 0.0)
        if (pier + other) / 2.0 >= span:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: there is no opening on the {side}.",
                hint="The span goes from pier axis to pier axis.",
            )
        opening, _, stiff, _ = bar(e, b, beam, span, near, far, v["poisson"])
        around += stiff
        result[f"{side}_stiffness"] = stiff
        result[f"{side}_clear_span"] = opening
    if around <= 0.0:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the pier has no beam.", hint="Give left_span, right_span or both."
        )
    # one storey in the middle of a high regular frame: all joints turn by the same angle
    ease = around / (around + 2.0 * turn)
    bottom = v["storey"] == "bottom"
    if bottom:
        # fixed foot; the storey above brings half of its height times the same shear force into the joint
        ends = 4.0 * e * b * pier**3 / 12.0 / (clear * (1.0 + factor))
        near = ends * (1.0 + factor / 4.0 + 3.0 * stub / clear * (1.0 + stub / clear))
        side = sway * height**2 / 4.0
        ease = 1.0 - 2.0 * side / (near + around + side)
    drift = sway * ease
    result = {
        "drift_stiffness": drift / 1000.0,
        "full_stiffness": sway / 1000.0,
        "joint_factor": ease,
        "clear_height": clear,
        "stiff_zone": stub,
        "shear_factor": factor,
        "beam_stiffness": around,
        "pier_stiffness": turn,
        **result,
    }
    if v["shear"] is not None:
        result["storey_drift"] = v["shear"] / drift * 1000.0
        result["drift_ratio"] = height * drift / v["shear"]
        if not bottom:
            result["edge_moment"] = v["shear"] * clear / 2.0
            result["joint_moment"] = v["shear"] * height / 2.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wall with openings as a frame of wide columns (JGJ 3)",
        version="1.0.0",
        summary="Stiffness of the piers and beams of a wall with regular openings, with the stiff zones at their joints and their shear strain, and the drift stiffness, share of the shear force and moments of one pier, to JGJ 3.",
        keywords=(
            "wide column frame",
            "wall with openings",
            "rigid zone",
            "rigid end offset",
            "drift stiffness",
            "壁式框架",
            "刚域",
            "带刚域",
            "D值法",
            "开洞剪力墙",
            "JGJ 3",
        ),
        inputs=(
            positive("thickness", "Thickness of the wall.", "mm", "b_w"),
            positive("concrete_modulus", "Elastic modulus of the concrete.", "GPa", "E_c"),
            positive("pier_width", "Width of the pier.", "m", "b_c"),
            positive("beam_depth", "Depth of the beams above and below the openings.", "m", "h_b"),
            positive("storey_height", "Storey height between the axes of the beams.", "m", "h"),
            positive(
                "left_span",
                "Distance to the axis of the next pier on the left. Leave it out at the edge.",
                "m",
                "l_1",
                False,
            ),
            positive("right_span", "Distance to the axis of the next pier on the right.", "m", "l_2", False),
            positive(
                "left_pier_width",
                "Width of the pier on the left. The same as this pier if left out.",
                "m",
                "b_1",
                False,
            ),
            positive(
                "right_pier_width",
                "Width of the pier on the right. The same as this pier if left out.",
                "m",
                "b_2",
                False,
            ),
            Param(
                "storey",
                "typical: a storey in the middle of the height. bottom: the lowest storey with a fixed foot.",
                kind="choice",
                choices=("typical", "bottom"),
                default="typical",
                default_reason="most storeys",
            ),
            positive("shear", "Shear force of this pier.", "kN", "V", False),
            Param(
                "poisson",
                "Poisson ratio of concrete.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="GB/T 50010, 4.1.8",
                hard_min=0.0,
                hard_max=0.3,
            ),
        ),
        outputs=(
            Output("drift_stiffness", "Shear force of the pier for one millimetre of storey drift.", "kN/mm", "D"),
            Output("full_stiffness", "The same with beams that do not bend.", "kN/mm", "D_0"),
            Output("joint_factor", "Factor for the turn of the joints.", "1", "α_c"),
            Output("clear_height", "Height of the pier between its stiff zones.", "m", "h_n"),
            Output("stiff_zone", "Length of the stiff zone at each end of the pier.", "m", "l_c"),
            Output("shear_factor", "Factor for the shear strain of the pier.", "1", "β_v"),
            Output("beam_stiffness", "Turning stiffness of the beams at the joint.", "kN*m/rad", "K_b"),
            Output("pier_stiffness", "Turning stiffness of the pier at each end.", "kN*m/rad", "K_c"),
            Output("left_stiffness", "Part of the left beam.", "kN*m/rad", "K_1"),
            Output("left_clear_span", "Left beam between its stiff zones.", "m", "l_n1"),
            Output("right_stiffness", "Part of the right beam.", "kN*m/rad", "K_2"),
            Output("right_clear_span", "Right beam between its stiff zones.", "m", "l_n2"),
            Output("storey_drift", "Drift of the storey.", "mm", "Δ u"),
            Output("drift_ratio", "Storey height over this drift.", "1", "n_u"),
            Output("edge_moment", "typical: moment of the pier at the end of its stiff zone.", "kN*m", "M_c"),
            Output("joint_moment", "typical: moment of the pier at the axis of the beam.", "kN*m", "M_j"),
        ),
        formulas=(
            "l_c = h_b/2 − 0.25·b_c ≥ 0, at the ends of a beam b_c/2 − 0.25·h_b ≥ 0",
            "h_n = h − 2·l_c, and l_n in the same way",
            "β_v = 12·1.2·E·I/(G·A·h_n²), G = E/[2·(1 + ν)]",
            "K = 6·E·I/[l_n·(1 + β_v)]·(l/l_n)·(1 + 2·l_near/l_n), for the pier K_c and for the beams K_1, K_2",
            "K_b = K_1 + K_2",
            "D_0 = 12·E·I/[h_n³·(1 + β_v)]",
            "typical: α_c = K_b/(K_b + 2·K_c), D = α_c·D_0",
            "bottom: α_c = 1 − (D_0·h²/2)/(K_t + K_b + D_0·h²/4), K_t the stiffness of the pier when only its top turns",
            "K_t = 4·E·I/h_n·[(1 + β_v/4) + 3·(l_c/h_n)·(1 + l_c/h_n)]/(1 + β_v)",
            "Δ u = V/D, M_c = V·h_n/2, M_j = V·h/2",
        ),
        assumptions=(
            "Regular wall: the storeys above and below have the same height, width and beams.",
            "All joints of a storey turn by the same angle. In a typical storey, and in the storey above the lowest one, the moment of the pier is zero at the middle of its height.",
            "The joints are stiff inside the stiff zones. The piers do not get longer or shorter.",
        ),
        limitations=(
            "Follows JGJ 3-2010 for the length of the stiff zones, and beam theory for the rest.",
            "High walls also bend as a whole because the outer piers get longer and shorter. Then use a model of the whole wall.",
            "Only for walls with large openings, where the zero points of the moments lie in the piers of most storeys.",
        ),
        sources=(
            jgj3("5.3.4", "Length of the stiff zones."),
            statics,
        ),
        related=(
            "mechanical/R-5301",
            "mechanical/R-5302",
            "mechanical/R-5304",
        ),
        formula=_formula,
    )
)
