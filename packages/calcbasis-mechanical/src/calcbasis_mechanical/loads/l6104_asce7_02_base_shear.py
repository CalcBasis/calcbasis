"""mechanical/L-6104 — seismic response coefficient and base shear, ASCE 7-02 9.5.5.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6104"


def response_coefficient(sds, sd1, s1, period, rf, imp, near_fault):
    """C_s and the governing equation: 1 plateau, 2 period, 3 minimum, 4 minimum for categories E and F."""
    parts = {1: sds / (rf / imp), 2: sd1 / (period * rf / imp)}
    key = 1 if parts[1] <= parts[2] else 2
    cs = parts[key]
    lows = {3: 0.044 * sds * imp}
    if near_fault:
        lows[4] = 0.5 * s1 / (rf / imp)
    low = max(lows, key=lows.get)
    return (lows[low], low) if lows[low] > cs else (cs, key)


def _formula(v, ctx):
    warn_edition(ctx)
    sds, sd1, rf, imp = v["s_ds"], v["s_d1"], v["response_factor"], v["importance_factor"]
    near = v["s_1"] is not None and v["design_category"] in ("E", "F")
    if v["design_category"] in ("E", "F") and v["s_1"] is None:
        ctx.warn("s1_missing", "Categories E and F also need the minimum 0.5 S_1/(R/I); give S_1.")
    if v["design_category"] == "A":
        ctx.warn("category_a", "Category A needs only the index force of 1 % of the weight at each level (9.5.3).")
    cs, governing = response_coefficient(sds, sd1, v["s_1"], v["period"], rf, imp, near)
    return {
        "base_shear": cs * v["weight"],
        "response_coefficient": cs,
        "plateau_coefficient": sds / (rf / imp),
        "period_coefficient": sd1 / (v["period"] * rf / imp),
        "minimum_coefficient": max(0.044 * sds * imp, 0.5 * v["s_1"] / (rf / imp) if near else 0.0),
        "governing_equation": float(governing),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic base shear, equivalent lateral force (ASCE 7-02)",
        version="1.0.0",
        summary="Seismic response coefficient C_s with its upper and lower limits and the base shear V = C_s W of the equivalent lateral force procedure of ASCE 7-02.",
        keywords=(
            "ASCE 7-02",
            "seismic base shear",
            "seismic response coefficient",
            "Cs",
            "equivalent lateral force",
            "ELF",
            "V = Cs W",
            "美标地震",
            "地震反应系数",
            "基底剪力",
            "等效侧力法",
        ),
        inputs=(
            Param("weight", "Effective seismic weight.", unit="kN", symbol="W", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "s_ds",
                "Design spectral acceleration at short periods, in g (mechanical/L-6004).",
                symbol="S_DS",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "s_d1",
                "Design spectral acceleration at 1 s, in g (mechanical/L-6004).",
                symbol="S_D1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "period",
                "Fundamental period (mechanical/L-6103).",
                unit="s",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "response_factor",
                "Response modification factor R of the system, from Table 9.5.2.2.",
                symbol="R",
                hard_min=1.0,
                hard_max=8.0,
            ),
            Param(
                "importance_factor",
                "Occupancy importance factor (mechanical/L-6008).",
                symbol="I",
                default=1.0,
                default_reason="Seismic Use Group I.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "design_category",
                "Seismic design category (mechanical/L-6008).",
                kind="choice",
                choices=("A", "B", "C", "D", "E", "F"),
            ),
            Param(
                "s_1",
                "Mapped spectral acceleration at 1 s, in g; needed for categories E and F.",
                symbol="S_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("base_shear", "Seismic base shear.", "kN", "V"),
            Output("response_coefficient", "Seismic response coefficient.", "1", "C_s"),
            Output("plateau_coefficient", "Coefficient from S_DS.", "1", "C_s1"),
            Output("period_coefficient", "Upper limit from S_D1 and the period.", "1", "C_s2"),
            Output("minimum_coefficient", "Lower limit.", "1", "C_s,min"),
            Output(
                "governing_equation",
                "Governing equation: 1 S_DS, 2 period, 3 minimum, 4 minimum for E and F.",
                "1",
                "eq",
            ),
        ),
        formulas=(
            "C_s = S_DS/(R/I), not more than S_D1/(T R/I)",
            "C_s ≥ 0.044 S_DS I; categories E and F: C_s ≥ 0.5 S_1/(R/I)",
            "V = C_s W",
        ),
        assumptions=("The structure is fixed at its base.",),
        limitations=(
            "R comes from Table 9.5.2.2, which is not included.",
            "The procedure is not permitted for every irregular or tall structure; see Table 9.5.2.5.1.",
            "The minimum 0.044 S_DS I need not be used for drift.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.5.5.2, 9.5.5.2.1, Eq. 9.5.5.2-1 to 9.5.5.2.1-4",
                "Base shear and seismic response coefficient with limits.",
            ),
        ),
        related=(
            "mechanical/L-6004",
            "mechanical/L-6103",
            "mechanical/L-6106",
        ),
        formula=_formula,
    )
)
