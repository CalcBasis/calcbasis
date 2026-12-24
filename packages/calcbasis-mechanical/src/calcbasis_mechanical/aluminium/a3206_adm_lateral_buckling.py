"""mechanical/A-3206 — lateral-torsional buckling of beams (Aluminum Design Manual 2020)."""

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
    buckling_constants,
    errata_january,
    errata_may,
    lecture,
    optional_load,
)
from ._en1999 import EPS, bad, choice, load, need, passes, positive

CALC_ID = "mechanical/A-3206"
LARGEST_FACTOR = 3.0


def _moment_factor(v, ctx):
    if v["moment_factor"] is not None:
        return v["moment_factor"]
    moments = [v[name] for name in ("largest_moment", "moment_quarter", "moment_middle", "moment_three_quarters")]
    if any(value is None for value in moments):
        if any(value is not None for value in moments):
            raise bad("Only some of the four moments are given.", "Enter all four, or none of them.")
        return 1.0
    top, a, b, c = moments
    if top < max(a, b, c) * (1.0 - EPS):
        raise bad("The largest moment is below one of the other moments.", "Check the four moments.")
    if top <= 0.0:
        raise bad("The largest moment is zero.", "Enter the moments of the part between the braces.")
    factor = 4.0 * top / sqrt(top**2 + 4.0 * a**2 + 7.0 * b**2 + 4.0 * c**2)
    if factor > LARGEST_FACTOR:
        ctx.warn("moment_factor_capped", "The moment factor is limited to 3.")
    return min(LARGEST_FACTOR, factor)


def _radius(v):
    """Effective radius of gyration r_ye of a section that is symmetric about the axis of bending."""
    why = "The effective radius of gyration"
    inertia, torsion, warping = need(v, "inertia_y", why), need(v, "torsion", why), need(v, "warping", why)
    offset = 0.0
    if v["load_position"] != "centre":
        offset = need(v, "depth", "A load above or below the shear centre") / 4.0
        if v["load_position"] == "toward":
            offset = -offset
    root = offset + sqrt(offset**2 + warping / inertia + 0.038 * torsion * v["unbraced_length"] ** 2 / inertia)
    return sqrt(inertia / v["section_modulus"] * root)


def _formula(v, ctx):
    section, length, modulus = v["section_modulus"], v["unbraced_length"], v["modulus"]
    radius = _radius(v) if v["known_radius"] is None else v["known_radius"]
    factor = _moment_factor(v, ctx)
    slenderness = length / (radius * sqrt(factor))
    limit = buckling_constants("column", v["temper"], v["compressive_yield"], modulus)[2]
    full = v["yield_moment"] * 1.0e6
    elastic = pi**2 * modulus * section / slenderness**2
    if slenderness < limit:
        nominal = full * (1.0 - slenderness / limit) + pi**2 * modulus * slenderness * section / limit**3
        nominal = min(nominal, full)
    else:
        nominal = min(elastic, full)
    out = {"lateral_moment": nominal / 1.0e6, "elastic_moment": elastic / 1.0e6}
    if v["elastic_stress"] is not None and v["elastic_stress"] < nominal / section:
        reduced = (elastic / section) ** (1.0 / 3.0) * v["elastic_stress"] ** (2.0 / 3.0) * section
        out["reduced_moment"] = reduced / 1.0e6
        nominal = min(nominal, reduced)
        ctx.warn("buckled_flange", "The flange buckles before the beam does. The strength is reduced.")
    out |= {
        "available_moment": available(nominal, "buckling", v["method"]) / 1.0e6,
        "slenderness": slenderness,
        "limit": limit,
        "effective_radius": radius,
        "moment_factor_used": factor,
    }
    if v["moment"] is not None:
        out["utilization"] = v["moment"] / out["available_moment"]
        passes(ctx, out["utilization"], "The beam")
    return out


_MOMENT = "between the braces, without sign."


