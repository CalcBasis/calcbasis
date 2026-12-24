"""mechanical/R-6403 — Anchorage and lap length in an earthquake (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    GRADES,
    SCOPE,
    STEEL,
    gb50010,
    weak_concrete,
)

CALC_ID = "mechanical/R-6403"
QUAKE_FACTOR = {"none": 1.0, "one": 1.15, "two": 1.15, "three": 1.05, "four": 1.0}


def _formula(v, ctx):
    grade, d, steel = v["seismic_grade"], v["bar_diameter"], v["steel"]
    plain = steel == "HPB300"
    basic = (0.16 if plain else 0.14) * STEEL[steel][1] / min(CONCRETE[v["concrete"]][1], CONCRETE["C60"][1]) * d
    if plain and v["coating"] == "epoxy":
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the factor for epoxy is for ribbed bars only.",
            hint="Choose coating none, or a ribbed steel grade.",
        )
    factor = (
        (1.10 if d > 25.0 and not plain else 1.0)
        * (1.25 if v["coating"] == "epoxy" else 1.0)
        * (1.10 if v["disturbed"] == "yes" else 1.0)
    )
    if v["cover"] is not None:
        if v["cover"] >= 3.0 * d:
            factor *= 0.8 - 0.05 * (min(v["cover"] / d, 5.0) - 3.0)
        if v["cover"] <= 5.0 * d:
            ctx.warn(
                "cross_bars",
                f"With a cover up to 5 bar diameters, 8.3.1 asks for cross bars of at least {d / 4.0:.3g} mm along the anchorage.",
            )
    factor = max(factor, 0.6)
    static = max(factor * basic, 200.0)
    quake = QUAKE_FACTOR[grade]
    seismic = quake * static
    share = v["lap_share"]
    lap_factor = 1.2 + 0.2 * (max(share, 25.0) - 25.0) / 25.0 if share <= 50.0 else 1.4 + 0.2 * (share - 50.0) / 50.0
    lap = max(lap_factor * seismic, 300.0)
    if share > 50.0:
        ctx.warn("too_many_laps", "In an earthquake at most 50 % of the bars should be joined in one zone.")
    if d > 25.0:
        ctx.warn("no_lap", "Tension bars above 25 mm should not be lapped. Weld them or use couplers.")
    weak_concrete(v["concrete"], steel, ctx)
    return {
        "seismic_anchorage": seismic,
        "seismic_lap": lap,
        "lap_zone": 1.3 * lap,
        "tie_spacing": min(5.0 * d, 100.0),
        "static_anchorage": static,
        "basic_length": basic,
        "seismic_basic": quake * basic,
        "quake_factor": quake,
        "length_factor": factor,
        "lap_factor": lap_factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Anchorage and lap length in an earthquake (GB/T 50010)",
        version="1.0.0",
        summary="Anchorage length and lap length of bars in tension in concrete members that must resist earthquakes, by seismic grade, to GB/T 50010, 11.1.7.",
        keywords=(
            "seismic anchorage length",
            "seismic lap length",
            "development length",
            "splice",
            "抗震锚固长度",
            "抗震搭接长度",
            "laE",
            "llE",
            "锚固长度修正系数",
            "钢筋搭接",
            "GB 50010",
        ),
        inputs=(
            GRADES,
            positive("bar_diameter", "Diameter of the bar.", "mm", "d"),
            CONCRETE_GRADE,
            Param(
                "steel",
                "Grade of the bars. HRB400 also stands for HRBF400 and RRB400, HRB500 for HRBF500.",
                kind="choice",
                choices=("HPB300", "HRB400", "HRB500"),
            ),
            positive(
                "cover", "Concrete cover of the bar, for the cut of the length from 3 diameters on.", "mm", "c", False
            ),
            Param(
                "coating",
                "epoxy: ribbed bars with a coat of epoxy.",
                kind="choice",
                choices=("none", "epoxy"),
                default="none",
                default_reason="bars are rarely coated",
            ),
            Param(
                "disturbed",
                "yes: the bar may be moved while the concrete sets, as in slipforms.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="ordinary formwork",
            ),
            Param(
                "lap_share",
                "Share of the bars that are lapped in one zone.",
                unit="percent",
                symbol="p_l",
                default=25.0,
                default_reason="the most that is wanted in beams, slabs and walls",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("seismic_anchorage", "Anchorage length in an earthquake.", "mm", "l_aE"),
            Output("seismic_lap", "Lap length in an earthquake.", "mm", "l_lE"),
            Output("lap_zone", "Length of the zone in which laps count together.", "mm", "l_z"),
            Output("tie_spacing", "Largest spacing of the ties along the lap.", "mm", "s_l"),
            Output("static_anchorage", "Anchorage length without an earthquake.", "mm", "l_a"),
            Output("basic_length", "Basic anchorage length.", "mm", "l_ab"),
            Output(
                "seismic_basic", "Basic length with the factor for earthquakes, for hooks and joints.", "mm", "l_abE"
            ),
            Output("quake_factor", "Factor for earthquakes.", "1", "ζ_aE"),
            Output("length_factor", "Factor for bar and cover.", "1", "ζ_a"),
            Output("lap_factor", "Factor for laps.", "1", "ζ_l"),
        ),
        formulas=(
            "l_aE = ζ_aE·l_a, l_abE = ζ_aE·l_ab, l_lE = max(ζ_l·l_aE, 300 mm)",
            "ζ_aE = 1.15 for grades one and two, 1.05 for three, 1.00 for four",
            "l_a = max(ζ_a·l_ab, 200 mm), l_ab = α·f_y/f_t·d, α = 0.14 (plain bars 0.16), f_t at most that of C60",
            "ζ_a: 1.10 for d > 25 mm, 1.25 for epoxy, 1.10 for disturbed bars, 0.80 for c = 3·d to 0.70 for c ≥ 5·d, multiplied, at least 0.6",
            "ζ_l = 1.2, 1.4, 1.6 for p_l ≤ 25, 50, 100 %, linear between",
            "l_z = 1.3·l_lE, s_l = min(5·d, 100 mm)",
        ),
        assumptions=(
            "The bar reaches its full design strength. An earthquake loads it back and forth, which weakens the bond.",
        ),
        limitations=(
            SCOPE,
            "The cut for more steel than needed is not allowed in earthquakes (8.3.2), so there is no input for it.",
            "Keep laps out of the dense zones at the ends of beams and columns. Otherwise use couplers or welds.",
            "For lengths without an earthquake use C-1411.",
        ),
        sources=(
            gb50010("11.1.7", "Anchorage and laps in earthquakes."),
            gb50010("8.3.1, 8.3.2, 8.4.3, 8.4.4", "Lengths without an earthquake."),
            gb50010("11.1.8", "Ties along laps."),
        ),
        related=(
            "mechanical/C-1411",
            "mechanical/R-6005",
            "mechanical/R-4305",
        ),
        formula=_formula,
    )
)
