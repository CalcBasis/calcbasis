"""mechanical/J-6006 — glulam column, even or tapered (GB/T 50708)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ENDS, GLU_E, GLU_SCOPE, effective_side, gb50708, glu_column, wrong

CALC_ID = "mechanical/J-6006"


def _formula(v, ctx):
    sides = []
    for name in ("width", "depth"):
        small, large = v[name], v["large_" + name]
        if large is not None and large < small:
            raise wrong(CALC_ID, f"large_{name} is below {name}.", "Check that they are not swapped.")
        sides.append(effective_side(small, small if large is None else large, v["ends"]))
    width, depth = sides
    gross = v["width"] * v["depth"]
    net = gross if v["net_area"] is None else v["net_area"]
    if net > gross * (1.0 + 1e-9) and v["large_width"] is None and v["large_depth"] is None:
        raise wrong(CALC_ID, "the net area is larger than the section.", "Check net_area.")
    slender = 1000.0 * max(v["effective_length_width"] / width, v["effective_length_depth"] / depth)
    critical, phi = glu_column(CALC_ID, slender, v["modulus"], v["compressive_strength"])
    strong = net * v["compressive_strength"] / 1000.0
    stable = phi * width * depth * v["compressive_strength"] / 1000.0
    use = v["force"] / min(strong, stable)
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The column is not strong enough.")
    return {
        "utilization": use,
        "strength_use": v["force"] / strong,
        "stability_use": v["force"] / stable,
        "stability_factor": phi,
        "critical_stress": critical,
        "slenderness": slender,
        "effective_width": width,
        "effective_depth": depth,
        "capacity": min(strong, stable),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Glulam column, even or tapered (GB/T 50708)",
        version="1.0.0",
        summary="Strength and buckling of a glulam column about both axes, also with a section that tapers.",
        keywords=(
            "glulam column",
            "tapered column",
            "buckling",
            "stability factor",
            "胶合木柱",
            "变截面柱",
            "稳定系数",
            "轴心受压",
            "GB/T 50708",
            "glulam",
            "glued laminated timber",
            "胶合木",
            "木结构",
        ),
        inputs=(
            Param("force", "Design compressive force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "width",
                "Width, for a tapered column the smallest.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth, for a tapered column the smallest.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "large_width",
                "Largest width of a tapered column.",
                unit="mm",
                symbol="b_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "large_depth",
                "Largest depth of a tapered column.",
                unit="mm",
                symbol="h_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ENDS,
            Param(
                "effective_length_depth",
                "Effective length for buckling in the direction of the depth: k_l·l with k_l = 0.65, 0.8, 1, 1.2, 2.1 or 2.4 from Table 5.4.4.",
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
                "compressive_strength",
                "Design compressive strength along the grain.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GLU_E,
            Param(
                "net_area",
                "Smallest net area where the section is weakened.",
                unit="mm**2",
                symbol="A_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("strength_use", "Utilization of the net section.", "1", "U_s"),
            Output("stability_use", "Utilization in buckling.", "1", "U_b"),
            Output("stability_factor", "Stability factor.", "1", "φ"),
            Output("critical_stress", "Critical stress in buckling.", "MPa", "f_cE"),
            Output("slenderness", "Largest ratio of effective length and side.", "1", "l_0/b"),
            Output("effective_width", "Width that counts.", "mm", "b_c"),
            Output("effective_depth", "Depth that counts.", "mm", "h_c"),
            Output("capacity", "Design capacity.", "kN", "N_u"),
        ),
        formulas=(
            "N/(A_n·f_c) ≤ 1, N/(φ·b_c·h_c·f_c) ≤ 1",
            "φ = (1 + r)/1.8 - √(((1 + r)/1.8)² - r/0.9), r = f_cE/f_c",
            "f_cE = 0.47·E/(l_0/b)²",
            "b_c = b_min + (b_max - b_min)·(a - 0.15·(1 - b_min/b_max))",
            "a = 0.7, 0.5 or 0.3 by the supports, (b_max - b_min)/3 for others",
        ),
        assumptions=("Straight column with a central load. Bolt holes do not count in buckling.",),
        limitations=(
            GLU_SCOPE,
            "Notches at one edge make the load eccentric: use mechanical/J-6203.",
            "GB 50005-2017 has another curve for the stability factor of glulam: mechanical/J-6002.",
        ),
        sources=(gb50708("5.4.2 to 5.4.7, Tables 5.4.4 and 5.4.7", "Equations 5.4.2-1 to 5.4.7-2."),),
        related=(
            "mechanical/J-6002",
            "mechanical/J-6004",
            "mechanical/J-6203",
            "mechanical/J-5005",
        ),
        formula=_formula,
    )
)
