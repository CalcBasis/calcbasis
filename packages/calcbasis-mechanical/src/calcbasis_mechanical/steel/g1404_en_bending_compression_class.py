"""mechanical/G-1404 — class of parts in bending and compression, EN 1993-1-1 table 5.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5005_en_outstand_element_effective_width import outstand_factor

CALC_ID = "mechanical/G-1404"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
PARTS = ("internal", "outstand_tip_compression", "outstand_tip_tension", "angle")

EN_TABLE_5_2 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1, table 5.2 (Maximum width-to-thickness "
    "ratios for compression parts)",
    publisher="CEN",
    license_status="method_cited",
    section="Table 5.2 sheets 1 to 3 (with AC2); EN 1993-1-5 table 4.2 for k_σ",
    note="Internal parts in bending and compression: class 1 c/t ≤ 396ε/(13α − 1) for α > 0.5, 36ε/α for α ≤ 0.5; "
    "class 2 456ε/(13α − 1) and 41.5ε/α; class 3 42ε/(0.67 + 0.33ψ) for ψ > −1, 62ε(1 − ψ)√(−ψ) for ψ ≤ −1. "
    "Outstand flanges: tip in compression class 1 9ε/α, class 2 10ε/α; tip in tension 9ε/(α√α), 10ε/(α√α); class 3 "
    "21ε√k_σ with k_σ from EN 1993-1-5. Angles in compression, class 3: h/t ≤ 15ε and (b + h)/(2t) ≤ 11.5ε (AC2). "
    "ε = √(235/f_y). Method cited; table not reproduced. Checked against the text of EN 1993-1-1:2005 (BS EN copy "
    "with the corrigenda) on 2026-12-19; the 2022 edition changed some limits.",
)


def internal_limits(alpha: float, psi: float, eps: float) -> tuple[float, float, float]:
    if alpha > 0.5:
        c1, c2 = 396.0 * eps / (13.0 * alpha - 1.0), 456.0 * eps / (13.0 * alpha - 1.0)
    else:
        c1, c2 = 36.0 * eps / alpha, 41.5 * eps / alpha
    c3 = 42.0 * eps / (0.67 + 0.33 * psi) if psi > -1.0 else 62.0 * eps * (1.0 - psi) * math.sqrt(-psi)
    return c1, c2, c3


def outstand_limits(alpha: float, psi: float, eps: float, tip_compression: bool) -> tuple[float, float, float, float]:
    div = alpha if tip_compression else alpha * math.sqrt(alpha)
    k = outstand_factor(psi, tip_compression)
    return 9.0 * eps / div, 10.0 * eps / div, 21.0 * eps * math.sqrt(k), k


def _formula(v, ctx):
    part, fy = v["part"], v["yield_strength"]
    if part not in PARTS:
        raise CalcError("invalid_value", "part is not recognised.", hint="Use " + ", ".join(PARTS) + ".")
    eps = math.sqrt(235.0 / fy)
    out: dict[str, float] = {"epsilon": eps}
    if part == "angle":
        if v["other_leg"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: other_leg (b) is needed for an angle; width_to_thickness is h/t of the longer leg. "
                "No result is returned.",
                hint="Give the shorter leg b; h is width_to_thickness × thickness.",
            )
        t = v["thickness"]
        if t is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: thickness is needed for an angle. No result is returned.",
                hint="Give the leg thickness t.",
            )
        h = v["width_to_thickness"] * t
        mean = (v["other_leg"] + h) / (2.0 * t)
        out.update({"limit_class_3": 15.0 * eps, "mean_leg_ratio": mean, "limit_mean_leg": 11.5 * eps})
        ok = v["width_to_thickness"] <= 15.0 * eps * (1 + 1e-12) and mean <= 11.5 * eps * (1 + 1e-12)
        out["section_class"] = 3.0 if ok else 4.0
        ctx.warn(
            "angle_class_1_2",
            "Sheet 3 gives only the class 3 limit for angles; classes 1 and 2 follow the "
            "outstand flange rules of sheet 2.",
        )
        if not ok:
            ctx.warn("class_4", "The angle is class 4: use effective widths (EN 1993-1-5).")
        return out
    alpha, psi = v["plastic_ratio"], v["stress_ratio"]
    if alpha is None or psi is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: plastic_ratio (α) and stress_ratio (ψ) are needed for this part. No result is returned.",
            hint="α is the compressed fraction of c at the plastic stage; ψ the elastic edge stress ratio.",
        )
    if part == "internal":
        limits = internal_limits(alpha, psi, eps)
    else:
        if psi < -1.0 - 1e-12:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: k_σ of EN 1993-1-5 table 4.2 for outstands is given for ψ ≥ −1. No result is returned.",
                hint="Check ψ = σ2/σ1 with σ1 the larger compression.",
            )
        *limits, k = outstand_limits(alpha, psi, eps, part == "outstand_tip_compression")
        out["buckling_factor"] = k
    ratio = v["width_to_thickness"]
    cls = 4
    for i, bound in enumerate(limits, start=1):
        if ratio <= bound * (1 + 1e-12):
            cls = i
            break
    out.update(
        {
            "section_class": float(cls),
            "limit_class_1": limits[0],
            "limit_class_2": limits[1],
            "limit_class_3": limits[2],
        }
    )
    if cls == 4:
        ctx.warn("class_4", "The part is class 4: use effective widths (EN 1993-1-5).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Class of parts in bending and compression, with α and ψ (EN 1993-1-1 table 5.2)",
        version="1.0.0",
        summary=(
            "Classifies a web or flange under combined bending and compression by EN 1993-1-1 table 5.2: internal "
            "parts with the plastic ratio α (classes 1, 2) and the elastic stress ratio ψ (class 3), outstand "
            "flanges with the tip in compression or tension (class 3 through k_σ of EN 1993-1-5), and angles in "
            "compression (h/t and (b + h)/2t)."
        ),
        keywords=(
            "EN 1993-1-1 table 5.2",
            "section classification bending and compression",
            "web class alpha psi",
            "outstand flange tip in tension",
            "class 3 limit 42 epsilon",
            "angle class 3",
            "欧标",
            "截面分类",
            "压弯腹板分类",
            "宽厚比限值",
            "外伸翼缘",
        ),
        inputs=(
            Param("part", "Part type of table 5.2.", kind="choice", choices=PARTS),
            Param("width_to_thickness", "c/t (for an angle: h/t of the longer leg).", unit="1", symbol="c/t", **_POS),
            Param("yield_strength", "Yield strength f_y.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "plastic_ratio",
                "α: compressed fraction of c with the part fully plastic (internal and outstand parts).",
                unit="1",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "stress_ratio",
                "ψ = σ2/σ1 of the elastic stresses at the edges, σ1 the larger compression (1 for uniform).",
                unit="1",
                symbol="ψ",
                required=False,
                hard_max=1.0,
            ),
            Param("thickness", "Leg thickness t (angles).", unit="mm", symbol="t", required=False, **_POS),
            Param("other_leg", "Shorter leg b (angles).", unit="mm", symbol="b", required=False, **_POS),
        ),
        outputs=(
            Output("section_class", "Class 1 to 4.", "1"),
            Output("limit_class_1", "Class 1 limit of c/t.", "1"),
            Output("limit_class_2", "Class 2 limit of c/t.", "1"),
            Output("limit_class_3", "Class 3 limit of c/t (h/t for an angle).", "1"),
            Output("buckling_factor", "k_σ for an outstand (EN 1993-1-5 table 4.2).", "1", "k_σ"),
            Output("mean_leg_ratio", "(b + h)/(2t) of an angle.", "1"),
            Output("limit_mean_leg", "11.5ε for an angle.", "1"),
            Output("epsilon", "ε = √(235/f_y).", "1", "ε", intermediate=True),
        ),
        formulas=(
            "internal, α > 0.5: c/t ≤ 396ε/(13α − 1) (class 1), 456ε/(13α − 1) (class 2)",
            "internal, α ≤ 0.5: c/t ≤ 36ε/α (class 1), 41.5ε/α (class 2)",
            "internal class 3: 42ε/(0.67 + 0.33ψ) (ψ > −1),   62ε(1 − ψ)√(−ψ) (ψ ≤ −1)",
            "outstand: 9ε/α, 10ε/α (tip in compression);   9ε/(α√α), 10ε/(α√α) (tip in tension)",
            "outstand class 3: c/t ≤ 21ε√k_σ",
            "angle class 3: h/t ≤ 15ε and (b + h)/(2t) ≤ 11.5ε;   ε = √(235/f_y)",
        ),
        assumptions=(
            "α and ψ are worked out by the user from the section and its forces; ψ ≤ −1 for internal parts applies "
            "where σ ≤ f_y or the tensile strain exceeds f_y/E (table 5.2 footnote).",
        ),
        limitations=(
            "Uniform compression or pure bending alone, and tubes, are covered by G-1403.",
            "Angles in continuous contact with other components are outside sheet 3.",
            "Follows EN 1993-1-1:2005; the 2022 edition changed some limits.",
        ),
        sources=(EN_TABLE_5_2,),
        related=("mechanical/G-1403", "mechanical/G-5004", "mechanical/G-5005"),
        formula=_formula,
    )
)
