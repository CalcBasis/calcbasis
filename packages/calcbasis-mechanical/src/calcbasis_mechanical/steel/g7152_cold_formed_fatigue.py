"""mechanical/G-7152 — fatigue of cold-formed steel members and connections, AISI S100-16 chapter M."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import s100

CALC_ID = "mechanical/G-7152"
RULES = {  # section M4: constant C_f, threshold in MPa
    "fastener_shear": (22.0e8, 48.0),
    "threaded_tension": (3.9e8, 48.0),
}


def _formula(v, ctx):
    if v["detail"] == "table_category":
        constant, threshold = v["constant"], v["table_threshold"]
        if constant is None or threshold is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: constant and table_threshold are needed for table_category. No result is returned.",
                hint="Take both from table M1-1 of AISI S100-16 for the stress category of the detail.",
            )
    else:
        if v["constant"] is not None or v["table_threshold"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: constant and table_threshold belong to table_category only. No result is returned.",
                hint="Leave both out: section M4 fixes them for fasteners.",
            )
        constant, threshold = RULES[v["detail"]]
    cycles = v["cycles"]
    curve = (327.0 * constant / cycles) ** 0.333
    design = max(curve, threshold)
    out = {
        "design_stress_range": design,
        "curve_stress_range": curve,
        "threshold": threshold,
        "threshold_cycles": 327.0 * constant / threshold ** (1.0 / 0.333),
    }
    if cycles < 20000.0:
        ctx.warn("few_cycles", "Below 20 000 cycles the specification asks for no fatigue check.")
    used = v["stress_range"]
    if used is not None:
        out["utilisation"] = used / design
        if used <= threshold:
            ctx.warn("no_limit", "The stress range is below the threshold: the life is not limited by fatigue.")
        else:
            out["life"] = 327.0 * constant / used ** (1.0 / 0.333)
        if used > design:
            ctx.warn("overstressed", "The stress range is above the design stress range.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue of cold-formed steel members and connections: design stress range (AISI S100)",
        version="1.0.0",
        summary=(
            "Design stress range of cold-formed steel for a number of load cycles and a detail category, with the threshold for "
            "endless life, the check of a given stress range and the life in cycles."
        ),
        keywords=(
            "cold-formed steel fatigue design stress range",
            "AISI S100 chapter M fatigue",
            "stress category light gauge weld fatigue",
            "screw connection sheet fatigue cycles",
            "冷弯薄壁型钢 疲劳 设计应力幅",
            "薄板 焊缝 螺钉 疲劳 循环次数 AISI S100",
            "冷弯型钢 疲劳类别 应力幅 寿命",
        ),
        inputs=(
            Param(
                "detail",
                "table_category: a detail of table M1-1, with its constant and threshold. fastener_shear: sheet at fasteners "
                "in shear. threaded_tension: bolt or rod in tension on the net area.",
                kind="choice",
                choices=("table_category", *RULES),
            ),
            Param(
                "constant",
                "Constant C_f of the stress category, as printed in table M1-1.",
                unit="1",
                symbol="C_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "table_threshold",
                "Threshold stress range of the stress category in table M1-1.",
                unit="MPa",
                symbol="F_TH,t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("cycles", "Number of stress cycles in the design life.", unit="1", symbol="N", hard_min=1.0),
            Param(
                "stress_range",
                "Stress range under service live load.",
                unit="MPa",
                symbol="f_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("design_stress_range", "Design stress range.", "MPa", "F_SR"),
            Output("utilisation", "Stress range over design stress range.", "1", "f_r/F_SR"),
            Output("life", "Cycles that the given stress range allows.", "1", "N_f"),
            Output("threshold", "Threshold stress range.", "MPa", "F_TH"),
            Output("curve_stress_range", "Stress range of the sloping curve.", "MPa", "F_c", intermediate=True),
            Output("threshold_cycles", "Cycles where the curve meets the threshold.", "1", "N_TH", intermediate=True),
        ),
        formulas=(
            "F_SR = max(F_c, F_TH), F_c = (327·C_f/N)^0.333 (MPa)",
            "C_f and F_TH: from table M1-1 for the stress category, or",
            "Sheet at fasteners in shear: C_f = 22·10^8, F_TH = 48 MPa",
            "Threads in tension: C_f = 3.9·10^8, F_TH = 48 MPa",
            "N_f = 327·C_f/f_r^(1/0.333) for f_r > F_TH",
        ),
        assumptions=(
            "Stresses are elastic nominal stresses, without a stress concentration factor. Prying is included for bolts.",
            "N counts every stress cycle: cycles per day · 365 · years.",
        ),
        limitations=(
            "Corrosion protection or a mild atmosphere, and temperatures up to 149 °C.",
            "Not for earthquakes, nor for wind on ordinary buildings, where the specification asks for no fatigue check.",
            "All cycles have the same range. Mixed ranges need a damage sum.",
        ),
        sources=(s100("M1, table M1-1, M2, M3, M4"),),
        related=("mechanical/G-7122", "mechanical/G-7123", "mechanical/G-7120"),
        formula=_formula,
    )
)
