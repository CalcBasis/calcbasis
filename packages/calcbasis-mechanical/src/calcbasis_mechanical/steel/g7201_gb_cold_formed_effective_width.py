"""mechanical/G-7201 — GB 50018 effective width-to-thickness ratio of compressed plate elements (clause 5.6)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7201"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50018 = Source(
    title="GB 50018-2002, Technical code of cold-formed thin-wall steel structures (冷弯薄壁型钢结构技术规范)",
    publisher="Ministry of Construction of the PRC",
    license_status="method_cited",
    section="5.6.1 to 5.6.5, expressions (5.6.1-1) to (5.6.1-3), (5.6.2-1) to (5.6.2-8), (5.6.3-1) to (5.6.3-3), "
    "(5.6.5-1) to (5.6.5-3), table 5.6.4",
    note="b_e/t = b_c/t for b/t ≤ 18αρ; (√(21.8αρ/(b/t)) − 0.1)·b_c/t for 18αρ < b/t < 38αρ; 25αρ/(b/t)·b_c/t "
    "for b/t ≥ 38αρ. α = 1.15 − 0.15ψ (α = 1.15 for ψ < 0), ψ = σ_min/σ_max; b_c = b for ψ ≥ 0, b/(1 − ψ) "
    "otherwise; ρ = √(205k_1·k/σ_1). k: stiffened 7.8 − 8.15ψ + 4.35ψ² (1 ≥ ψ > 0), 7.8 − 6.29ψ + 9.78ψ² "
    "(0 ≥ ψ ≥ −1); partially stiffened, maximum at the supported edge 5.89 − 11.59ψ + 6.68ψ², at the lip edge "
    "1.15 − 0.22ψ + 0.045ψ²; unstiffened, maximum at the supported edge 1.70 − 3.025ψ + 1.75ψ² (1 ≥ ψ > 0), "
    "1.70 − 1.75ψ + 55ψ² (0 ≥ ψ > −0.4), 6.07 − 9.51ψ + 8.33ψ² (−0.4 ≥ ψ ≥ −1), at the free edge "
    "0.567 − 0.213ψ + 0.071ψ²; ψ < −1 is taken as −1. k_1 = 1/√ξ (ξ ≤ 1.1), 0.11 + 0.93/(ξ − 0.05)² (ξ > 1.1), "
    "ξ = (c/b)·√(k/k_c), capped at 1.7, 2.4 and 3.0 for stiffened, partially stiffened and unstiffened "
    "elements, and taken at the cap when the single adjacent element is in tension. b_e1 = 2b_e/(5 − ψ) for "
    "stiffened elements with ψ ≥ 0, otherwise b_e1 = 0.4b_e; b_e2 = b_e − b_e1 (0.6b_e). Lips: a/t ≤ 12 and "
    "at least the table 5.6.4 value for the flange b/t. Method cited; text not reproduced. Checked against a "
    "public online copy of the text of GB 50018-2002 on 2026-12-20.",
)

OWN = Source(
    title="CalcBasis note: interpolation of the minimum lip ratio",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="(5.6.1-2) exceeds b_c by up to 0.05 % just above b/t = 18αρ; b_e is capped at b_c. Table 5.6.4 lists a/t at b/t = 15, 20, ..., 60. Between columns the minimum a/t is interpolated "
    "linearly; below b/t = 15 the first column is used; above 60 the table is left and a warning is given.",
)

TYPES = (
    "stiffened",
    "partially_stiffened_support",
    "partially_stiffened_lip",
    "unstiffened_support",
    "unstiffened_free",
)
ADJACENT = ("none", "in_tension") + TYPES
_CAP = {"stiffened": 1.7, "partially": 2.4, "unstiffened": 3.0}
LIP_BT = (15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0, 55.0, 60.0)
LIP_AT = (5.4, 6.3, 7.2, 8.0, 8.5, 9.0, 9.5, 10.0, 10.5, 11.0)


def buckling_factor(kind: str, psi: float) -> float:
    """k of clause 5.6.2; ψ below −1 is taken as −1."""
    p = max(psi, -1.0)
    if kind == "stiffened":
        return 7.8 - 8.15 * p + 4.35 * p**2 if p > 0 else 7.8 - 6.29 * p + 9.78 * p**2
    if kind == "partially_stiffened_support":
        return 5.89 - 11.59 * p + 6.68 * p**2
    if kind == "partially_stiffened_lip":
        return 1.15 - 0.22 * p + 0.045 * p**2
    if kind == "unstiffened_support":
        if p > 0:
            return 1.70 - 3.025 * p + 1.75 * p**2
        if p > -0.4:
            return 1.70 - 1.75 * p + 55.0 * p**2
        return 6.07 - 9.51 * p + 8.33 * p**2
    return 0.567 - 0.213 * p + 0.071 * p**2


def restraint_cap(kind: str) -> float:
    return _CAP[kind.split("_")[0]]


def restraint_factor(xi: float, cap: float) -> float:
    """k_1 of clause 5.6.3, not above the cap k_1'."""
    k1 = 1.0 / math.sqrt(xi) if xi <= 1.1 else 0.11 + 0.93 / (xi - 0.05) ** 2
    return min(k1, cap)


