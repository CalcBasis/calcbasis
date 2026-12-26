"""mechanical/X-5103 — film, penetration and surface renewal."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import one_of, own, positive

CALC_ID = "mechanical/X-5103"


THEORIES = own(
    "Three pictures of the surface",
    "Diffusion through a still film, into a deep liquid for a fixed time (Higbie), and for random times with a "
    "constant chance of renewal (Danckwerts), each integrated from the diffusion equation.",
)


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "contact_time", "bubble_diameter", "renewal_rate", "film_thickness")
    d = v["diffusivity"]
    if (name == "bubble_diameter") != (v["bubble_velocity"] is not None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bubble_diameter and bubble_velocity belong together.",
            hint="Give both of them or neither.",
        )
    if name == "renewal_rate":
        k = math.sqrt(d * v["renewal_rate"])
    elif name == "film_thickness":
        k = d / (v["film_thickness"] / 1000.0)
    else:
        time = v["contact_time"] or v["bubble_diameter"] / 1000.0 / v["bubble_velocity"]
        k = 2.0 * math.sqrt(d / (math.pi * time))
    out = {
        "coefficient": k,
        "contact_time_used": 4.0 * d / (math.pi * k * k),
        "renewal_rate_used": k * k / d,
        "film_thickness_used": 1000.0 * d / k,
    }
    if v["other_diffusivity"] is not None:
        ratio = v["other_diffusivity"] / d
        out.update(other_coefficient=k * math.sqrt(ratio), other_film_coefficient=k * ratio)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mass transfer coefficient by film, penetration and surface renewal theory",
        version="1.0.0",
        summary=(
            "Coefficient of the liquid side from the time that a piece of the surface is exposed, from the rate "
            "of renewal or from the film thickness, with the matching values of the other two theories."
        ),
        keywords=(
            "penetration theory",
            "Higbie mass transfer",
            "Danckwerts surface renewal",
            "film theory coefficient",
            "contact time bubble mass transfer",
            "渗透理论",
            "表面更新理论",
            "希格比 传质系数",
            "丹克沃茨",
            "膜理论 膜厚",
        ),
        inputs=(
            positive("diffusivity", "Diffusion coefficient in the liquid.", "m**2/s", "D", hard_max=0.01),
            positive("contact_time", "Time that each piece of the surface is exposed.", "s", "t_c", required=False),
            positive(
                "bubble_diameter",
                "Diameter of a bubble, with its velocity, for the contact time.",
                "mm",
                "d_b",
                required=False,
            ),
            positive("bubble_velocity", "Velocity of the bubble against the liquid.", "m/s", "u_b", required=False),
            positive("renewal_rate", "Part of the surface renewed per second.", "1/s", "s", required=False),
            positive("film_thickness", "Thickness of the film.", "mm", "δ", required=False),
            positive(
                "other_diffusivity",
                "Diffusion coefficient of another substance, to carry the coefficient over.",
                "m**2/s",
                "D_2",
                required=False,
            ),
        ),
        outputs=(
            Output("coefficient", "Mass transfer coefficient.", "m/s", "k_L"),
            Output("contact_time_used", "Contact time with this coefficient.", "s", "t_u"),
            Output("renewal_rate_used", "Rate of renewal with this coefficient.", "1/s", "s_u"),
            Output("film_thickness_used", "Film thickness with this coefficient.", "mm", "δ_u"),
            Output("other_coefficient", "Coefficient of the other substance by penetration or renewal.", "m/s", "k_2"),
            Output("other_film_coefficient", "Coefficient of the other substance by film theory.", "m/s", "k_3"),
        ),
        formulas=(
            "t_c = d_b/u_b, for a bubble",
            "penetration: k_L = 2·√[D/(π·t_c)]",
            "renewal: k_L = √(D·s)",
            "film: k_L = D/δ",
            "t_u = 4·D/(π·k_L²), s_u = k_L²/D, δ_u = D/k_L",
            "k_2 = k_L·√(D_2/D), k_3 = k_L·D_2/D",
        ),
        assumptions=(
            "The liquid is deep against the distance that the solute diffuses in the contact time.",
            "Dilute liquid and no reaction.",
        ),
        limitations=(
            "Measured coefficients vary with a power of D between 0.5 and 0.67, so neither end is exact.",
            "Bubbles below about 2 mm often behave like solid spheres and transfer less.",
        ),
        sources=(THEORIES,),
        related=(
            "mechanical/X-1107",
            "mechanical/X-5101",
            "mechanical/X-5102",
            "mechanical/X-5201",
        ),
        formula=_formula,
    )
)
