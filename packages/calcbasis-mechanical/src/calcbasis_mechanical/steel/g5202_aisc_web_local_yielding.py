"""mechanical/G-5202 — web local yielding under a concentrated force, AISC 360 section J10.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import BASIS, REQUIRED, finish

CALC_ID = "mechanical/G-5202"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_J10_2 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter J, section J10.2 (web local yielding)",
    publisher="AISC",
    license_status="method_cited",
    section="J10.2, equations J10-2 and J10-3",
    note="R_n = F_yw·t_w·(5k + l_b) when the force is farther from the member end than the member depth d, and "
    "R_n = F_yw·t_w·(2.5k + l_b) when it is at d or closer; φ = 1.00, Ω = 1.50. k is the distance from the "
    "outer face of the flange to the web toe of the fillet; l_b is not taken less than k for end beam "
    "reactions. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-19; the 2022 "
    "edition was not read.",
)


def yield_length(k: float, lb: float, end_distance: float, depth: float) -> float:
    """Length of web that yields: 5k + l_b away from the end, 2.5k + l_b within d of it."""
    return (5.0 if end_distance > depth else 2.5) * k + lb


def _formula(v, ctx):
    k, lb = v["k_distance"], v["bearing_length"]
    if v["end_reaction"] == "yes" and lb < k:
        ctx.warn("bearing_length_raised", "For an end reaction l_b is not taken less than k: k is used.")
        lb = k
    length = yield_length(k, lb, v["end_distance"], v["depth"])
    out = {
        "nominal_strength": v["web_yield_strength"] * v["web_thickness"] * length / 1000.0,
        "yield_length": length,
        "effective_bearing_length": lb,
    }
    return finish(out, v, ctx, 1.00, 1.50)


register(
    Calculation(
        id=CALC_ID,
        name="Web local yielding under a concentrated force (AISC 360 J10.2)",
        version="1.0.0",
        summary=(
            "Strength of an unstiffened web against yielding under a concentrated force applied through the "
            "flange, by AISC 360 section J10.2: R_n = F_yw·t_w·(5k + l_b) away from the member end and "
            "F_yw·t_w·(2.5k + l_b) within one member depth of it. φ = 1.00 and Ω = 1.50."
        ),
        keywords=(
            "AISC 360 J10.2",
            "web local yielding",
            "concentrated force on beam web",
            "beam bearing on support",
            "5k plus lb",
            "2.5k plus lb",
            "bearing length",
            "LRFD",
            "ASD",
            "美标",
            "腹板局部屈服",
            "集中力",
            "支承长度",
            "梁端支座反力",
        ),
        inputs=(
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "web_yield_strength",
                "Specified minimum yield stress of the web. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_yw",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "k_distance",
                "Distance from the outer face of the flange to the web toe of the fillet (k in section tables; "
                "flange thickness plus weld leg for a welded shape).",
                unit="mm",
                symbol="k",
                **_POS,
            ),
            Param(
                "bearing_length",
                "Length over which the force bears on the flange, measured along the member.",
                unit="mm",
                symbol="l_b",
                **_POS,
            ),
            Param(
                "end_distance",
                "Distance from the member end to the concentrated force.",
                unit="mm",
                symbol="x",
                hard_min=0.0,
            ),
            Param("depth", "Full nominal depth of the member.", unit="mm", symbol="d", **_POS),
            BASIS,
            Param(
                "end_reaction",
                "yes when the force is the end reaction of a beam: the bearing length is then not taken less than k.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the minimum bearing length applies only to end reactions of beams",
            ),
            REQUIRED,
        ),
        outputs=(
            Output("available_strength", "φ·R_n (LRFD) or R_n/Ω (ASD).", "kN", "R_c"),
            Output("nominal_strength", "Nominal strength.", "kN", "R_n"),
            Output("utilization", "R_r/R_c, when the required strength is given.", "1"),
            Output("yield_length", "Length of web taken to yield, 5k + l_b or 2.5k + l_b.", "mm", "l_y"),
            Output("effective_bearing_length", "Bearing length used.", "mm", intermediate=True),
        ),
        formulas=(
            "R_n = F_yw·t_w·(5k + l_b) for x > d",
            "R_n = F_yw·t_w·(2.5k + l_b) for x ≤ d",
            "R_c = 1.00·R_n (LRFD) or R_n/1.50 (ASD)",
        ),
        assumptions=(
            "The force acts normal to the flange of a wide-flange section or similar built-up shape, tensile "
            "or compressive.",
        ),
        limitations=(
            "Web local crippling (G-5203) and, where they apply, web sidesway buckling (G-5204) and web "
            "compression buckling (G-5205) must be checked for a compressive force, and flange local bending "
            "(G-5201) for a tensile force.",
            "The design of stiffeners or doubler plates is not covered.",
        ),
        sources=(AISC_J10_2,),
        related=("mechanical/G-5201", "mechanical/G-5203", "mechanical/G-5208"),
        formula=_formula,
    )
)
