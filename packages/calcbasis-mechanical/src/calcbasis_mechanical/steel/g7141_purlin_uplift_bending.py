"""mechanical/G-7141 — C- or Z-purlin with the panel on its tension flange, AISI S100-16 I6.2.1 and I6.2.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._aisi_purlin import check_range, require
from ._aisi_s100 import available, basis_param, s100

CALC_ID = "mechanical/G-7141"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def panel_factor(section: str, span_type: str, depth: float) -> float:
    """Reduction factor R for a panel fastened through to the flange."""
    if span_type == "continuous":
        return 0.60 if section == "C" else 0.70
    if depth <= 165.1 * (1 + 1e-6):
        return 0.70
    if depth <= 216.0 * (1 + 1e-6):
        return 0.65
    return 0.40 if section == "C" else 0.50


def _formula(v, ctx):
    out = {}
    basis = v["design_basis"]
    if v["panel"] == "standing_seam":
        r = require(
            CALC_ID, v["tested_factor"], "tested_factor", "Take R from uplift tests of the roof system (AISI S908)."
        )
        insulation = 1.0
        if basis == "LSD":
            ctx.warn("not_for_canada", "The rule for standing seam roofs applies in the United States and Mexico only.")
    else:
        d, t, b = v["depth"], v["thickness"], v["flange_width"]
        check_range(CALC_ID, "depth", d, None, 305.0, " mm")
        check_range(CALC_ID, "depth over thickness", d / t, 60.0, 170.0)
        check_range(CALC_ID, "depth over flange width", d / b, 2.8, 5.5)
        check_range(CALC_ID, "flange width", b, 53.97, None, " mm")
        check_range(CALC_ID, "flat width of the flange over thickness", v["flange_flat_width"] / t, 16.0, 43.0)
        check_range(CALC_ID, "span", v["span"], None, 10.06, " m")
        check_range(CALC_ID, "insulation thickness", v["insulation_thickness"], None, 152.4, " mm")
        if v["tensile_ratio"] is not None:
            check_range(CALC_ID, "tensile strength over yield stress", v["tensile_ratio"], 1.08, None)
        insulation = 1.0
        if v["span_type"] == "continuous":
            lap = require(
                CALC_ID, v["lap_length"], "lap_length", "Distance from the centre of the support to the end of the lap."
            )
            check_range(CALC_ID, "lap length over depth", lap / d, 1.5, None)
        else:
            insulation = 1.0 - 0.0004 * v["insulation_thickness"]
        r = panel_factor(v["section_type"], v["span_type"], d)
    out["panel_factor"] = r
    out["insulation_factor"] = insulation
    out["reduction"] = r * insulation
    out["nominal_strength"] = r * insulation * v["local_strength"]
    out["available_strength"] = available(out["nominal_strength"], basis, (0.90, 1.67, 0.90))
    if v["moment"] is not None:
        out["utilisation"] = v["moment"] / out["available_strength"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The moment is greater than the available strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="C- and Z-purlins under uplift with the roof panel on the tension flange (AISI S100)",
        version="1.0.1",
        summary=(
            "Bending strength of a cold-formed C- or Z-purlin or girt whose tension flange is fastened to the panel and whose "
            "compression flange is free, as under wind suction: the R factor with its limits and the effect of the insulation."
        ),
        keywords=(
            "purlin uplift bending strength R factor",
            "girt wind suction through-fastened panel",
            "AISI S100 I6.2.1 tension flange attached to deck",
            "Z-purlin compression flange unbraced",
            "standing seam roof purlin R factor AISI S908",
            "美标 AISI C形 Z形 檩条 风吸力 折减系数 R",
            "屋面板 自攻钉 受拉翼缘 檩条 受弯承载力 AISI S100",
            "直立锁边 檩条 折减系数",
        ),
        inputs=(
            basis_param(),
            Param(
                "panel",
                "Panel fastened through to the flange, or a standing seam roof with a tested factor.",
                kind="choice",
                choices=("through_fastened", "standing_seam"),
                default="through_fastened",
                default_reason="The case with R factors in the specification.",
            ),
            Param("section_type", "C-section or Z-section.", kind="choice", choices=("C", "Z")),
            Param(
                "span_type",
                "Simple span, or continuous with laps at the supports. "
                "Take simple where the next span differs by more than 20 %.",
                kind="choice",
                choices=("simple", "continuous"),
            ),
            Param("depth", "Depth of the section.", unit="mm", symbol="d", **_POS),
            Param("flange_width", "Width of the flange.", unit="mm", symbol="b", **_POS),
            Param("flange_flat_width", "Flat width of the flange between the bends.", unit="mm", symbol="w", **_POS),
            Param("thickness", "Thickness of the steel without coating.", unit="mm", symbol="t", **_POS),
            Param("span", "Span of the member.", unit="m", symbol="L", **_POS),
            Param(
                "local_strength",
                "Nominal bending strength with local buckling only, for F_n = F_y.",
                unit="kN*m",
                symbol="M_nlo",
                **_POS,
            ),
            Param(
                "insulation_thickness",
                "Thickness of the glass fibre blanket between panel and member before it is pressed.",
                unit="mm",
                symbol="t_i",
                default=0.0,
                default_reason="No insulation under the panel.",
                hard_min=0.0,
            ),
            Param(
                "lap_length",
                "Continuous member: lap in each direction from the centre of the support.",
                unit="mm",
                symbol="l_p",
                required=False,
                **_POS,
            ),
            Param(
                "tensile_ratio",
                "Tensile strength over design yield stress, to check its limit.",
                unit="1",
                symbol="F_u/F_y",
                required=False,
                **_POS,
            ),
            Param(
                "tested_factor",
                "Standing seam roof: R from tests.",
                unit="1",
                symbol="R_t",
                required=False,
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "moment",
                "Moment from the uplift, for the utilisation.",
                unit="kN*m",
                symbol="M",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "Available bending strength.", "kN*m", "M_a"),
            Output("nominal_strength", "Nominal bending strength.", "kN*m", "M_n"),
            Output("reduction", "Whole factor R·r on the strength, panel and insulation together.", "1", "R·r"),
            Output("utilisation", "Moment over available strength.", "1", "M/M_a"),
            Output("panel_factor", "Reduction factor of the panel.", "1", "R", intermediate=True),
            Output("insulation_factor", "Factor of the insulation.", "1", "r", intermediate=True),
        ),
        formulas=(
            "M_n = R·r·M_nlo",
            "Simple span: R = 0.70 (d ≤ 165 mm), 0.65 (d ≤ 216 mm)",
            "Simple span, 216 < d ≤ 305 mm: R = 0.50 (Z), 0.40 (C)",
            "Continuous: R = 0.60 (C), 0.70 (Z)",
            "r = 1 − 0.0004·t_i for a simple span (t_i in mm), 1 when continuous",
            "M_a = 0.90·M_n (LRFD, LSD) or M_n/1.67 (ASD)",
        ),
        assumptions=(
            "Both flanges have edge stiffeners and are held against moving sideways at the supports.",
            "Panels are steel, at least 0.46 mm thick with ribs at least 29 mm deep, not more than 305 mm apart, F_y of 340 MPa or more.",
            "Fasteners are at least No. 12 screws or 4.76 mm rivets with 12.7 mm washers, not standoff screws, spaced 305 mm or less.",
            "The fasteners sit near the middle of the flange next to the high rib.",
        ),
        limitations=(
            "Not for the part of a continuous member between a support and the inflection point, nor for a cantilever.",
            "Distortional buckling and combined bending and torsion are inside the R factors and are not checked again.",
            "Outside the limits of the tests no result is given. Shear, web crippling and the panel need their own checks.",
        ),
        sources=(s100("I6.2.1, table I6.2.1-1, Appendix A I6.2.2"),),
        related=("mechanical/G-7119", "mechanical/G-7142", "mechanical/G-7143", "mechanical/G-7302"),
        formula=_formula,
    )
)
