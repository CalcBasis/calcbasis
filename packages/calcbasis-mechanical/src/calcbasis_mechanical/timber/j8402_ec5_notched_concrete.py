"""mechanical/J-8402 — notch between timber and concrete in a composite deck (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_BRIDGE_SCOPE, en1995_bridge

CALC_ID = "mechanical/J-8402"


def _formula(v, ctx):
    width, force = v["width"], v["shear_force"]
    parts = [
        width * v["notch_depth"] * min(v["compressive_strength"], v["concrete_strength"]) / 1000.0,
        width * v["timber_ahead"] * v["shear_strength"] / 1000.0,
    ]
    if v["concrete_shear_strength"] is not None:
        parts.append(width * v["notch_length"] * v["concrete_shear_strength"] / 1000.0)
    if v["tie_capacity"] is not None:
        parts.append(v["tie_capacity"] / 0.1)
    capacity = min(parts)
    if force > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The notch is not strong enough. Make it deeper, longer or wider spaced.")
    return {
        "utilization": force / capacity,
        "contact_pressure": 1000.0 * force / (width * v["notch_depth"]),
        "timber_shear": 1000.0 * force / (width * v["timber_ahead"]),
        "concrete_shear": 1000.0 * force / (width * v["notch_length"]),
        "tie_force": 0.1 * force,
        "capacity": capacity,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Notch between timber and concrete in a composite deck (Eurocode 5)",
        version="1.0.0",
        summary="Checks a notch cut in the timber and filled with concrete: contact pressure on both sides, shear of the timber ahead and of the concrete tooth, and the tie that holds both together.",
        keywords=(
            "timber-concrete composite",
            "notch",
            "grooved connection",
            "开槽连接",
            "木混凝土组合",
            "槽口承压",
            "EN 1995-2",
            "timber bridge",
            "木桥",
            "Eurocode 5",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "shear_force",
                "Design shear force on one notch.",
                unit="kN",
                symbol="F_v,Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the notch across the span.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "notch_depth",
                "Depth of the notch in the timber.",
                unit="mm",
                symbol="t_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "notch_length",
                "Length of the notch along the span.",
                unit="mm",
                symbol="l_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "timber_ahead",
                "Length of timber in front of the notch, to the next notch or the end.",
                unit="mm",
                symbol="l_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength",
                "Design compressive strength of the timber along the grain.",
                unit="MPa",
                symbol="f_c,0,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Design shear strength of the timber.",
                unit="MPa",
                symbol="f_v,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "concrete_strength",
                "Design compressive strength of the concrete.",
                unit="MPa",
                symbol="f_cd",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "concrete_shear_strength",
                "Design shear strength of the concrete tooth.",
                unit="MPa",
                symbol="f_cvd",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tie_capacity",
                "Design withdrawal capacity of the screws or bolts at the notch.",
                unit="kN",
                symbol="F_ax,Rd",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("contact_pressure", "Pressure between concrete and timber.", "MPa", "σ_c"),
            Output("timber_shear", "Shear stress of the timber in front of the notch.", "MPa", "τ_t"),
            Output("concrete_shear", "Shear stress at the foot of the concrete tooth.", "MPa", "τ_c"),
            Output("tie_force", "Tensile force between timber and concrete.", "kN", "F_t,Ed"),
            Output("capacity", "Design shear capacity of the notch from the parts that were given.", "kN", "F_v,Rd"),
        ),
        formulas=(
            "σ_c = F_v,Ed/(b·t_n) ≤ min(f_c,0,d, f_cd)",
            "τ_t = F_v,Ed/(b·l_s) ≤ f_v,d",
            "τ_c = F_v,Ed/(b·l_n) ≤ f_cvd",
            "F_t,Ed = 0.1·F_v,Ed",
        ),
        assumptions=(
            "All of the shear goes through direct contact at the face of the notch, as the standard asks. Friction and glue do not count.",
            "The stresses are even over the areas.",
        ),
        limitations=(
            EC5_BRIDGE_SCOPE,
            "The standard gives the principle and the tensile force of 10 %; the three stresses follow from statics.",
            "Long timber in front of a notch is not loaded evenly. Do not count more than your National Annex or product allows.",
            "Timber and concrete also need ties where no shear acts, against lifting.",
        ),
        sources=(en1995_bridge("5.3 and 8.2.2", "Force by contact pressure, equation 8.1 and no friction."),),
        related=(
            "mechanical/J-8401",
            "mechanical/J-7201",
            "mechanical/J-7205",
        ),
        formula=_formula,
    )
)
