"""mechanical/G-7176 — unstiffened element or lip under a stress gradient, AISI S100-16 appendix 1, 1.2.2."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import s100
from .g7117_aisi_effective_width import reduction

CALC_ID = "mechanical/G-7176"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _refuse(code, text, hint):
    return CalcError(code, f"{CALC_ID}: {text} No result is returned.", hint=hint)


def _alternative(v, w, t, f):
    if v["compressed_edge"] != "free" or v["second_stress"] >= 0.0:
        raise _refuse(
            "invalid_value",
            "the C-section method needs compression at the free edge and tension at the web.",
            "Use method general for other stresses.",
        )
    flange, depth = v["flange_width"], v["section_depth"]
    if flange is None or depth is None:
        raise _refuse(
            "missing_input", "flange_width and section_depth are needed.", "Enter the overall sizes of the C-section."
        )
    if not 0.1 <= flange / depth <= 1.0:
        raise _refuse("out_of_scope", f"b_o/h_o = {flange / depth:.2f} is outside 0.1 to 1.0.", "Use method general.")
    k = 0.145 * flange / depth + 1.256
    _, lam = reduction(w, t, k, f)
    return k, lam, 1.0 if lam <= 0.856 else 0.925 / sqrt(lam)


def _general(v, w, t, f, psi):
    free = v["compressed_edge"] == "free"
    if v["second_stress"] >= 0.0:
        k = 0.57 - 0.21 * psi + 0.07 * psi**2 if free else 0.578 / (psi + 0.34)
        rho, lam = reduction(w, t, k, f)
        return k, lam, rho
    if free:
        k = 0.57 + 0.21 * psi + 0.07 * psi**2
        _, lam = reduction(w, t, k, f)
        full = 1.0 + psi
        return k, lam, 1.0 if lam <= 0.673 * full else full * (1.0 - 0.22 * full / lam) / lam
    k = 1.70 + 5.0 * psi + 17.1 * psi**2
    rho, lam = reduction(w, t, k, f)
    return k, lam, 1.0 if psi >= 1.0 else (1.0 - psi) * rho + psi


def _formula(v, ctx):
    w, t, f1, f2 = v["flat_width"], v["thickness"], v["edge_stress"], v["second_stress"]
    if w / t > 60.0:
        raise _refuse("out_of_scope", f"w/t = {w / t:.0f} is above 60.", "Use a thicker sheet or add a lip.")
    if f2 > f1:
        raise _refuse("invalid_value", "second_stress is above edge_stress.", "edge_stress is the larger compression.")
    f = v["design_stress"] or f1
    if f > f1 * (1 + 1e-6):
        raise _refuse(
            "invalid_value",
            "design_stress is above edge_stress.",
            "It is the stress at the edge of the effective part.",
        )
    psi = abs(f2 / f1)
    if v["method"] == "c_section_alternative":
        k, lam, rho = _alternative(v, w, t, f)
    else:
        k, lam, rho = _general(v, w, t, f, psi)
    return {
        "effective_width": rho * w,
        "reduction": rho,
        "removed_width": w - rho * w,
        "plate_coefficient": k,
        "slenderness": lam,
        "stress_ratio": psi,
        "width_to_thickness": w / t,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of an unstiffened element or lip under a stress gradient (AISI S100)",
        version="1.0.0",
        summary=(
            "Effective width of a cold-formed flange or lip with one free edge when the stress changes over its width, as in "
            "a C-section bent about its weak axis or a lip in bending."
        ),
        keywords=(
            "unstiffened element stress gradient effective width",
            "C-section weak axis bending flange effective width",
            "edge stiffener lip stress gradient plate buckling coefficient",
            "AISI S100 1.2.2",
            "悬伸板件 应力梯度 有效宽度",
            "槽钢 绕弱轴受弯 翼缘 有效宽度 冷弯",
            "卷边 应力不均匀 屈曲系数 AISI S100",
        ),
        inputs=(
            Param(
                "compressed_edge",
                "Edge with the larger compression: the free edge, or the edge at the web.",
                kind="choice",
                choices=("free", "supported"),
            ),
            Param("flat_width", "Flat width of the element.", unit="mm", symbol="w", **_POS),
            Param("thickness", "Thickness.", unit="mm", symbol="t", **_POS),
            Param("edge_stress", "Larger compressive stress, at one edge.", unit="MPa", symbol="f_1", **_POS),
            Param("second_stress", "Stress at the other edge, tension negative.", unit="MPa", symbol="f_2"),
            Param(
                "design_stress",
                "Greatest compression on the effective part. Equal to f_1 when left out, on the safe side.",
                unit="MPa",
                symbol="f",
                required=False,
                **_POS,
            ),
            Param(
                "method",
                "The general rule, or the alternative for the flanges of plain C-sections.",
                kind="choice",
                choices=("general", "c_section_alternative"),
                default="general",
                default_reason="It holds for every element with one free edge.",
            ),
            Param(
                "flange_width",
                "Overall flange width of the plain C-section, for the alternative.",
                unit="mm",
                symbol="b_o",
                required=False,
                **_POS,
            ),
            Param(
                "section_depth",
                "Overall depth of the plain C-section, for the alternative.",
                unit="mm",
                symbol="h_o",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width, measured from the supported edge.", "mm", "b"),
            Output("reduction", "Reduction factor.", "1", "ρ"),
            Output("removed_width", "Width at the free edge that does not count.", "mm", "w − b"),
            Output("plate_coefficient", "Plate buckling coefficient.", "1", "k", intermediate=True),
            Output("slenderness", "Slenderness.", "1", "λ", intermediate=True),
            Output("stress_ratio", "Ratio of the edge stresses, without sign.", "1", "ψ", intermediate=True),
            Output("width_to_thickness", "Flat width over thickness.", "1", "w/t", intermediate=True),
        ),
        formulas=(
            "b = ρ·w, ψ = |f_2/f_1|, λ = √(f/F_cr), F_cr = k·π²·E/(12·(1 − 0.3²))·(t/w)²",
            "Both edges compressed: ρ = (1 − 0.22/λ)/λ ≤ 1",
            "k = 0.578/(ψ + 0.34) (more at the web), 0.57 − 0.21·ψ + 0.07·ψ² (more at the free edge)",
            "Free edge compressed, tension at the web: k = 0.57 + 0.21·ψ + 0.07·ψ²",
            "ρ = (1 + ψ)·[1 − 0.22·(1 + ψ)/λ]/λ for λ > 0.673·(1 + ψ), otherwise 1",
            "Web side compressed, tension at the free edge: k = 1.70 + 5·ψ + 17.1·ψ²",
            "ρ = (1 − ψ)·(1 − 0.22/λ)/λ + ψ for λ > 0.673 and ψ < 1, otherwise 1",
            "Plain C-section: k = 0.145·b_o/h_o + 1.256, ρ = 0.925/√λ for λ > 0.856",
        ),
        assumptions=(
            "E = 203 000 MPa. The edge stresses belong to the effective section. For a plain C-section in which only the "
            "flanges are reduced they may be taken on the gross section, with f = f_1.",
            "For deflections, enter the stresses under service load.",
        ),
        limitations=(
            "w/t up to 60. The element has no lip.",
            "For a plain C-section with the web side compressed the standard also allows the rule for webs, "
            "in mechanical/G-7117.",
            "The section modulus of the effective section, and its neutral axis, are separate steps.",
        ),
        sources=(s100("appendix 1, 1.2.2, equations 1.2.2-1 to 1.2.2-11"),),
        related=("mechanical/G-7117", "mechanical/G-7175", "mechanical/G-7119"),
        formula=_formula,
    )
)
