"""mechanical/A-3401 — shear strength of aluminium beams (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, gb50429, load, passes, positive

CALC_ID = "mechanical/A-3401"


def _formula(v, ctx):
    stress = v["shear_force"] * 1.0e3 * v["first_moment"] / (v["inertia"] * v["web_thickness"])
    strength = v["shear_strength"]
    passes(ctx, stress / strength, "The web")
    return {
        "utilization": stress / strength,
        "shear_stress": stress,
        "resistance": strength * v["inertia"] * v["web_thickness"] / v["first_moment"] / 1.0e3,
        "needed_web_thickness": v["web_thickness"] * stress / strength,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of aluminium beams (GB 50429)",
        version="1.0.0",
        summary=(
            "Largest shear stress in the web of an aluminium beam from the shear force and the gross section by "
            "GB 50429-2007, with the shear resistance."
        ),
        keywords=(
            "aluminium beam shear stress",
            "aluminum web shear check",
            "V S / I t aluminium",
            "铝合金梁 抗剪强度",
            "铝合金腹板 剪应力",
        ),
        inputs=(
            load("shear_force", "Largest design shear force along the web.", "kN", "V"),
            positive("shear_strength", "Design shear strength (A-1001).", "MPa", "f_v"),
            positive(
                "first_moment", "First moment of the gross area above the point, about the neutral axis.", "mm**3", "S"
            ),
            positive("inertia", "Second moment of the gross area.", "mm**4", "I"),
            positive("web_thickness", "Thickness of the web; of all webs together for a box.", "mm", "t_w"),
        ),
        outputs=(
            Output("utilization", "Stress over design strength.", "1", "U"),
            Output("shear_stress", "Largest shear stress.", "MPa", "τ"),
            Output("resistance", "Shear resistance.", "kN", "V_R"),
            Output("needed_web_thickness", "Web thickness for this force with the same S and I.", "mm", "t_req"),
        ),
        formulas=("τ = V·S/(I·t_w), U = τ/f_v", "V_R = f_v·I·t_w/S, t_req = t_w·U"),
        assumptions=("Elastic spread of the shear stress over the gross section.",),
        limitations=(
            GB_NOTE,
            "Slender webs can buckle in shear first; this is not covered.",
            "At a weld the heat-affected zone has a lower shear strength: check A-6403.",
        ),
        sources=(gb50429("6.1.2", "Shear stress in the web."),),
        related=("mechanical/A-3001", "mechanical/A-1001"),
        formula=_formula,
    )
)
