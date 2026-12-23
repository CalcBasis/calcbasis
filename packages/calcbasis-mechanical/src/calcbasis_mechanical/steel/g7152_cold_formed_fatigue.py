"""mechanical/G-7152 — fatigue of cold-formed steel members and connections, AISI S100-16 chapter M."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._aisi_s100 import s100

CALC_ID = "mechanical/G-7152"
DETAILS = {  # constant C_f, threshold in MPa
    "category_i": (3.2e10, 172.0),
    "category_ii": (1.0e10, 103.0),
    "category_iii": (3.2e9, 110.0),
    "category_iv": (1.0e9, 62.0),
    "fastener_shear": (22.0e8, 48.0),
    "threaded_tension": (3.9e8, 48.0),
}


def _formula(v, ctx):
    constant, threshold = DETAILS[v["detail"]]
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
                "category_i: as-rolled surface, sheared edges, bends. category_ii: continuous longitudinal weld. "
                "category_iii: welded attachment up to 50.8 mm long, transverse fillet weld, bolt, screw or spot weld. "
                "category_iv: longitudinal attachment over 50.8 mm, intermittent weld. fastener_shear: sheet at fasteners in "
                "shear. threaded_tension: bolt or rod in tension on the net area.",
                kind="choice",
                choices=tuple(DETAILS),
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
            "Category I: C_f = 3.2·10^10, F_TH = 172 MPa",
            "Category II: C_f = 1.0·10^10, F_TH = 103 MPa",
            "Category III: C_f = 3.2·10^9, F_TH = 110 MPa",
            "Category IV: C_f = 1.0·10^9, F_TH = 62 MPa",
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
