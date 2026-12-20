"""mechanical/G-7009 — combined bending moment and local load or support reaction, EN 1993-1-3 6.1.11."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7009"
LIMIT = 1.25
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_3 = Source(
    title="EN 1993-1-3, Eurocode 3: Design of steel structures — Part 1-3: Supplementary rules for cold-formed "
    "members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="6.1.11, expressions (6.28a) to (6.28c) (2006 edition)",
    note="M_Ed/M_c,Rd ≤ 1 (6.28a), F_Ed/R_w,Rd ≤ 1 (6.28b) and M_Ed/M_c,Rd + F_Ed/R_w,Rd ≤ 1.25 (6.28c), with "
    "M_c,Rd from 6.1.4.1(1) and R_w,Rd from 6.1.7. In (6.28c) M_Ed may be taken at the edge of the support; for "
    "members and sheeting with more than one web R_w,Rd is the sum over the webs. Method cited; text not "
    "reproduced. Checked against a public copy of EN 1993-1-3:2006 (PDF page 58) on 2026-12-20.",
)


def _formula(v, ctx):
    m = abs(v["design_moment"]) / v["moment_resistance"]
    f = v["design_force"] / v["web_resistance"]
    out = {
        "moment_ratio": m,
        "force_ratio": f,
        "interaction_value": m + f,
        "utilization": max(m, f, (m + f) / LIMIT),
    }
    if m > 1.0:
        ctx.warn("moment_check_fails", "M_Ed/M_c,Rd exceeds 1 (6.28a).")
    if f > 1.0:
        ctx.warn("bearing_check_fails", "F_Ed/R_w,Rd exceeds 1 (6.28b).")
    if m + f > LIMIT:
        ctx.warn("interaction_fails", f"M_Ed/M_c,Rd + F_Ed/R_w,Rd = {m + f:.3f} exceeds 1.25 (6.28c).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending moment and local load interaction for cold-formed sections (EN 1993-1-3 6.1.11)",
        version="1.0.0",
        summary=(
            "Checks a cold-formed beam where a bending moment acts together with a local load or support "
            "reaction, as over an interior support of a continuous purlin or sheet: M_Ed/M_c,Rd ≤ 1, "
            "F_Ed/R_w,Rd ≤ 1 and their sum ≤ 1.25, by expressions (6.28a) to (6.28c) of EN 1993-1-3."
        ),
        keywords=(
            "EN 1993-1-3",
            "cold-formed",
            "combined bending and web crippling",
            "moment and support reaction",
            "interior support",
            "purlin",
            "sheeting",
            "interaction",
            "Eurocode 3",
            "欧标",
            "冷弯型钢",
            "冷弯薄壁",
            "弯矩与支座反力相互作用",
            "腹板局部承压",
            "中间支座",
        ),
        inputs=(
            Param(
                "design_moment",
                "Design bending moment M_Ed; may be taken at the edge of the support for (6.28c).",
                unit="kN*m",
                symbol="M_Ed",
            ),
            Param(
                "moment_resistance",
                "Moment resistance M_c,Rd of the cross-section by 6.1.4.1(1) (G-7007).",
                unit="kN*m",
                symbol="M_c,Rd",
                **_POS,
            ),
            Param(
                "design_force", "Design local load or support reaction F_Ed.", unit="kN", symbol="F_Ed", hard_min=0.0
            ),
            Param(
                "web_resistance",
                "Local transverse resistance R_w,Rd by 6.1.7 (G-7008), summed over all webs.",
                unit="kN",
                symbol="R_w,Rd",
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("utilization", "Largest of the three checks, with (6.28c) divided by 1.25.", "1"),
            Output("interaction_value", "M_Ed/M_c,Rd + F_Ed/R_w,Rd, to compare with 1.25.", "1"),
            Output("moment_ratio", "M_Ed/M_c,Rd.", "1", intermediate=True),
            Output("force_ratio", "F_Ed/R_w,Rd.", "1", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "M_Ed/M_c,Rd ≤ 1   (6.28a)",
            "F_Ed/R_w,Rd ≤ 1   (6.28b)",
            "M_Ed/M_c,Rd + F_Ed/R_w,Rd ≤ 1.25   (6.28c)",
        ),
        assumptions=("The sign of M_Ed does not matter; its magnitude is used.",),
        limitations=("Uses M_c,Rd and R_w,Rd as given; it does not compute them.",),
        sources=(EN_1993_1_3,),
        related=("mechanical/G-7007", "mechanical/G-7008"),
        formula=_formula,
    )
)
