"""mechanical/G-3209 — overall stability of I and H beams bent about both axes, GB 50017 6.2.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3209"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="MOHURD",
    license_status="method_cited",
    section="6.2.3, equation (6.2.3)",
    note="H or I sections bent about both principal axes (other than the cases of 6.2.1): M_x/(φ_b·W_x·f) + "
    "M_y/(γ_y·W_y·f) ≤ 1.0, with W_y the gross section modulus about y for the most compressed fibre and φ_b for "
    "bending about the strong axis from appendix C. The commentary calls it an empirical formula. Checked against a "
    "public online copy of the text of GB 50017-2017 on 2026-12-19.",
)


def _formula(v, ctx):
    f = v["design_strength"]
    strong = v["moment_x"] * 1e6 / (v["stability_factor"] * v["section_modulus_x"] * f)
    weak = v["moment_y"] * 1e6 / (v["plastic_factor_y"] * v["section_modulus_y"] * f)
    total = strong + weak
    if total > 1.0:
        ctx.warn("stability_exceeded", f"M_x/(φ_b·W_x·f) + M_y/(γ_y·W_y·f) = {total:.3f} > 1.")
    return {"utilization": total, "strong_axis_term": strong, "weak_axis_term": weak}


register(
    Calculation(
        id=CALC_ID,
        name="Overall stability of I and H beams in biaxial bending (GB 50017 6.2.3)",
        version="1.0.0",
        summary=(
            "Overall stability check of an H-section or I-section beam bent about both principal axes, "
            "M_x/(φ_b·W_x·f) + M_y/(γ_y·W_y·f) ≤ 1.0, to GB 50017 6.2.3, from the moments, section moduli, the "
            "stability factor φ_b about the strong axis and the plastic adaptation factor γ_y."
        ),
        keywords=(
            "biaxial bending beam stability GB 50017",
            "beam bent about both axes lateral torsional buckling",
            "GB 50017 6.2.3",
            "国标",
            "双向受弯梁的稳定",
            "双向受弯构件整体稳定",
            "檩条整体稳定",
        ),
        inputs=(
            Param("moment_x", "Design moment M_x about the strong axis.", unit="kN*m", symbol="M_x", hard_min=0.0),
            Param("moment_y", "Design moment M_y about the weak axis.", unit="kN*m", symbol="M_y", hard_min=0.0),
            Param(
                "section_modulus_x",
                "Gross section modulus W_x about x for the most compressed fibre.",
                unit="mm**3",
                symbol="W_x",
                **_POS,
            ),
            Param(
                "section_modulus_y",
                "Gross section modulus W_y about y for the most compressed fibre.",
                unit="mm**3",
                symbol="W_y",
                **_POS,
            ),
            Param(
                "stability_factor",
                "φ_b for bending about the strong axis (appendix C; mechanical/G-3205, G-3207, G-3208), after the "
                "φ_b' replacement.",
                symbol="φ_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "plastic_factor_y",
                "Plastic adaptation factor γ_y about the weak axis (table 8.1.1).",
                symbol="γ_y",
                hard_min=1.0,
                hard_max=1.2,
            ),
            Param("design_strength", "Design strength f.", unit="MPa", symbol="f", **_POS),
        ),
        outputs=(
            Output("utilization", "M_x/(φ_b·W_x·f) + M_y/(γ_y·W_y·f); must not exceed 1.0.", "1", "η"),
            Output("strong_axis_term", "M_x/(φ_b·W_x·f).", "1", "η_x", intermediate=True),
            Output("weak_axis_term", "M_y/(γ_y·W_y·f).", "1", "η_y", intermediate=True),
        ),
        formulas=("M_x/(φ_b·W_x·f) + M_y/(γ_y·W_y·f) ≤ 1.0",),
        assumptions=("φ_b and γ_y are inputs; γ_y follows table 8.1.1 and the section class of 6.1.2.",),
        limitations=(
            "Beams that meet 6.2.1 (a slab or deck preventing lateral displacement of the compression flange) need "
            "no overall stability check; this calculation does not decide that.",
            "Sections other than H or I (channels, Z sections) are outside 6.2.3.",
        ),
        sources=(GB_50017,),
        formula=_formula,
    )
)
