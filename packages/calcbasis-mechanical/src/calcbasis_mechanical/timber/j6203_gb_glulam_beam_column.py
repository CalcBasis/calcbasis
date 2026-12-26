"""mechanical/J-6203 — glulam under compression and bending about both axes (GB/T 50708)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GLU_E, GLU_SCOPE, gb50708, glu_beam, glu_column, scope_error

CALC_ID = "mechanical/J-6203"


def _formula(v, ctx):
    width, depth, squash = v["width"], v["depth"], v["compressive_strength"]
    push = 1000.0 * v["force"] / (width * depth)
    strong = 6e6 * v["moment_depth"] / (width * depth**2)
    weak = 6e6 * v["moment_width"] / (depth * width**2)
    first, phi_x = glu_column(CALC_ID, 1000.0 * v["effective_length_depth"] / depth, v["modulus"], squash)
    second, phi_y = glu_column(CALC_ID, 1000.0 * v["effective_length_width"] / width, v["modulus"], squash)
    tip, phi_l = math.inf, 1.0
    if v["lateral_length"] is not None:
        _, tip, phi_l = glu_beam(
            CALC_ID, 1000.0 * v["lateral_length"], depth, width, v["modulus"], v["bending_strength"]
        )
    room_x, room_y = 1.0 - push / first, 1.0 - push / second - (strong / tip) ** 2
    if min(room_x, room_y) <= 0.0:
        raise scope_error(
            CALC_ID, "the member buckles or tips under these loads (5.5.3).", "Use a larger section or hold it closer."
        )
    phi = min(phi_x, phi_y)
    along = strong / (min(v["volume_factor"], phi_l) * v["bending_strength"] * room_x)
    across = weak / (v["bending_strength_width"] * room_y)
    axial = (push / (phi * squash)) ** 2
    printed = (push / squash) ** 2 + strong / (v["volume_factor"] * v["bending_strength"] * room_x) + across
    use = axial + along + across
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The member is not strong enough.")
    return {
        "utilization": use,
        "printed_utilization": printed,
        "axial_part": axial,
        "depth_part": along,
        "width_part": across,
        "column_factor": phi,
        "beam_factor": phi_l,
        "critical_depth": first,
        "critical_width": second,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Glulam under compression and bending about both axes (GB/T 50708)",
        version="1.0.0",
        summary="One interaction check for a glulam member with an axial load and moments about one or both axes, with the growth of the moments.",
        keywords=(
            "beam-column",
            "biaxial bending",
            "compression and bending",
            "双向压弯",
            "两个方向弯矩",
            "胶合木柱",
            "压弯构件",
            "偏心受压",
            "GB/T 50708",
            "glulam",
            "glued laminated timber",
            "胶合木",
            "木结构",
        ),
        inputs=(
            Param("force", "Design compressive force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "moment_depth",
                "Design moment that bends the member in the direction of the depth.",
                unit="kN*m",
                symbol="M_x",
                required=False,
                default=0.0,
                default_reason="no moment",
                hard_min=0.0,
            ),
            Param(
                "moment_width",
                "Design moment that bends the member in the direction of the width.",
                unit="kN*m",
                symbol="M_y",
                required=False,
                default=0.0,
                default_reason="no moment",
                hard_min=0.0,
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "effective_length_depth",
                "Effective length for buckling in the direction of the depth.",
                unit="m",
                symbol="l_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_length_width",
                "Effective length for buckling in the direction of the width.",
                unit="m",
                symbol="l_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lateral_length",
                "Effective length for tipping sideways from Table 5.1.4, for example 1.63·l_u + 3·h for an even load on a simple beam held at distances l_u of at least 7·h. Leave it out for a beam that is held all along.",
                unit="m",
                symbol="l_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength along the grain.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design bending strength for the moment along the depth, without the factor for size.",
                unit="MPa",
                symbol="f_mx",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength_width",
                "Design bending strength for the moment along the width.",
                unit="MPa",
                symbol="f_my",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume_factor",
                "Factor for the size, from mechanical/J-5007.",
                symbol="k_v",
                required=False,
                default=1.0,
                default_reason="depth up to 300 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            GLU_E,
        ),
        outputs=(
            Output("utilization", "Interaction sum with the stability factors.", "1", "U"),
            Output(
                "printed_utilization",
                "Interaction sum with the plain strengths, as the equation is printed.",
                "1",
                "U_p",
            ),
            Output("axial_part", "Part of the axial load in the first sum.", "1", "U_N"),
            Output("depth_part", "Part of the moment along the depth.", "1", "U_x"),
            Output("width_part", "Part of the moment along the width.", "1", "U_y"),
            Output("column_factor", "Stability factor of the column.", "1", "φ"),
            Output("beam_factor", "Factor for tipping.", "1", "φ_l"),
            Output("critical_depth", "Critical stress for buckling along the depth.", "MPa", "f_cEx"),
            Output("critical_width", "Critical stress for buckling along the width.", "MPa", "f_cEy"),
        ),
        formulas=(
            "U = (N/(A·φ·f_c))² + M_x/(W_x·f_x·(1 - N/(A·f_cEx))) + M_y/(W_y·f_my·(1 - N/(A·f_cEy) - (M_x/(W_x·f_mE))²)) ≤ 1",
            "f_x = min(k_v, φ_l)·f_mx",
            "f_cEx = 0.47·E/(l_x/h)², f_cEy = 0.47·E/(l_y/b)²",
            "f_mE = 0.67·E/λ², λ = √(l_e·h/b²)",
            "U_p: the same with φ = φ_l = 1",
        ),
        assumptions=(
            "Even rectangular section. An eccentric load adds the moment N·e.",
            "The standard prints the equation with the plain strengths f_c and f_mx. Without a moment that would let the load reach the full strength at any height, so the stability factors of 5.1.4 and 5.4.4 are applied here, as in the American equation that the standard says it took over.",
        ),
        limitations=(
            GLU_SCOPE,
            "The sum holds for the full section; take away holes by raising the loads in the ratio of the areas.",
            "Shear and the ends need checks of their own.",
        ),
        sources=(
            gb50708(
                "5.1.4, 5.4.4, 5.5.2, 5.5.3",
                "Equations 5.5.2-1 to 5.5.3-3. The commentary names NDS 2005 as the origin.",
            ),
        ),
        related=(
            "mechanical/J-6202",
            "mechanical/J-6006",
            "mechanical/J-6704",
            "mechanical/J-5007",
        ),
        formula=_formula,
    )
)
