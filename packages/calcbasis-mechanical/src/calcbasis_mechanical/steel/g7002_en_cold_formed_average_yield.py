"""mechanical/G-7002 — average yield strength of a cold-formed section after cold working, EN 1993-1-3 3.2.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7002"
FORMING = {"roll_forming": 7.0, "other": 5.0}
USES = ("tension", "compression_fully_effective", "compression_not_fully_effective", "bending_effective_flanges")
YES_NO = ("no", "yes")

EN_1993_1_3 = Source(
    title="EN 1993-1-3, Eurocode 3: Design of steel structures — Part 1-3: Supplementary rules for cold-formed "
    "members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="3.2.2, expression (3.1) (2006 edition)",
    note="f_ya = f_yb + (f_u − f_yb)·k·n·t²/A_g ≤ (f_u + f_yb)/2, with k = 7 for roll forming and 5 for other "
    "methods, n the number of 90° bends with internal radius r ≤ 5t (fractions counted as fractions of n) and t "
    "the design core thickness before forming. f_ya may be used for tension members, for compression members "
    "whose effective area equals the gross area, and for the moment resistance with fully effective flanges; "
    "otherwise f_yb. Not to be used after heat treatment above 580 °C for more than one hour. Method cited; "
    "text not reproduced. Checked against a public copy of EN 1993-1-3:2006 (PDF pages 17 and 18) on "
    "2026-12-20.",
)


def average_yield(fyb: float, fu: float, k: float, n: float, t: float, ag: float) -> tuple[float, float]:
    """(f_ya, the uncapped value) by expression (3.1)."""
    raw = fyb + (fu - fyb) * k * n * t**2 / ag
    return min(raw, 0.5 * (fu + fyb)), raw


def _formula(v, ctx):
    fyb, fu, t, ag, n = (
        v["basic_yield_strength"],
        v["ultimate_strength"],
        v["core_thickness"],
        v["gross_area"],
        v["bends"],
    )
    if fu <= fyb:
        raise CalcError(
            "invalid_value",
            "The ultimate tensile strength must exceed the basic yield strength.",
            hint="Use the nominal f_u and f_yb of the steel grade.",
        )
    k = FORMING[v["forming"]]
    fya, raw = average_yield(fyb, fu, k, n, t, ag)
    use, heat = v["use"], v["heat_treated"] == "yes"
    usable = not heat and use != "compression_not_fully_effective"
    out = {
        "average_yield_strength": fya,
        "uncapped_value": raw,
        "cap": 0.5 * (fu + fyb),
        "forming_coefficient": k,
        "design_yield_strength": fya if usable else fyb,
        "increase_ratio": fya / fyb,
    }
    if raw > out["cap"]:
        ctx.warn("capped", "Expression (3.1) exceeds (f_u + f_yb)/2; the cap governs.")
    if heat:
        ctx.warn(
            "heat_treated",
            "Heat treatment above 580 °C for more than one hour removes the cold-working increase; f_yb is used.",
        )
    elif use == "compression_not_fully_effective":
        ctx.warn(
            "not_fully_effective",
            "In compression members with A_eff < A_g the basic yield strength f_yb is to be used.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Average yield strength of cold-formed sections (EN 1993-1-3 3.2.2)",
        version="1.0.0",
        summary=(
            "Increase of the yield strength of a cold-formed steel section by cold working, by expression (3.1) "
            "of EN 1993-1-3: f_ya = f_yb + (f_u − f_yb)·k·n·t²/A_g, not above (f_u + f_yb)/2, with k = 7 for "
            "roll forming and 5 otherwise and n the number of 90° bends. Also says whether f_ya may be used for "
            "the chosen check (tension, fully effective compression, bending with fully effective flanges) or "
            "f_yb applies."
        ),
        keywords=(
            "EN 1993-1-3",
            "cold-formed",
            "cold formed steel",
            "average yield strength",
            "fya",
            "cold working",
            "strength enhancement",
            "roll forming",
            "Eurocode 3",
            "欧标",
            "冷弯型钢",
            "冷弯薄壁",
            "冷作硬化",
            "平均屈服强度",
            "强度提高",
        ),
        inputs=(
            Param(
                "basic_yield_strength",
                "Basic yield strength f_yb of the flat sheet before forming.",
                unit="MPa",
                symbol="f_yb",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=200.0,
                soft_max=550.0,
                range_reason="Steels for cold-formed members in EN 1993-1-3 table 3.1 run from about 220 to 550 MPa.",
            ),
            Param(
                "ultimate_strength",
                "Ultimate tensile strength f_u of the sheet.",
                unit="MPa",
                symbol="f_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "core_thickness",
                "Design core thickness t, without coatings, before forming.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.45,
                soft_max=15.0,
                range_reason="EN 1993-1-3 3.2.4 recommends 0.45 to 15 mm for members and sheeting.",
            ),
            Param(
                "gross_area",
                "Gross cross-sectional area A_g.",
                unit="mm**2",
                symbol="A_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bends",
                "Number n of 90° bends with internal radius r ≤ 5t; count other angles as fractions of 90°.",
                symbol="n",
                hard_min=0.0,
                hard_max=40.0,
            ),
            Param(
                "forming",
                "roll_forming: k = 7. other: press braking and other methods, k = 5.",
                kind="choice",
                choices=tuple(FORMING),
            ),
            Param(
                "use",
                "Check the strength is for: tension; compression_fully_effective (A_eff = A_g); "
                "compression_not_fully_effective (A_eff < A_g, f_yb applies); bending_effective_flanges.",
                kind="choice",
                choices=USES,
                default="tension",
                default_reason="the case where f_ya always applies",
            ),
            Param(
                "heat_treated",
                "yes when the member is heat treated after forming above 580 °C for more than one hour.",
                kind="choice",
                choices=YES_NO,
                default="no",
                default_reason="most cold-formed members are not heat treated after forming",
            ),
        ),  # fmt: skip
        outputs=(
            Output("average_yield_strength", "Average yield strength f_ya by (3.1).", "MPa", "f_ya"),
            Output("design_yield_strength", "Yield strength to use for the chosen check.", "MPa", "f_y"),
            Output("increase_ratio", "f_ya/f_yb.", "1"),
            Output("uncapped_value", "f_yb + (f_u − f_yb)·k·n·t²/A_g before the cap.", "MPa", intermediate=True),
            Output("cap", "(f_u + f_yb)/2.", "MPa", intermediate=True),
            Output("forming_coefficient", "k.", "1", "k", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "f_ya = f_yb + (f_u − f_yb)·k·n·t²/A_g ≤ (f_u + f_yb)/2   (3.1)",
            "k = 7 (roll forming), 5 (other methods)",
            "f_y = f_ya for tension and for compression with A_eff = A_g",
            "f_y = f_ya for bending with fully effective flanges",
            "f_y = f_yb otherwise, or after heat treatment above 580 °C for more than 1 h",
        ),
        assumptions=("Bends counted in n have internal radius r ≤ 5t.",),
        limitations=(
            "Does not compute A_eff; decide whether the section is fully effective with the effective width rules.",
            "Values from full-size tests (3.2.2(2)) take precedence when available.",
            "For bending, (3.1) may also be applied element by element (3.2.2(6)); that refinement is not done here.",
        ),
        sources=(EN_1993_1_3,),
        related=("mechanical/G-7001", "mechanical/G-7003"),
        formula=_formula,
    )
)
