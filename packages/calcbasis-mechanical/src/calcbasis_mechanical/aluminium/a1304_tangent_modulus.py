"""mechanical/A-1304 — secant, tangent and reduced modulus (mechanics)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, Source, register

from ._en1999 import PROOF, load, positive

CALC_ID = "mechanical/A-1304"


def _formula(v, ctx):
    young, proof, exponent = v["youngs_modulus"], v["proof_strength"], v["exponent"]
    stress = v["stress"]

    def slopes(s):
        part = 0.002 * young / proof * (s / proof) ** (exponent - 1.0)
        return young / (1.0 + part), young / (1.0 + exponent * part)

    secant, tangent = slopes(stress)
    out = {"secant_modulus": secant, "tangent_modulus": tangent, "strain": stress / secant if stress else 0.0}
    out["reduced_modulus"] = 4.0 * young * tangent / (sqrt(young) + sqrt(tangent)) ** 2
    if out["strain"] > 0.05:
        ctx.warn("large_strain", "The strain is above 5 %: check it against the elongation of the alloy.")
    if v["slenderness"] is not None:
        elastic = pi**2 * young / v["slenderness"] ** 2
        low, high = 0.0, elastic
        for _ in range(200):
            middle = 0.5 * (low + high)
            if middle < pi**2 * slopes(middle)[1] / v["slenderness"] ** 2:
                low = middle
            else:
                high = middle
        out |= {"elastic_buckling_stress": elastic, "buckling_stress": low, "modulus_at_buckling": slopes(low)[1]}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Secant, tangent and reduced modulus of aluminium with column buckling stress",
        version="1.0.0",
        summary=(
            "Stiffness of aluminium at a given stress by the Ramberg-Osgood curve, and the tangent-modulus "
            "buckling stress of a straight strut."
        ),
        keywords=(
            "tangent modulus aluminium Ramberg-Osgood",
            "secant modulus aluminum given stress",
            "reduced modulus inelastic buckling Shanley Engesser",
            "铝合金 切线模量 割线模量",
            "铝合金 折减模量 非弹性屈曲",
        ),
        inputs=(
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
            PROOF,
            positive(
                "exponent",
                "Exponent of the Ramberg-Osgood curve (A-1302 finds it from two points).",
                "1",
                "n",
                hard_min=1.0,
                hard_max=100.0,
            ),
            load("stress", "Stress at which the stiffness is needed.", "MPa", "σ"),
            positive(
                "slenderness",
                "Slenderness of a strut, buckling length over radius of gyration.",
                "1",
                "λ",
                required=False,
            ),
        ),
        outputs=(
            Output("secant_modulus", "Secant modulus: stress over strain.", "MPa", "E_s"),
            Output("tangent_modulus", "Tangent modulus: slope of the curve.", "MPa", "E_t"),
            Output(
                "reduced_modulus", "Double modulus of a rectangular section that bends at this stress.", "MPa", "E_r"
            ),
            Output("strain", "Strain at this stress.", "1", "ε"),
            Output("buckling_stress", "Tangent-modulus buckling stress.", "MPa", "σ_cr"),
            Output("elastic_buckling_stress", "Euler stress without plastic strain.", "MPa", "σ_E"),
            Output("modulus_at_buckling", "Tangent modulus at the buckling stress.", "MPa", "E_t,cr"),
        ),
        formulas=(
            "ε = σ/E + 0.002·(σ/f_o)^n",
            "E_s = E/(1 + 0.002·(E/f_o)·(σ/f_o)^(n − 1))",
            "E_t = E/(1 + 0.002·n·(E/f_o)·(σ/f_o)^(n − 1))",
            "E_r = 4·E·E_t/(√E + √E_t)²",
            "σ_E = π²·E/λ²",
            "σ_cr = π²·E_t(σ_cr)/λ², solved by trial",
        ),
        assumptions=(
            "The curve passes the 0.2 % proof strength at a plastic strain of 0.002.",
            "The strut is straight and loaded through its centroid.",
        ),
        limitations=(
            (
                "The buckling stress has no allowance for bow, welds or residual stress. Design struts with the "
                "curves of a code (A-2101, A-2201)."
            ),
            "Tension and compression curves of worked tempers can differ.",
        ),
        sources=(
            Source(
                title="Ramberg-Osgood curve and tangent-modulus theory of buckling (own derivation)",
                license_status="own_derivation",
                note=(
                    "The moduli follow by differentiation of the strain. A strut starts to bend at the load where "
                    "the tangent modulus takes the place of the elastic modulus in the Euler formula (Engesser, "
                    "Shanley). The double modulus of a rectangle follows from unloading on one side."
                ),
            ),
        ),
        related=(
            "mechanical/A-1302",
            "mechanical/A-2101",
            "mechanical/A-2201",
        ),
        formula=_formula,
    )
)
