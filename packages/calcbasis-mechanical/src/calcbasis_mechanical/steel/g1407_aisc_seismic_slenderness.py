"""mechanical/G-1407 — AISC 341 (2016 and 2022): seismic width-to-thickness limits, highly and moderately ductile."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1407"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
E_STEEL = 200000.0

AISC341 = Source(
    title="ANSI/AISC 341-16 and 341-22, Seismic Provisions for Structural Steel Buildings, Table D1.1",
    publisher="American Institute of Steel Construction",
    license_status="method_cited",
    note="Limits λ_hd and λ_md. The table itself was not read. The limits come from the publications listed below, which quote them.",
)
TEKLA = Source(
    title="Common seismic requirements (Seismic: AISC 341), Tekla Structural Designer 2025 product guide",
    publisher="Trimble",
    url="https://help.trimble.com/doc/tekla-structural-designer/2025/ref_common_seismic_requirements_aisc_341",
    license_status="method_cited",
    note="Read on 2026-12-22 for all coefficients of both editions. For λ_md of 2016 it leaves R_y out of C_a.",
)
NTU = Source(
    title="Highly Ductile Limits for Deep Steel Columns",
    publisher="National Taiwan University repository",
    url="https://scholars.lib.ntu.edu.tw/server/api/core/bitstreams/fa8a2803-2a48-4fe6-9050-e54955e7943d/content",
    license_status="method_cited",
    note="Repeats the 2016 web limit λ_hd and defines C_a with R_y·F_y·A_g. Prints 49.1 for C_a = 0.25.",
)
ADHOC = Source(
    title="Report of the AISC ad hoc task group on local buckling limits, Table 1",
    publisher="American Institute of Steel Construction",
    url="https://www.aisc.org/globalassets/aisc/research-library/localbuckling-limits-report_aisc_adhoctg.pdf",
    license_status="method_cited",
    note="Repeats the 2016 limits of flanges, brace webs, tube walls and round tubes.",
)
MSC = Source(
    title="Of Ductility and Deformation, Modern Steel Construction, November 2022",
    publisher="American Institute of Steel Construction",
    url="https://lsc-pagepro.mydigitalpublication.com/article/Of+Ductility+and+Deformation/4361520/764207/article.html",
    license_status="method_cited",
    note="Prints the flange limits of A992 steel, 7.35 (2016) and 6.89 (2022), and 7.42 for A36 steel (2016).",
)

# Multiples of √(E/(R_y·F_y)): highly, moderately ductile
FLAT = {
    "2016": {
        "flange": (0.32, 0.40),
        "brace_web": (1.57, 1.57),
        "hss_wall_brace": (0.65, 0.76),
        "hss_wall_column": (0.65, 1.18),
    },
    "2022": {
        "flange": (0.30, 0.38),
        "brace_web": (1.49, 1.49),
        "hss_wall_brace": (0.65, 0.76),
        "hss_wall_column": (0.55, 1.00),
    },
}
# Multiples of E/(R_y·F_y)
ROUND = {
    "2016": {"round_hss_brace": (0.053, 0.062), "round_hss_column": (0.053, 0.077)},
    "2022": {"round_hss_brace": (0.053, 0.062), "round_hss_column": (0.038, 0.070)},
}
WEBS = ("web_moment_frame", "web_other_frame")
ELEMENTS = ("flange", *WEBS, "brace_web", "hss_wall_brace", "hss_wall_column", "round_hss_brace", "round_hss_column")


def web_factors(edition: str, moment_frame: bool, ca: float) -> tuple[float, float]:
    """Webs of beams and columns, as multiples of √(E/(R_y·F_y))."""
    if edition == "2016":
        if ca <= 0.114:
            return 2.57 * (1.0 - 1.04 * ca), 3.96 * (1.0 - 3.04 * ca)
        return max(0.88 * (2.68 - ca), 1.57), max(1.29 * (2.12 - ca), 1.57)
    if moment_frame:
        return 2.5 * (1.0 - ca) ** 2.3, 5.4 * (1.0 - ca) ** 2.3
    if ca <= 0.113:
        return 2.45 * (1.0 - 1.04 * ca), 3.76 * (1.0 - 3.05 * ca)
    return max(2.26 * (1.0 - 0.38 * ca), 1.56), max(2.61 * (1.0 - 0.49 * ca), 1.56)


def _formula(v, ctx):
    edition, element, ca = v["edition"], v["element"], v["axial_ratio"]
    if element in WEBS:
        if ca is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the web limit depends on the axial force.",
                hint="Give axial_ratio, C_a. Use 0 for a beam without axial force.",
            )
    elif ca is not None:
        ctx.warn("axial_ratio_not_used", "Only the webs of beams and columns use C_a.")
    ratio = E_STEEL / (v["expected_yield_factor"] * v["yield_strength"])
    if element in WEBS:
        factors, base = web_factors(edition, element == "web_moment_frame", ca), math.sqrt(ratio)
    elif element in ROUND[edition]:
        factors, base = ROUND[edition][element], ratio
    else:
        factors, base = FLAT[edition][element], math.sqrt(ratio)
    high, moderate = factors[0] * base, factors[1] * base
    out = {"stiffness_ratio": ratio, "limit_highly_ductile": high, "limit_moderately_ductile": moderate}
    actual = v["slenderness"]
    if actual is not None:
        out["utilisation_highly_ductile"] = actual / high
        out["utilisation_moderately_ductile"] = actual / moderate
        if actual > moderate * (1.0 + 1e-12):
            ctx.warn("not_moderately_ductile", "The element exceeds both limits.")
        elif actual > high * (1.0 + 1e-12):
            ctx.warn("not_highly_ductile", "The element meets the moderately ductile limit only.")
    if edition == "2016" and element in WEBS and ca > 0.0:
        ctx.warn(
            "axial_ratio_definition",
            "One of the sources leaves R_y out of C_a for the moderately ductile limit. That C_a is larger and gives a lower limit.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic width-to-thickness limits: highly and moderately ductile members (AISC 341-16, 341-22)",
        version="1.0.0",
        summary=(
            "Limits λ_hd and λ_md of AISC 341 for flanges, webs, HSS walls and round HSS of members in seismic frames, "
            "for the 2016 or the 2022 edition, with a check of a given ratio."
        ),
        keywords=(
            "AISC 341 Table D1.1",
            "seismically compact section",
            "highly ductile width-to-thickness limit",
            "moderately ductile lambda md",
            "lambda hd web Ca axial load",
            "SMF column web slenderness limit",
            "HSS brace seismic b/t limit",
            "美标 抗震 板件宽厚比 限值",
            "高延性 中延性 λhd λmd",
            "AISC 341 抗震 宽厚比",
        ),
        inputs=(
            Param("edition", "Edition of AISC 341.", kind="choice", choices=("2016", "2022")),
            Param(
                "element",
                "Element. flange: flanges of I-shapes, channels and tees, tee stems, angle legs (b/t). web_moment_frame, "
                "web_other_frame: webs of I-shaped beams and columns (h/t_w). brace_web: webs of I-shaped braces. "
                "hss_wall_…: walls of rectangular HSS (b/t, h/t). round_hss_…: D/t.",
                kind="choice",
                choices=ELEMENTS,
            ),
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "expected_yield_factor",
                "Ratio of the expected to the specified yield stress, for example 1.1 for A992 and 1.5 for A36.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "axial_ratio",
                "Axial force ratio of a beam or column web. 2016: P_u/(0.9·R_y·F_y·A_g) or 1.67·P_a/(R_y·F_y·A_g). "
                "2022: P_u/(R_y·F_y·A_g) or 1.5·P_a/(R_y·F_y·A_g).",
                unit="1",
                symbol="C_a",
                required=False,
                hard_min=0.0,
                hard_max=0.99,
            ),
            Param(
                "slenderness",
                "Width-to-thickness ratio of the element, to check it.",
                unit="1",
                symbol="λ",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("limit_highly_ductile", "Limit for highly ductile members.", "1", "λ_hd"),
            Output("limit_moderately_ductile", "Limit for moderately ductile members.", "1", "λ_md"),
            Output("utilisation_highly_ductile", "Ratio over the highly ductile limit.", "1", "λ/λ_hd"),
            Output("utilisation_moderately_ductile", "Ratio over the moderately ductile limit.", "1", "λ/λ_md"),
            Output("stiffness_ratio", "Modulus over expected yield stress.", "1", "q", intermediate=True),
        ),
        formulas=(
            "q = E/(R_y·F_y)",
            "λ = c·√q (flat elements), λ = c·q (round HSS)",
            "2016 webs, C_a ≤ 0.114: c_hd = 2.57·(1 − 1.04·C_a), c_md = 3.96·(1 − 3.04·C_a)",
            "2016, C_a > 0.114: c_hd = 0.88·(2.68 − C_a), c_md = 1.29·(2.12 − C_a), ≥ 1.57",
            "2022 moment frame webs: c_hd = 2.5·(1 − C_a)^2.3, c_md = 5.4·(1 − C_a)^2.3",
            "2022 other webs, C_a ≤ 0.113: c_hd = 2.45·(1 − 1.04·C_a), c_md = 3.76·(1 − 3.05·C_a)",
            "2022, C_a > 0.113: c_hd = 2.26·(1 − 0.38·C_a), c_md = 2.61·(1 − 0.49·C_a), ≥ 1.56",
        ),
        assumptions=(
            "E is 200 000 MPa (29 000 ksi).",
            "The 2016 edition has the same web limits for moment frames and other frames.",
        ),
        limitations=(
            "Which members must be highly or moderately ductile follows from the chapter on the seismic system and is not decided here.",
            "H-piles, built-up boxes, boxed I-shapes and link beams are not included. Their limits differ.",
            "The table of the standard was not read. Check the limit against your copy of AISC 341.",
        ),
        sources=(AISC341, TEKLA, NTU, ADHOC, MSC),
        related=("mechanical/G-1401", "mechanical/G-1402", "mechanical/G-1408", "mechanical/G-8508"),
        formula=_formula,
    )
)
