"""mechanical/L-6402 — base shear of nonbuilding structures, ASCE 7-02 9.14.5."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6402"

RIGID = 0.06  # s


def _formula(v, ctx):
    warn_edition(ctx)
    sds, i, period = v["s_ds"], v["importance_factor"], v["period"]
    if period < RIGID:
        cs, rule = 0.3 * sds * i, 1
        out = {}
        ctx.warn("rigid", "Rigid structure with a period below 0.06 s: V = 0.30 S_DS W I.")
    else:
        ratio = v["response_factor"] / i
        own = v["r_source"] == "nonbuilding_table"
        plateau, falling = sds / ratio, v["s_d1"] / (period * ratio)
        low = (0.14 if own else 0.044) * sds * i
        near = 0.0
        if v["design_category"] in ("E", "F"):
            if v["s_1"] is None:
                ctx.warn("s1_missing", "Categories E and F also have a minimum with S_1: give s_1.")
            else:
                near = (0.8 if own else 0.5) * v["s_1"] / ratio
        cs, rule = min((plateau, 2), (falling, 3))
        cs, rule = max((cs, rule), (low, 4), (near, 5), key=lambda p: p[0])
        out = {"minimum_coefficient": max(low, near)}
    return {"base_shear": cs * v["weight"], "response_coefficient": cs, "governing_equation": float(rule), **out}


register(
    Calculation(
        id=CALC_ID,
        name="Seismic base shear of nonbuilding structures (ASCE 7-02)",
        version="1.0.0",
        summary="Seismic base shear of tanks, vessels, stacks, towers, pipe racks and other nonbuilding structures to ASCE 7-02, with the rule for rigid structures and the higher minimum of 0.14 S_DS I.",
        keywords=(
            "ASCE 7-02",
            "nonbuilding structure",
            "nonbuilding seismic base shear",
            "0.30 SDS W I",
            "0.14 SDS I",
            "rigid equipment foundation",
            "stack seismic",
            "pipe rack seismic",
            "vessel seismic",
            "美标地震",
            "非建筑结构地震力",
            "刚性设备地震力",
            "管架地震",
            "烟囱地震",
        ),
        inputs=(
            Param(
                "weight",
                "Operating weight with contents; snow and ice count when they are at least 25 % of it.",
                unit="kN",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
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
            Param("period", "Fundamental period.", unit="s", symbol="T", hard_min=0.0),
            Param(
                "response_factor",
                "Response modification factor: the lesser of the values in Tables 9.14.5.1.1 and 9.5.2.2.",
                symbol="R",
                hard_min=1.0,
                hard_max=8.0,
            ),
            Param(
                "r_source",
                "Table that gives the R value of the system.",
                kind="choice",
                choices=("nonbuilding_table", "building_table"),
            ),
            Param(
                "importance_factor",
                "Importance factor from Table 9.14.5.1.2: 1.0, 1.25 or 1.5 by hazard and function.",
                symbol="I",
                default=1.0,
                default_reason="Low hazard and ordinary function.",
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
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("base_shear", "Seismic base shear.", "kN", "V"),
            Output("response_coefficient", "Base shear over weight.", "1", "C_s"),
            Output(
                "minimum_coefficient",
                "Lower limit of the coefficient, for structures that are not rigid.",
                "1",
                "C_s,min",
            ),
            Output(
                "governing_equation",
                "Governing rule: 1 = rigid structure, 2 = S_DS, 3 = S_D1/T, 4 = minimum with S_DS, 5 = minimum with S_1.",
                "1",
                "eq",
            ),
        ),
        formulas=(
            "T < 0.06 s: V = 0.30 S_DS W I",
            "otherwise C_s = S_DS/(R/I) ≤ S_D1/(T (R/I))",
            "R from Table 9.14.5.1.1: C_s ≥ 0.14 S_DS I; categories E, F: C_s ≥ 0.8 S_1/(R/I)",
            "R from Table 9.5.2.2: C_s ≥ 0.044 S_DS I; categories E, F: C_s ≥ 0.5 S_1/(R/I)",
            "V = C_s W",
        ),
        assumptions=("The structure stands on the ground, or carries the supported structure in one analysis.",),
        limitations=(
            "Tanks with liquid have an impulsive and a sloshing part (mechanical/V-6405, mechanical/T-6004).",
            "For structures not similar to buildings the redundancy factor is 1.",
            "Approved industry standards may ask for more.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.14.5.1, 9.14.5.2, 9.14.5.3, 9.5.5.2.1, Eq. 9.14.5.1-1, 9.14.5.1-2, 9.14.5.2",
                "Base shear, minimum values and the rule for rigid structures.",
            ),
        ),
        related=(
            "mechanical/L-6104",
            "mechanical/L-6404",
        ),
        formula=_formula,
    )
)
