"""mechanical/A-3405 — shear strength of webs, flanges and pipes (Aluminum Design Manual 2020)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._adm2020 import (
    ADM_NOTE,
    CONSTANTS_NOTE,
    METHOD,
    MODULUS,
    TEMPER,
    TENSILE_ULTIMATE,
    TENSILE_YIELD,
    available,
    errata_2015_3,
    errata_may,
    example,
    lecture,
    optional_load,
    shear_stress,
)
from ._en1999 import EPS, bad, choice, need, passes, positive

CALC_ID = "mechanical/A-3405"


def _formula(v, ctx):
    if v["tensile_ultimate"] < v["tensile_yield"] * (1.0 - EPS):
        raise bad("The tensile strength is below the yield strength.", "Check the two strengths.")
    ratio = slenderness = v["width"] / v["thickness"]
    if v["element"] == "pipe":
        length = need(v, "shear_length", "A pipe")
        slenderness = 2.9 * ratio**0.625 * (length / v["width"]) ** 0.25
    proof, tensile = 0.6 * v["tensile_yield"], 0.6 * v["tensile_ultimate"]
    stress, first, second = shear_stress(v["element"], slenderness, v["temper"], proof, v["modulus"])
    area = v["shear_area"]
    net = area if v["net_area"] is None else v["net_area"]
    if net > area * (1.0 + EPS):
        raise bad("The net area is larger than the gross area.", "Check the two areas.")
    gross = available(stress * area, "buckling", v["method"])
    rupture = available(tensile * net, "rupture", v["method"])
    out = {
        "available_strength": min(gross, rupture) / 1.0e3,
        "gross_strength": gross / 1.0e3,
        "rupture_strength": rupture / 1.0e3,
        "nominal_stress": stress,
        "slenderness": slenderness,
        "first_limit": first,
        "second_limit": second,
        "governing": 1 if gross <= rupture else 2,
    }
    if v["shear"] is not None:
        out["utilization"] = v["shear"] / out["available_strength"]
        passes(ctx, out["utilization"], "The part")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of aluminium webs, flanges and pipes (US manual 2020)",
        version="1.0.0",
        summary=(
            "Shear force that a web without stiffeners, a flange or a pipe may carry: yielding, buckling and rupture, by the "
            "Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum web shear strength ADM 2020 chapter G",
            "aluminum shear buckling b/t 1.25 web allowable shear",
            "aluminum pipe shear strength",
            "铝合金 腹板 受剪 美标 2020",
            "铝合金 剪切屈曲 腹板 承载力 美标",
        ),
        inputs=(
            choice(
                "element",
                "Part: web (held along both edges), one_edge (flange in shear) or pipe (round tube).",
                "web",
                "one_edge",
                "pipe",
            ),
            positive(
                "width",
                "Clear height of the web, clear width of the flange part, or radius of the pipe at mid-thickness.",
                "mm",
                "b",
            ),
            positive("thickness", "Thickness.", "mm", "t"),
            positive(
                "shear_area",
                "Area that carries the shear, for a web its depth times its thickness, for a pipe half "
                "of its cross section.",
                "mm**2",
                "A_v",
            ),
            positive("net_area", "The same area less the holes, for rupture.", "mm**2", "A_vn", required=False),
            positive(
                "shear_length",
                "For a pipe: length from the largest shear force to the point without shear.",
                "mm",
                "L_v",
                required=False,
            ),
            TEMPER,
            TENSILE_YIELD,
            TENSILE_ULTIMATE,
            MODULUS,
            METHOD,
            optional_load("shear", "Shear force.", "kN", "V_r"),
        ),
        outputs=(
            Output("available_strength", "Shear force that the part may carry.", "kN", "V_a"),
            Output("gross_strength", "The same for yielding and buckling.", "kN", "V_g"),
            Output("rupture_strength", "The same for rupture.", "kN", "V_u"),
            Output("nominal_stress", "Nominal stress for yielding and buckling.", "MPa", "F_s"),
            Output("slenderness", "Slenderness.", "1", "λ"),
            Output("governing", "What governs: 1 yielding or buckling, 2 rupture.", "1", "n"),
            Output("utilization", "Shear force over strength.", "1", "U"),
            Output("first_limit", "Slenderness up to which the part yields.", "1", "λ_1", intermediate=True),
            Output("second_limit", "Slenderness from which buckling is elastic.", "1", "λ_2", intermediate=True),
        ),
        formulas=(
            "λ = b/t (plates), 2.9·(b/t)^(5/8)·(L_v/b)^(1/4) (pipe)",
            "F_sy = 0.6·F_ty, F_su = 0.6·F_tu",
            "F_s = min(F_sy, s·(B_s − k·D_s·λ)) for λ < λ_2; min(F_sy, s·π²·E/(k·λ)²) for λ ≥ λ_2",
            "λ_1 = (s·B_s − F_sy)/(s·k·D_s), λ_2 = C_s/k",
            "k = 1.25, s = 1 (web); k = 3, s = 1 (one_edge); k = 1.25, s = 1.3 (pipe)",
            "V_g = F_s·A_v/1.65 (asd), 0.90·F_s·A_v (lrfd)",
            "V_u = F_su·A_vn/1.95 (asd), 0.75·F_su·A_vn (lrfd)",
            "V_a = min(V_g, V_u), U = V_r/V_a",
        ),
        assumptions=(
            ADM_NOTE,
            CONSTANTS_NOTE,
            "The factor 3 for a flange follows from the allowable stress tables and a published example.",
            "For a pipe the shear area is half of the cross section.",
        ),
        limitations=(
            "Webs without stiffeners across them. Stiffened webs may carry more.",
            "Metal without welds.",
            "Shear together with bending and compression is in A-4203.",
        ),
        sources=(
            lecture("Slides 94 to 100", "Ranges for webs and a worked web."),
            errata_may("Tables 2-23 and 2-24", "Allowable stresses for webs, flanges and pipes."),
            errata_2015_3("G.4", "Ranges for pipes and their shear area."),
            example("G.2, G.3", "Worked example."),
        ),
        related=("mechanical/A-3205", "mechanical/A-3404", "mechanical/A-3604", "mechanical/A-4203"),
        formula=_formula,
    )
)