def effective_ratio(bt: float, bct: float, alpha: float, rho: float) -> float:
    """b_e/t by (5.6.1-1) to (5.6.1-3)."""
    ar = alpha * rho
    if bt <= 18.0 * ar:
        return bct
    if bt < 38.0 * ar:
        return min((math.sqrt(21.8 * ar / bt) - 0.1) * bct, bct)
    return 25.0 * ar / bt * bct


def min_lip_ratio(bt: float) -> float:
    if bt <= LIP_BT[0]:
        return LIP_AT[0]
    for i in range(1, len(LIP_BT)):
        if bt <= LIP_BT[i]:
            x0, x1, y0, y1 = LIP_BT[i - 1], LIP_BT[i], LIP_AT[i - 1], LIP_AT[i]
            return y0 + (y1 - y0) * (bt - x0) / (x1 - x0)
    return LIP_AT[-1]


def _formula(v, ctx):
    b, t, kind = v["width"], v["thickness"], v["element_type"]
    smax, smin, s1 = v["max_stress"], v["min_stress"], v["control_stress"]
    if smin > smax:
        raise CalcError(
            "invalid_value",
            "σ_min is larger than σ_max.",
            hint="σ_max is the larger compressive stress at one edge; σ_min the stress at the other (tension negative).",
        )
    psi = smin / smax
    alpha = 1.15 if psi < 0 else 1.15 - 0.15 * psi
    bc = b if psi >= 0 else b / (1.0 - psi)
    k = buckling_factor(kind, psi)
    cap = restraint_cap(kind)
    adj = v["adjacent_type"]
    out = {}
    if adj == "none":
        k1 = 1.0
    elif adj == "in_tension":
        if kind == "stiffened":
            raise CalcError(
                "invalid_value",
                "The rule for an adjacent element in tension applies to elements with one adjacent element only.",
                hint="For a stiffened element enter the more compressed adjacent element and its stress ratio.",
            )
        k1 = cap
    else:
        c = v.get("adjacent_width")
        if c is None:
            raise CalcError(
                "missing_input",
                "The adjacent element width c is needed for the restraint factor k_1.",
                hint="Give adjacent_width, or set adjacent_type to none to take k_1 = 1.",
            )
        kc = buckling_factor(adj, v["adjacent_stress_ratio"])
        xi = c / b * math.sqrt(k / kc)
        k1 = restraint_factor(xi, cap)
        out.update({"adjacent_buckling_factor": kc, "restraint_parameter": xi})
    rho = math.sqrt(205.0 * k1 * k / s1)
    bt = b / t
    bet = effective_ratio(bt, bc / t, alpha, rho)
    be = bet * t
    if kind == "stiffened" and psi >= 0:
        be1 = 2.0 * be / (5.0 - psi)
    else:
        be1 = 0.4 * be
    out.update(
        {
            "stress_ratio": psi,
            "alpha": alpha,
            "compressed_width": bc,
            "buckling_factor": k,
            "restraint_factor": k1,
            "rho": rho,
            "effective_ratio": bet,
            "effective_width": be,
            "effective_width_1": be1,
            "effective_width_2": be - be1,
            "ineffective_width": bc - be,
        }
    )
    if be < bc:
        ctx.warn("partly_effective", f"Only {be:.1f} mm of the {bc:.1f} mm compressed width is effective.")
    a = v.get("lip_height")
    if a is not None:
        if not kind.startswith("partially"):
            raise CalcError(
                "invalid_value",
                "A lip height only applies to partially stiffened elements.",
                hint="Choose a partially_stiffened element type, or leave lip_height out.",
            )
        need = min_lip_ratio(bt)
        out["min_lip_ratio"] = need
        out["lip_ratio"] = a / t
        if bt > LIP_BT[-1]:
            ctx.warn("lip_table_exceeded", "b/t exceeds 60, the last column of table 5.6.4.")
        if a / t < need:
            ctx.warn("lip_too_small", f"a/t = {a / t:.1f} is below the minimum {need:.2f} of table 5.6.4.")
        if a / t > 12.0:
            ctx.warn("lip_too_slender", f"a/t = {a / t:.1f} exceeds 12 (clause 5.6.4).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of compressed plate elements of cold-formed members (GB 50018 5.6)",
        version="1.0.0",
        summary=(
            "Effective width of a stiffened, partially stiffened (lipped) or unstiffened plate element of a "
            "cold-formed thin-walled member by GB 50018-2002 clause 5.6: the stress gradient ψ, the buckling "
            "factor k, the plate-group restraint factor k_1 from the adjacent element, the effective "
            "width-to-thickness ratio and its split b_e1, b_e2, with the lip size check of table 5.6.4."
        ),
        keywords=(
            "GB 50018 effective width",
            "cold-formed steel effective width",
            "plate group restraint factor",
            "lipped channel flange",
            "冷弯薄壁型钢",
            "有效宽厚比",
            "板组约束系数",
            "部分加劲板件",
            "受压板件稳定系数",
            "卷边最小高厚比",
        ),
        inputs=(
            Param("width", "Width b of the plate element (flat width).", unit="mm", symbol="b", **_POS),
            Param("thickness", "Thickness t.", unit="mm", symbol="t", **_POS),
            Param(
                "element_type",
                "stiffened: both edges connected; partially_stiffened_support / _lip: one edge connected, the "
                "other lipped, maximum stress at the supported / lipped edge; unstiffened_support / _free: one "
                "edge free, maximum stress at the supported / free edge.",
                kind="choice",
                choices=TYPES,
            ),
            Param(
                "max_stress",
                "Larger compressive stress σ_max at an edge (positive).",
                unit="MPa",
                symbol="σ_max",
                **_POS,
            ),
            Param(
                "min_stress",
                "Stress σ_min at the other edge, compression positive, tension negative.",
                unit="MPa",
                symbol="σ_min",
            ),
            Param(
                "control_stress",
                "σ_1 of clause 5.6.7 or 5.6.8: φ·f for axial members; f, or the stress scaled by ψ, for "
                "members in bending.",
                unit="MPa",
                symbol="σ_1",
                **_POS,
            ),
            Param(
                "adjacent_type",
                "none: take k_1 = 1; in_tension: the single adjacent element is in tension; otherwise the type "
                "of the adjacent element (for a stiffened element, the more compressed one).",
                kind="choice",
                choices=ADJACENT,
                default="none",
                default_reason="Clause 5.6.1 allows k_1 = 1 when the restraint of adjacent elements is ignored.",
            ),
            Param("adjacent_width", "Width c of the adjacent element.", unit="mm", symbol="c", required=False, **_POS),
            Param(
                "adjacent_stress_ratio",
                "Stress ratio ψ_c of the adjacent element, for its k_c.",
                symbol="ψ_c",
                default=1.0,
                default_reason="Uniform compression in the adjacent element.",
                hard_max=1.0,
            ),
            Param(
                "lip_height",
                "Lip height a, for a partially stiffened element. Optional.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width b_e.", "mm", "b_e"),
            Output("effective_width_1", "Part b_e1 next to the more compressed edge (figure 5.6.5).", "mm", "b_e1"),
            Output("effective_width_2", "Part b_e2.", "mm", "b_e2"),
            Output("ineffective_width", "Width b_c − b_e deducted.", "mm", "b_c − b_e"),
            Output("effective_ratio", "b_e/t.", "1", "b_e/t"),
            Output("min_lip_ratio", "Minimum a/t from table 5.6.4.", "1", "(a/t)_min"),
            Output("lip_ratio", "a/t of the lip.", "1", "a/t"),
            Output("stress_ratio", "ψ = σ_min/σ_max.", "1", "ψ", intermediate=True),
            Output("alpha", "α = 1.15 − 0.15ψ.", "1", "α", intermediate=True),
            Output("compressed_width", "Compressed width b_c.", "mm", "b_c", intermediate=True),
            Output("buckling_factor", "Buckling factor k.", "1", "k", intermediate=True),
            Output(
                "adjacent_buckling_factor",
                "Buckling factor k_c of the adjacent element.",
                "1",
                "k_c",
                intermediate=True,
            ),
            Output("restraint_parameter", "ξ = (c/b)√(k/k_c).", "1", "ξ", intermediate=True),
            Output("restraint_factor", "Plate-group restraint factor k_1.", "1", "k_1", intermediate=True),
            Output("rho", "ρ = √(205k_1k/σ_1).", "1", "ρ", intermediate=True),
        ),
        formulas=(
            "ψ = σ_min/σ_max; α = 1.15 − 0.15ψ (ψ < 0: 1.15); b_c = b (ψ ≥ 0), b/(1 − ψ) (ψ < 0)",
            "k by (5.6.2-1) to (5.6.2-8), e.g. stiffened k = 7.8 − 8.15ψ + 4.35ψ² (1 ≥ ψ > 0)",
            "ξ = (c/b)√(k/k_c); k_1 = 1/√ξ (ξ ≤ 1.1), 0.11 + 0.93/(ξ − 0.05)² (ξ > 1.1), ≤ k_1'",
            "ρ = √(205k_1k/σ_1)",
            "b/t ≤ 18αρ: b_e = b_c; 18αρ < b/t < 38αρ: b_e/t = (√(21.8αρ/(b/t)) − 0.1)·b_c/t",
            "b/t ≥ 38αρ: b_e/t = 25αρ/(b/t)·b_c/t",
            "b_e1 = 2b_e/(5 − ψ) (stiffened, ψ ≥ 0), otherwise 0.4b_e; b_e2 = b_e − b_e1",
        ),
        assumptions=(
            "σ_1 is entered by the user: φ·f for axial members (clause 5.6.7), or by clause 5.6.8 for members in "
            "bending; φ needs table A.1.1, which is not reproduced here.",
            "k_1' = 1.7, 2.4 and 3.0 for stiffened, partially stiffened and unstiffened elements.",
            "The minimum lip ratio is interpolated linearly in table 5.6.4 (CalcBasis note).",
            "Just above b/t = 18αρ, (5.6.1-2) gives b_e slightly above b_c; b_e is capped at b_c (CalcBasis note).",
        ),
        limitations=(
            "The effective section properties of the whole member are not assembled here.",
            "Holes in stiffened elements (commentary to 5.2.1) are not covered.",
        ),
        sources=(GB_50018, OWN),
        related=("mechanical/G-7001", "mechanical/G-7007", "mechanical/G-2306"),
        formula=_formula,
    )
)
