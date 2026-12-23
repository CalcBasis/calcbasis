"""mechanical/A-3402 — shear resistance of aluminium sections (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import (
    EN_NOTE,
    EPS,
    GAMMA_1,
    PROOF,
    RHO_O,
    bad,
    choice,
    en1999,
    load,
    need,
    optional,
    outside,
    passes,
    positive,
)

CALC_ID = "mechanical/A-3402"
ROUND = {"solid_bar": 0.8, "round_tube": 0.6}


def _formula(v, ctx):
    out = {}
    if v["shape"] == "webs":
        depth = need(v, "web_depth", "A section with webs")
        thickness = need(v, "web_thickness", "A section with webs")
        ratio, most = depth / thickness, 39.0 * sqrt(250.0 / v["proof_strength"])
        if ratio >= most:
            raise outside(
                CALC_ID,
                f"the web is slender: h_w/t_w = {ratio:.1f}, limit {most:.1f}.",
                "Slender webs buckle in shear. Use the rules of 6.7.4 for plate girders.",
            )
        left = depth - v["hole_sum"]
        if left <= 0.0:
            raise bad("The holes take the whole depth of the web.", "Check hole_sum.")
        soft = v["haz_depth"]
        if soft > left * (1.0 + EPS):
            raise bad("The soft depth is above the net depth of the web.", "It can be h_w − Σd at most.")
        lost = 1.0 - need(v, "haz_proof_factor", "A welded web") if soft > 0.0 else 0.0
        area = v["web_count"] * thickness * (left - lost * soft)
        out = {"web_ratio": ratio, "ratio_limit": most}
    else:
        area = ROUND[v["shape"]] * need(v, "area", "A bar or tube")
    resistance = area * v["proof_strength"] / (sqrt(3.0) * v["gamma_m1"]) / 1.0e3
    use = v["shear"] / resistance
    passes(ctx, use, "The section")
    if 0.5 < use <= 1.0:
        ctx.warn("reduce_bending", "The shear is above half of its resistance: lower the bending resistance (A-3403).")
    return {"utilization": use, "resistance": resistance, "shear_area": area, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Shear resistance of aluminium sections (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Shear area and shear resistance of aluminium sections with stocky webs, solid bars and round tubes by "
            "Eurocode 9, with holes and soft zones beside welds."
        ),
        keywords=(
            "aluminium shear resistance Eurocode 9",
            "shear area aluminum web HAZ",
            "V Rd aluminium section EN 1999",
            "欧标铝合金 受剪承载力",
            "EN 1999 铝 腹板 抗剪面积",
        ),
        inputs=(
            load("shear", "Design shear force.", "kN", "V_Ed"),
            choice("shape", "Section with webs, solid bar or round tube.", "webs", *ROUND),
            positive("web_depth", "Depth of the web between the flanges.", "mm", "h_w", required=False),
            positive("web_thickness", "Thickness of one web.", "mm", "t_w", required=False),
            positive(
                "web_count",
                "Number of equal webs.",
                "1",
                "n",
                whole=True,
                default=1,
                default_reason="One web.",
            ),
            load(
                "hole_sum",
                "Sum of the hole diameters along the shear plane of one web.",
                "mm",
                "Σd",
                default=0.0,
                default_reason="No holes.",
            ),
            load(
                "haz_depth",
                "Total depth of the soft zones in one web.",
                "mm",
                "b_haz",
                default=0.0,
                default_reason="No welds.",
            ),
            optional(RHO_O),
            positive(
                "area",
                "Bar or tube: area of the section; soft zones count with ρ_o.",
                "mm**2",
                "A_e",
                required=False,
            ),
            PROOF,
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("resistance", "Shear resistance.", "kN", "V_Rd"),
            Output("shear_area", "Shear area.", "mm**2", "A_v"),
            Output("web_ratio", "Depth over thickness of the web.", "1", "h_w/t_w", intermediate=True),
            Output("ratio_limit", "Ratio from which the web is slender.", "1", "r_w", intermediate=True),
        ),
        formulas=(
            "webs: A_v = n·t_w·(h_w − Σd − (1 − ρ_o)·b_haz)",
            "solid bar: A_v = 0.8·A_e; round tube: A_v = 0.6·A_e",
            "h_w/t_w < r_w = 39·√(250 MPa/f_o)",
            "V_Rd = A_v·f_o/(√3·γ_M1), U = V_Ed/V_Rd",
        ),
        assumptions=("The shear force acts in the plane of the webs, through the shear centre.",),
        limitations=(
            EN_NOTE,
            "Slender webs and webs with stiffeners are not covered.",
            "Twisting moments lower the shear resistance (6.2.7).",
        ),
        sources=(en1999("6.2.6", "Shear area and shear resistance."),),
        related=("mechanical/A-3403", "mechanical/A-3401", "mechanical/A-1203"),
        formula=_formula,
    )
)
