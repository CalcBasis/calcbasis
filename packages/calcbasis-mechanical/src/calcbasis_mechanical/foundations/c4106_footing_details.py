"""mechanical/C-4106 — sizes, cover and bars of a spread footing against the code (GB 50007, 8.2.1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, gb55003, not_negative, positive

CALC_ID = "mechanical/C-4106"


def _formula(v, ctx):
    checks: list[tuple[bool, str]] = []

    def check(ok: bool, text: str) -> None:
        checks.append((ok, text))

    shape = v["shape"]
    if shape == "sloped":
        if v["edge_height"] is None or v["top_slope"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a sloped footing needs edge_height and top_slope.",
                hint="top_slope is rise over run of the top, 1/3 at most.",
            )
        check(v["edge_height"] >= 200.0, "edge at least 200 mm high")
        check(v["top_slope"] <= 1.0 / 3.0 + 1e-9, "top not steeper than 1:3")
    elif v["steps"] is not None:
        for k, row in enumerate(v["steps"], 1):
            check(300.0 <= row["step_height"] <= 500.0, f"step {k} between 300 and 500 mm high")
    cushion = v["cushion_thickness"]
    if cushion > 0.0:
        check(cushion >= 70.0, "concrete cushion at least 70 mm thick")
    cover = 40.0 if cushion > 0.0 else 70.0
    check(v["cover"] >= cover, f"cover at least {cover:g} mm")
    check(v["concrete_grade"] >= 25.0, "concrete at least C25")
    check(v["bar_diameter"] >= 10.0, "main bars at least 10 mm")
    check(100.0 <= v["bar_spacing"] <= 200.0, "main bars 100 to 200 mm apart")
    area = 3.141592653589793 * v["bar_diameter"] ** 2 / 4.0 * 1000.0 / v["bar_spacing"]
    ratio = 100.0 * area / (1000.0 * v["height"])
    check(ratio >= 0.15 * (1.0 - 1e-9), "main steel at least 0.15 %")
    result = {}
    if v["kind"] == "strip":
        dia, spacing = v["distribution_diameter"], v["distribution_spacing"]
        if dia is None or spacing is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a strip footing needs distribution_diameter and distribution_spacing.",
                hint="These are the bars along the wall.",
            )
        along = 3.141592653589793 * dia**2 / 4.0 * 1000.0 / spacing
        result["distribution_share"] = 100.0 * along / area
        check(dia >= 8.0, "distribution bars at least 8 mm")
        check(spacing <= 300.0, "distribution bars at most 300 mm apart")
        check(along >= 0.15 * area * (1.0 - 1e-9), "distribution steel at least 15 % of the main steel")
    failed = [text for ok, text in checks if not ok]
    if failed:
        ctx.warn("rules_not_met", "Not met: " + "; ".join(failed) + ".")
    side = v["side"]
    return {
        "rules_failed": float(len(failed)),
        "rules_checked": float(len(checks)),
        "main_steel": area,
        "steel_ratio": ratio,
        "minimum_cover": cover,
        "bar_length_factor": 0.9 if side >= 2.5 else 1.0,
        "bar_length": 0.9 * side if side >= 2.5 else side - 2.0 * v["cover"] / 1000.0,
        **result,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sizes, cover and bars of a spread footing against the code (GB 50007)",
        version="1.0.0",
        summary=(
            "Checks a single or strip footing against the detailing rules: edge and step heights, slope, cushion, cover, "
            "concrete grade, bar size and spacing, smallest steel and shortened bars, to GB 50007-2011, 8.2.1 and GB 55003-2021."
        ),
        keywords=(
            "footing detailing",
            "minimum footing thickness",
            "concrete cover footing",
            "bar spacing footing",
            "基础构造要求",
            "保护层厚度",
            "垫层厚度",
            "钢筋间距",
            "扩展基础构造",
            "GB 50007",
        ),
        inputs=(
            Param(
                "kind",
                "Single footing below a column, or strip footing below a wall.",
                kind="choice",
                choices=("single", "strip"),
                default="single",
                default_reason="footing below a column",
            ),
            Param(
                "shape",
                "Footing with a flat or stepped top, or with a sloped top.",
                kind="choice",
                choices=("stepped", "sloped"),
                default="stepped",
                default_reason="flat or stepped top",
            ),
            positive("side", "Side of the base along the main bars.", "m", "b"),
            positive("height", "Height of the footing at the column or wall.", "mm", "h"),
            Param(
                "steps",
                "Heights of the steps, for a stepped footing.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=6,
                fields=(positive("step_height", "Height of the step.", "mm", "h_i"),),
            ),
            positive("edge_height", "Height of the edge, for a sloped footing.", "mm", "h_e", False),
            not_negative("top_slope", "Slope of the top, rise over run, for a sloped footing.", "1", "i", False),
            Param(
                "cushion_thickness",
                "Thickness of the lean concrete below the footing, 0 for none.",
                unit="mm",
                symbol="t_c",
                hard_min=0.0,
            ),
            positive("cover", "Concrete cover of the bottom bars.", "mm", "c"),
            positive("concrete_grade", "Concrete grade, 30 for C30.", "1", "C"),
            positive("bar_diameter", "Diameter of the main bars.", "mm", "d_s"),
            positive("bar_spacing", "Spacing of the main bars.", "mm", "s"),
            positive(
                "distribution_diameter", "Strip footing: diameter of the bars along the wall.", "mm", "d_1", False
            ),
            positive("distribution_spacing", "Strip footing: spacing of the bars along the wall.", "mm", "s_1", False),
        ),
        outputs=(
            Output("rules_failed", "Number of rules that are not met.", "1", "n_f"),
            Output("rules_checked", "Number of rules that were checked.", "1", "n_r"),
            Output("main_steel", "Area of the main bars per metre.", "mm**2/m", "a_s"),
            Output("steel_ratio", "Main steel over the section of full height.", "percent", "ρ"),
            Output("distribution_share", "Distribution steel over main steel.", "percent", "ρ_d"),
            Output("minimum_cover", "Smallest cover of the code.", "mm", "c_min"),
            Output("bar_length", "Length that the main bars may have.", "m", "l_s"),
            Output("bar_length_factor", "Factor for the shortened bars.", "1", "k_l", intermediate=True),
        ),
        formulas=(
            "a_s = π·d_s²/(4·s), ρ = a_s/h ≥ 0.15 %",
            "ρ_d = (d_1²/s_1)/(d_s²/s) ≥ 15 %",
            "c_min = 40 mm on lean concrete, 70 mm on soil",
            "b ≥ 2.5 m: l_s = 0.9·b, bars staggered; otherwise l_s = b − 2·c",
        ),
        assumptions=(
            "The concrete grade follows GB 55003-2021 (C25), which is stricter than GB 50007-2011 (C20).",
            "The steel ratio uses a rectangle of full height, on the safe side for stepped and sloped footings.",
        ),
        limitations=(
            SCOPE,
            "Durability may ask for more cover and a higher grade.",
            "Starter bars of the column, corners and crossings of strip footings are not covered.",
        ),
        sources=(
            gb50007("8.2.1, items 1 to 5", "Sizes, cushion, bars, cover and shortened bars."),
            gb55003("6.2.4", "Concrete grade, smallest steel and cover."),
        ),
        related=("mechanical/C-4104", "mechanical/C-4005", "mechanical/C-4101"),
        formula=_formula,
    )
)
