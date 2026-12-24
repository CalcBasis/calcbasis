"""mechanical/A-1610 — direct strength method for local buckling (Aluminum Design Manual 2020)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, register

from ._adm2020 import (
    ADM_NOTE,
    COMPRESSIVE_YIELD,
    CONSTANTS_NOTE,
    METHOD,
    MODULUS,
    TEMPER,
    available,
    element_stress,
    errata_2015,
    errata_january,
    errata_may,
    optional_load,
)
from ._en1999 import choice, passes, positive

CALC_ID = "mechanical/A-1610"


def _formula(v, ctx):
    slenderness = pi * sqrt(v["modulus"] / v["elastic_stress"])
    kind = "direct_uniform" if v["loading"] == "compression" else "direct_bending"
    stress, first, second, branch = element_stress(kind, slenderness, v["temper"], v["compressive_yield"], v["modulus"])
    out = {
        "available_stress": available(stress, "buckling", v["method"]),
        "nominal_stress": stress,
        "slenderness": slenderness,
        "first_limit": first,
        "second_limit": second,
        "branch": branch,
        "gain": stress / v["elastic_stress"],
    }
    if v["stress"] is not None:
        out["utilization"] = v["stress"] / out["available_stress"]
        passes(ctx, out["utilization"], "The section")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Direct strength method for local buckling of aluminium (US manual 2020)",
        version="1.0.0",
        summary=(
            "Local buckling strength of a whole aluminium section from its elastic buckling stress, for example from a finite "
            "strip program, by the Aluminum Design Manual 2020."
        ),
        keywords=(
            "direct strength method aluminum ADM B.5.4.6",
            "finite strip elastic buckling stress aluminum extrusion",
            "equivalent slenderness aluminum section local buckling",
            "铝合金 直接强度法 美标",
            "铝型材 有限条法 弹性屈曲应力 强度",
        ),
        inputs=(
            choice("loading", "Stress in the section: compression or bending.", "compression", "bending"),
            positive(
                "elastic_stress",
                "Elastic local buckling stress of the section from an analysis, at the edge with the largest compression.",
                "MPa",
                "F_e",
            ),
            TEMPER,
            COMPRESSIVE_YIELD,
            MODULUS,
            METHOD,
            optional_load("stress", "Largest compression in the section.", "MPa", "f"),
        ),
        outputs=(
            Output("available_stress", "Stress that may be used.", "MPa", "F_a"),
            Output("nominal_stress", "Nominal strength for local buckling.", "MPa", "F_c"),
            Output("slenderness", "Equivalent slenderness.", "1", "λ_eq"),
            Output("first_limit", "Slenderness up to which the section yields.", "1", "λ_1"),
            Output("second_limit", "Slenderness from which strength after buckling counts.", "1", "λ_2"),
            Output("branch", "Range: 1 yielding, 2 inelastic buckling, 3 after buckling.", "1", "n"),
            Output("utilization", "Stress over available stress.", "1", "U"),
            Output("gain", "Nominal strength over elastic buckling stress.", "1", "g", intermediate=True),
        ),
        formulas=(
            "λ_eq = π·sqrt(E/F_e)",
            "F_c = s·F_cy for λ_eq ≤ λ_1; B − D·λ_eq for λ_1 < λ_eq < λ_2; k_2·sqrt(B·E)/λ_eq for λ_eq ≥ λ_2",
            "λ_1 = (B − s·F_cy)/D, λ_2 = k_1·B/D, s = 1 (compression), 1.5 (bending)",
            "F_a = F_c/1.65 (asd), 0.90·F_c (lrfd)",
            "U = f/F_a, g = F_c/F_e",
        ),
        assumptions=(ADM_NOTE, CONSTANTS_NOTE, "Flat plates without welds."),
        limitations=(
            "The result is only as good as the analysis that gave the elastic stress. Take the local mode, not the one in "
            "which the member as a whole moves.",
            "Not for round tubes or sections with welds.",
            "For a whole beam section the yield limit may be lower than 1.5·F_cy. Check A-3205 as well.",
            "Buckling of the member is a separate check.",
        ),
        sources=(
            errata_may("B.5.4.6, tables 2-23 and 2-24", "Direct strength method in compression."),
            errata_2015("B.5.5.5", "Direct strength method in bending."),
            errata_january("Commentary F.3.2", "Scope of the method."),
        ),
        related=("mechanical/A-1609", "mechanical/A-2302", "mechanical/A-3205"),
        formula=_formula,
    )
)