register(
    Calculation(
        id=CALC_ID,
        name="Lateral-torsional buckling of aluminium beams (US manual 2020)",
        version="1.0.0",
        summary=(
            "Moment at which an aluminium beam moves out sideways between braces, with the height of the load, the shape of "
            "the moment diagram and the plastic moment, by the Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum lateral-torsional buckling ADM 2020 F.4",
            "aluminum beam unbraced length rye Cb allowable moment",
            "6061-T6 I-beam LTB strength",
            "铝合金 侧扭屈曲 美标 2020",
            "铝合金 梁 侧向失稳 Cb rye 美标",
        ),
        inputs=(
            positive("unbraced_length", "Length between lateral braces.", "mm", "L_b"),
            positive("inertia_y", "Second moment of area about the weak axis.", "mm**4", "I_y", required=False),
            positive("section_modulus", "Section modulus about the strong axis, compressed side.", "mm**3", "S_c"),
            positive("torsion", "Torsion constant.", "mm**4", "J", required=False),
            load("warping", "Warping constant. Enter 0 for tubes and flat bars.", "mm**6", "C_w", required=False),
            positive(
                "known_radius",
                "Effective radius of gyration, if known. The manual also allows 1.2·r_y. Without it the radius is worked out "
                "from I_y, J and C_w.",
                "mm",
                "r_k",
                required=False,
            ),
            positive("yield_moment", "Nominal moment for yielding from A-3205.", "kN*m", "M_np"),
            TEMPER,
            COMPRESSIVE_YIELD,
            MODULUS,
            choice(
                "load_position",
                "Load between the braces: toward the shear centre (a load on the top flange that acts down), at the centre "
                "(or no load there), or away from it (a load that hangs from the bottom flange).",
                "toward",
                "centre",
                "away",
            ),
            positive("depth", "Depth of the beam, if the load is not at the centre.", "mm", "d", required=False),
            positive(
                "moment_factor",
                "Moment factor C_b, if known. Without it and without the four moments, 1 is used.",
                "1",
                "C_b",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=LARGEST_FACTOR,
                required=False,
            ),
            optional_load("largest_moment", f"Largest moment {_MOMENT}", "kN*m", "M_max"),
            optional_load("moment_quarter", f"Moment at one quarter of the length {_MOMENT}", "kN*m", "M_A"),
            optional_load("moment_middle", f"Moment at the middle of the length {_MOMENT}", "kN*m", "M_B"),
            optional_load("moment_three_quarters", f"Moment at three quarters of the length {_MOMENT}", "kN*m", "M_C"),
            positive(
                "elastic_stress",
                "Elastic buckling stress of the compressed flange (A-1609), for a flange that may buckle first.",
                "MPa",
                "F_e",
                required=False,
            ),
            METHOD,
            optional_load("moment", "Bending moment to check.", "kN*m", "M_r"),
        ),
        outputs=(
            Output("available_moment", "Moment that the beam may carry.", "kN*m", "M_a"),
            Output("lateral_moment", "Nominal moment for lateral-torsional buckling.", "kN*m", "M_nmb"),
            Output("reduced_moment", "Nominal moment for flange and lateral buckling together.", "kN*m", "M_rc"),
            Output("slenderness", "Slenderness for lateral-torsional buckling.", "1", "λ"),
            Output("limit", "Slenderness from which buckling is elastic.", "1", "C_c"),
            Output("effective_radius", "Effective radius of gyration.", "mm", "r_ye"),
            Output("moment_factor_used", "Moment factor in use.", "1", "C_b,u"),
            Output("utilization", "Moment over strength.", "1", "U"),
            Output("elastic_moment", "Moment for elastic buckling.", "kN*m", "M_e", intermediate=True),
        ),
        formulas=(
            "r_ye² = (I_y/S_c)·(u + sqrt(u² + C_w/I_y + 0.038·J·L_b²/I_y)), u = −d/4 (toward), 0 (centre), d/4 (away); r_ye = r_k if known",
            "C_b,u = C_b; 4·M_max/sqrt(M_max² + 4·M_A² + 7·M_B² + 4·M_C²) ≤ 3",
            "λ = L_b/(r_ye·sqrt(C_b,u))",
            "M_nmb = M_np·(1 − λ/C_c) + π²·E·λ·S_c/C_c³ for λ < C_c; π²·E·S_c/λ² for λ ≥ C_c",
            "M_e = π²·E·S_c/λ²",
            "M_rc = (π²·E/λ²)^(1/3)·F_e^(2/3)·S_c if F_e < M_nmb/S_c",
            "M_a = min(M_nmb, M_rc)/1.65 (asd), 0.90·min(M_nmb, M_rc) (lrfd)",
            "U = M_r/M_a",
        ),
        assumptions=(
            ADM_NOTE,
            CONSTANTS_NOTE,
            "The section is symmetric about the axis of bending.",
            "The published pages do not show from when on M_rc applies. It is used here if the flange buckles below the lateral "
            "buckling stress, as in the rule for columns.",
        ),
        limitations=(
            "For a beam with a smaller compression flange, use the values of a section with two such flanges. If the "
            "tension flange is smaller, this rule does not apply.",
            "The manual gives simpler rules of its own for tubes and flat bars. With C_w = 0 the result differs by about 2 %.",
            "The short form 1.2·r_y leaves out the height of the load. It is not safe for a load that acts toward the shear "
            "centre.",
            "No welds. Yielding, rupture and local buckling are in A-3205.",
        ),
        sources=(
            lecture("Slides 75 to 93", "Slenderness, moment factor, ranges and a worked beam."),
            errata_january("Equation (F.4-13)", "Flange and lateral buckling together."),
            errata_may("Tables 2-23 and 2-24", "Limits and allowable stress for elastic buckling."),
        ),
        related=("mechanical/A-3205", "mechanical/A-3207", "mechanical/A-4407", "mechanical/A-3202"),
        formula=_formula,
    )
)
