"""mechanical/A-3003 — elastic critical moment of aluminium beams (GB 50429-2007, appendix C)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, Param, register

from ._gb50429 import GB_NOTE, SHEAR, YOUNG, bad, choice, gb50429, load, positive

CALC_ID = "mechanical/A-3003"
# Table C-2: (β_1, β_2, β_3) without and with side supports in the span. β_2 is not given for end moments.
CASES = {
    "end_moments_ratio_1": ((1.000, None, 1.000), (1.000, None, 1.144)),
    "end_moments_ratio_0_5": ((1.323, None, 0.992), (1.514, None, 2.271)),
    "end_moments_ratio_0": ((1.879, None, 0.939), (2.150, None, 2.150)),
    "end_moments_ratio_minus_0_5": ((2.704, None, 0.676), (3.093, None, 1.546)),
    "end_moments_ratio_minus_1": ((2.752, None, 0.000), (3.149, None, 0.000)),
    "uniform_load_pinned": ((1.132, 0.459, 0.525), (0.972, 0.304, 0.980)),
    "uniform_load_fixed": ((1.285, 1.562, 0.753), (0.712, 0.652, 1.070)),
    "midspan_load_pinned": ((1.365, 0.553, 1.730), (1.070, 0.432, 3.050)),
    "midspan_load_fixed": ((1.565, 1.267, 2.640), (0.938, 0.715, 4.800)),
    "quarter_point_loads_pinned": ((1.046, 0.430, 1.120), (1.010, 0.410, 1.890)),
}


def _formula(v, ctx):
    supported = v["side_support"] == "yes"
    one, two, three = CASES[v["load_case"]][supported]
    if two is None:
        if v["load_height"] != 0.0:
            raise bad("End moments have no height of load.", "Leave load_height out, or choose a case with a load.")
        two = 0.0
    lateral = v["length"] * 1.0e3 * (0.5 if supported else 1.0)
    twist = v["length"] * 1.0e3
    minor = v["inertia_y"]
    shift = two * v["load_height"] + three * v["asymmetry"]
    root = shift**2 + v["warping_constant"] / minor + SHEAR * v["torsion_constant"] * twist**2 / (pi**2 * YOUNG * minor)
    euler = pi**2 * YOUNG * minor / lateral**2
    return {
        "critical_moment": one * euler * (shift + sqrt(root)) / 1.0e6,
        "moment_factor": one,
        "load_height_factor": two,
        "asymmetry_factor": three,
        "lateral_length": lateral / 1.0e3,
        "euler_force": euler / 1.0e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Critical moment of aluminium beams (GB 50429)",
        version="1.0.0",
        summary=(
            "Elastic critical moment for lateral-torsional buckling of an aluminium I-beam, channel or tee by "
            "appendix C of GB 50429-2007, for ten load cases, the height of the load and one flange larger than "
            "the other."
        ),
        keywords=(
            "elastic critical moment aluminium beam",
            "aluminum beam lateral buckling moment",
            "C1 C2 C3 factors load height",
            "铝合金梁 临界弯矩",
            "弯扭屈曲 临界弯矩 β1 β2 β3",
            "荷载作用点位置 影响系数",
        ),
        inputs=(
            choice(
                "load_case",
                "Load and end supports in the plane of bending. The ratio of the end moments is 1 for constant moment "
                "and negative for double curvature.",
                *CASES,
            ),
            positive("length", "Span of the beam between supports that stop twisting.", "m", "l"),
            choice(
                "side_support",
                "yes with one side support at midspan, or two or more at equal distances.",
                "no",
                "yes",
            ),
            positive("inertia_y", "Second moment of area about the weak axis.", "mm**4", "I_y"),
            positive("torsion_constant", "Torsion constant, sum of h·t³/3.", "mm**4", "I_t"),
            load("warping_constant", "Warping constant; about 0 for a tee.", "mm**6", "I_ω"),
            Param(
                "load_height",
                "Distance from the shear centre to the load: negative if the load points at the shear centre, such as "
                "a downward load on the top flange.",
                unit="mm",
                symbol="e_a",
                default=0.0,
                default_reason="Load at the shear centre, or end moments only.",
            ),
            Param(
                "asymmetry",
                "Asymmetry of the section, formula C-5: positive with the larger flange in compression; 0 for equal "
                "flanges.",
                unit="mm",
                symbol="β_y",
                default=0.0,
                default_reason="Section with equal flanges.",
            ),
        ),
        outputs=(
            Output("critical_moment", "Elastic critical moment.", "kN*m", "M_cr"),
            Output("moment_factor", "Factor for the moment diagram.", "1", "β_1", intermediate=True),
            Output("load_height_factor", "Factor for the height of the load.", "1", "β_2", intermediate=True),
            Output("asymmetry_factor", "Factor for the asymmetry.", "1", "β_3", intermediate=True),
            Output("lateral_length", "Lateral buckling length.", "m", "l_y", intermediate=True),
            Output("euler_force", "Buckling force about the weak axis.", "kN", "N_y", intermediate=True),
        ),
        formulas=(
            "M_cr = β_1·N_y·(c + √(c² + I_ω/I_y + G·I_t·l²/(π²·E·I_y)))",
            "c = β_2·e_a + β_3·β_y, N_y = π²·E·I_y/l_y²",
            "l_y = l without side supports, 0.5·l with them; β_1, β_2, β_3 from the table of the code",
        ),
        assumptions=(
            "E = 70000 MPa, G = 27000 MPa; the ends are held against twisting and free to warp, so that the length for "
            "twisting is the span.",
            "The side supports are stiff enough and hold the flange in compression.",
        ),
        limitations=(
            GB_NOTE,
            "Cantilevers are not in the table of load cases.",
            "The commentary calls the factors for bending about an axis that is not one of symmetry disputed. With "
            "unequal flanges compare the result with a finite element analysis.",
        ),
        sources=(
            gb50429("Appendix C, tables C-1 and C-2", "Critical moment, lengths and factors for the load cases."),
        ),
        related=("mechanical/A-3002", "mechanical/A-3004"),
        formula=_formula,
    )
)
