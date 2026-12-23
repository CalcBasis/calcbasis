"""mechanical/K-3302 — end carriage of a bridge crane as a beam on two wheels."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import INDIAN, STATICS, is807, optional_zero, positive

CALC_ID = "mechanical/K-3302"


def _formula(v, ctx):
    base = v["wheel_base"]
    first, second = v["first_position"], v["second_position"]
    if not first <= second <= base:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: both girders must sit between the wheels, the first one before the second.",
            hint="Count both positions from the same wheel.",
        )

    def beam(one: float, two: float) -> tuple[float, float, float]:
        far = (one * first + two * second) / base
        near = one + two - far
        return near, far, max(near * first, far * (base - second))

    near, far, moment = beam(v["first_reaction"], v["second_reaction"])
    _, _, sideways = beam(v["first_horizontal"], v["second_horizontal"])
    sideways = max(sideways, v["skew_moment"])
    vertical_stress = 1e3 * moment / v["vertical_modulus"]
    side_stress = 1e3 * sideways / v["horizontal_modulus"] if v["horizontal_modulus"] is not None else 0.0
    if sideways > 0.0 and v["horizontal_modulus"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: horizontal loads need horizontal_modulus.",
            hint="Enter the section modulus for bending to the side.",
        )
    shear = 10.0 * max(near, far) / v["web_area"]
    basic = v["allowable_stress"]
    bending = vertical_stress + side_stress
    uses = (bending / (basic / 1.15), shear / (basic / math.sqrt(3.0)))
    use = max(uses)
    if use > 1.0 + 1e-9:
        ctx.warn("overstressed", "The end carriage is overstressed.")
    return {
        "utilization": 100.0 * use,
        "governing": 1.0 + uses.index(use),
        "vertical_moment": moment,
        "horizontal_moment": sideways,
        "near_wheel": near,
        "far_wheel": far,
        "bending_stress": bending,
        "vertical_stress": vertical_stress,
        "horizontal_stress": side_stress,
        "shear_stress": shear,
    }


register(
    Calculation(
        id=CALC_ID,
        name="End carriage of a bridge crane: moments and stress",
        version="1.0.0",
        summary="Wheel loads, bending moments and stresses of an end carriage that carries two girders between its wheels, also with horizontal forces, with the allowable stresses of IS 807.",
        keywords=(
            "end carriage design",
            "end truck bending moment",
            "bridge crane end beam",
            "crane end carriage wheel load",
            "双梁 端梁 强度",
            "端梁 弯矩 计算",
            "起重机 端梁 应力",
        ),
        inputs=(
            positive("wheel_base", "Distance between the two wheels.", "m", "w"),
            positive("first_position", "First girder, distance from the near wheel.", "m", "x_1"),
            positive(
                "second_position",
                "Second girder, distance from the near wheel. For one girder enter the same position.",
                "m",
                "x_2",
            ),
            positive("first_reaction", "Reaction of the first girder, with impact.", "kN", "R_1"),
            optional_zero("second_reaction", "Reaction of the second girder.", "kN", "R_2", "one girder"),
            optional_zero(
                "first_horizontal",
                "Horizontal force of the first girder across the carriage.",
                "kN",
                "H_1",
                "no horizontal force",
            ),
            optional_zero(
                "second_horizontal",
                "Horizontal force of the second girder in the same direction.",
                "kN",
                "H_2",
                "no horizontal force",
            ),
            optional_zero(
                "skew_moment", "Moment from skewing in the carriage, to the side.", "kN*m", "M_s", "not counted"
            ),
            positive(
                "vertical_modulus",
                "Section modulus for vertical loads, smallest section in the middle part.",
                "cm**3",
                "W_x",
            ),
            positive("horizontal_modulus", "Section modulus for horizontal loads.", "cm**3", "W_y", required=False),
            positive("web_area", "Area of the webs at the wheel, where the section is often cut down.", "cm**2", "A_w"),
            positive("allowable_stress", "Basic allowable stress of the load case.", "MPa", "σ_a"),
        ),
        outputs=(
            Output("utilization", "Worse one of bending and shear.", "percent", "η"),
            Output("governing", "Check that counts: 1 bending, 2 shear.", "1", "i"),
            Output("vertical_moment", "Largest moment from vertical loads.", "kN*m", "M_x"),
            Output("horizontal_moment", "Largest moment to the side.", "kN*m", "M_y"),
            Output("near_wheel", "Load of the near wheel.", "kN", "P_A"),
            Output("far_wheel", "Load of the far wheel.", "kN", "P_B"),
            Output("bending_stress", "Bending stress from both directions.", "MPa", "σ"),
            Output("vertical_stress", "Part from vertical loads.", "MPa", "σ_x"),
            Output("horizontal_stress", "Part from horizontal loads.", "MPa", "σ_y"),
            Output("shear_stress", "Mean shear stress in the webs.", "MPa", "τ"),
        ),
        formulas=(
            "P_B = (R_1·x_1 + R_2·x_2)/w, P_A = R_1 + R_2 − P_B",
            "M_x = max(P_A·x_1, P_B·(w − x_2))",
            "M_y from H_1 and H_2 in the same way, at least M_s",
            "σ = σ_x + σ_y, σ_x = M_x/W_x, σ_y = M_y/W_y, τ = max(P_A, P_B)/A_w",
            "η = max(σ·1.15/σ_a, τ·√3/σ_a)",
        ),
        assumptions=(
            "The carriage is a simple beam on two wheels. The girders give point loads.",
            "The weight of the carriage is small and left out. Add it to the reactions if needed.",
        ),
        limitations=(
            INDIAN,
            "The joint between girder and carriage is stiff in many cranes and gives extra moments. Use a frame model for these.",
            "Torsion from girders that sit above or beside the carriage, the corner at a step in the depth, and fatigue are separate checks.",
            "The skew moment is taken as if it did not act together with the other horizontal forces. Enter the sum if it does.",
        ),
        sources=(
            STATICS,
            is807("9.1, 9.2, table 16", "Allowable compression and shear."),
        ),
        related=(
            "mechanical/K-3301",
            "mechanical/K-3305",
            "mechanical/K-1301",
            "mechanical/K-2002",
        ),
        formula=_formula,
    )
)
