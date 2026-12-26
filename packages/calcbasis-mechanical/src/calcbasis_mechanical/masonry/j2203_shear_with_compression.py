"""mechanical/J-2203 — shear of masonry along its joints with compression (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, STRENGTH, gb50003, scope_error

CALC_ID = "mechanical/J-2203"


# μ at no stress, its fall with σ0/f, α of brick and of block
_CASES = {"1.2": (0.26, 0.082, 0.60, 0.64), "1.35": (0.23, 0.065, 0.64, 0.66)}


def _formula(v, ctx):
    stress, strength = v["permanent_stress"], v["strength"]
    ratio = stress / strength
    if ratio > 0.8 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            "the permanent load takes more than 0.8 of the compressive strength.",
            "Use stronger or thicker masonry.",
        )
    names = tuple(_CASES) if v["load_factor"] == "lower_of_both" else (v["load_factor"],)
    results = []
    for name in names:
        start, fall, brick, block = _CASES[name]
        friction, correction = start - fall * ratio, brick if v["masonry"] == "brick" else block
        results.append((v["shear_strength"] + correction * friction * stress, friction, correction))
    combined, friction, correction = min(results)
    capacity = combined * v["area"] * 1000.0
    used = v["shear_force"] / capacity
    if used > 1.0:
        ctx.warn("overloaded", "The horizontal force is above what the section carries.")
    return {
        "capacity": capacity,
        "utilization": used,
        "combined_strength": combined,
        "friction_factor": friction,
        "correction": correction,
        "stress_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear of masonry along its joints with compression (GB 50003)",
        version="1.0.0",
        summary="Horizontal force that a masonry wall carries along a bed joint or a stepped crack, with the friction from the permanent load above, for the two load combinations of the code.",
        keywords=(
            "masonry shear",
            "shear compression",
            "bed joint sliding",
            "stepped crack",
            "friction",
            "shear wall",
            "受剪承载力",
            "剪压复合受力影响系数",
            "沿通缝",
            "阶梯形截面",
            "砌体抗剪",
            "水平截面",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "shear_force",
                "Design horizontal force in the plane of the section.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area",
                "Horizontal area of the wall, without openings.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Design shear strength of the masonry, from mechanical/J-1005. For grouted blocks f_vg from mechanical/J-1003.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            STRENGTH,
            Param(
                "permanent_stress",
                "Mean compressive stress in the section from the design value of the permanent load.",
                unit="MPa",
                symbol="σ_0",
                hard_min=0.0,
            ),
            Param(
                "masonry",
                "brick: solid or perforated bricks. block: concrete blocks.",
                kind="choice",
                choices=("brick", "block"),
            ),
            Param(
                "load_factor",
                "Factor of the permanent load in the combination, for which the code gives its values. lower_of_both: smaller result of the two.",
                kind="choice",
                choices=("lower_of_both", "1.2", "1.35"),
                required=False,
                default="lower_of_both",
                default_reason="safe for either combination",
            ),
        ),
        outputs=(
            Output("capacity", "Horizontal force that the section carries.", "kN", "V_u"),
            Output("utilization", "Force over the force that the section carries.", "1", "u"),
            Output("combined_strength", "Shear strength with the help of the compression.", "MPa", "τ_u"),
            Output("friction_factor", "Factor for shear with compression, governing case.", "1", "μ"),
            Output("correction", "Correction factor, governing case.", "1", "α"),
            Output("stress_ratio", "Compressive stress over the compressive strength.", "1", "r_σ"),
        ),
        formulas=(
            "V ≤ V_u = τ_u·A, τ_u = f_v + α·μ·σ_0",
            "load factor 1.2: μ = 0.26 − 0.082·σ_0/f, α = 0.60 brick, 0.64 block",
            "load factor 1.35: μ = 0.23 − 0.065·σ_0/f, α = 0.64 brick, 0.66 block",
            "σ_0 ≤ 0.8·f",
        ),
        assumptions=(
            "The shear is spread evenly over the section.",
            "Only the permanent load presses the joint together.",
        ),
        limitations=(
            SCOPE,
            "Not for earthquakes, which have their own strength and factors (GB 55007, 3.4.2).",
            "The code gives values for load factors of 1.2 and 1.35 only. GB 55001-2021 now asks for 1.3; the lower result of the two is offered as the safe choice.",
            "The code gives no values for stone.",
        ),
        sources=(gb50003("5.5.1", "Eq. 5.5.1-1 to 5.5.1-3 with the factors α and the limit of the stress."),),
        related=(
            "mechanical/J-1001",
            "mechanical/J-1003",
            "mechanical/J-1005",
            "mechanical/J-2202",
        ),
        formula=_formula,
    )
)
