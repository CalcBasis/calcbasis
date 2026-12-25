"""mechanical/C-1411 — Anchorage and lap length of reinforcing bars (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, SCOPE_CONCRETE, STEEL, gb50010, weak_concrete
from ._gb import positive

CALC_ID = "mechanical/C-1411"


def _formula(v, ctx):
    grade, steel, d = v["concrete"], v["steel"], v["bar_diameter"]
    ft = min(CONCRETE[grade][1], CONCRETE["C60"][1])
    fy = STEEL[steel][1]
    plain = steel == "HPB300"
    basic = (0.16 if plain else 0.14) * fy / ft * d
    factor = 1.0
    if d > 25.0 and not plain:
        factor *= 1.10
    if v["coating"] == "epoxy":
        if plain:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the factor for epoxy is for ribbed bars only.",
                hint="Choose coating none, or a ribbed steel grade.",
            )
        factor *= 1.25
    if v["disturbed"] == "yes":
        factor *= 1.10
    cover = v["cover"]
    if cover is not None:
        factor *= 0.8 - 0.1 * (min(max(cover / d, 3.0), 5.0) - 3.0) / 2.0 if cover >= 3.0 * d else 1.0
        if cover <= 5.0 * d:
            ctx.warn(
                "cross_bars",
                f"With a cover up to 5 bar diameters, 8.3.1 asks for cross bars of at least {d / 4.0:.3g} mm along the anchorage.",
            )
    if v["stress_share"] < 100.0:
        factor *= v["stress_share"] / 100.0
        ctx.warn(
            "reduced_for_stress",
            "The cut for extra steel is not allowed in earthquake design or under direct dynamic load.",
        )
    if factor < 0.6:
        factor = 0.6
        ctx.warn("factor_floor", "The product of the factors is below 0.6; 0.6 is used.")
    tension = max(factor * basic, 200.0)
    lap_factor = (
        max(1.2, 1.2 + 0.2 * (v["lap_share"] - 25.0) / 25.0)
        if v["lap_share"] <= 50.0
        else 1.4 + 0.2 * (v["lap_share"] - 50.0) / 50.0
    )
    lap = max(lap_factor * tension, 300.0)
    if d > 25.0:
        ctx.warn(
            "no_lap",
            "Tension bars above 25 mm should not be lapped (compression bars above 28 mm). Weld them or use couplers.",
        )
    weak_concrete(grade, steel, ctx)
    return {
        "basic_length": basic,
        "anchorage_length": tension,
        "hooked_length": 0.6 * basic,
        "compression_length": 0.7 * tension,
        "lap_length": lap,
        "compression_lap": max(0.7 * lap, 200.0),
        "lap_zone": 1.3 * lap,
        "length_factor": factor,
        "lap_factor": lap_factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Anchorage and lap length of reinforcing bars (GB/T 50010)",
        version="1.0.0",
        summary="Basic anchorage length, anchorage of a straight or hooked bar in tension and in compression, and the length of a lap.",
        keywords=(
            "anchorage length",
            "development length",
            "lap length",
            "splice",
            "hook",
            "锚固长度",
            "搭接长度",
            "基本锚固长度",
            "弯钩",
            "钢筋搭接",
            "GB 50010",
        ),
        inputs=(
            positive(
                "bar_diameter",
                "Diameter of the bar.",
                "mm",
                "d",
                hard_max=50.0,
                range_reason="the standard covers bars up to 50 mm",
            ),
            Param("concrete", "Strength grade of the concrete.", kind="choice", choices=tuple(CONCRETE)),
            Param(
                "steel",
                "Grade of the bars. HRB400 also stands for HRBF400 and RRB400, HRB500 for HRBF500.",
                kind="choice",
                choices=tuple(STEEL),
            ),
            positive(
                "cover",
                "Concrete cover of the bar. Give it to use the shorter length for a cover of at least 3 diameters.",
                "mm",
                "c",
                False,
            ),
            Param(
                "coating",
                "Coating of the bar.",
                kind="choice",
                choices=("none", "epoxy"),
                default="none",
                default_reason="most bars have no coating",
            ),
            Param(
                "disturbed",
                "Bars that can be shaken while the concrete sets, as in slipforming.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="bars in footings are held in place",
            ),
            Param(
                "stress_share",
                "Steel area that is needed over the area that is provided.",
                unit="percent",
                symbol="r_s",
                default=100.0,
                default_reason="the bar is used to its full strength",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "lap_share",
                "Part of the bars that is lapped within one lap zone.",
                unit="percent",
                symbol="p_l",
                default=50.0,
                default_reason="every second bar is lapped at one place",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("basic_length", "Basic anchorage length.", "mm", "l_ab"),
            Output("anchorage_length", "Anchorage length of a straight bar in tension.", "mm", "l_a"),
            Output(
                "hooked_length",
                "Length up to the outside of a hook or an end plate, for a bar in tension.",
                "mm",
                "l_h",
            ),
            Output("compression_length", "Anchorage length of a bar in compression.", "mm", "l_ac"),
            Output("lap_length", "Lap of bars in tension.", "mm", "l_l"),
            Output("compression_lap", "Lap of bars in compression.", "mm", "l_lc"),
            Output("lap_zone", "Length of the zone in which laps count as being at one place.", "mm", "l_z"),
            Output("length_factor", "Product of the factors for the anchorage length.", "1", "ζ_a"),
            Output("lap_factor", "Factor for the lap.", "1", "ζ_l"),
        ),
        formulas=(
            "l_ab = α·f_y/f_t·d, α = 0.14 ribbed, 0.16 plain, f_t at most that of C60",
            "ζ_a = 1.10 (d > 25)·1.25 (epoxy)·1.10 (disturbed)·cover·r_s ≥ 0.6",
            "cover: 0.8 at 3·d to 0.7 from 5·d, 1.0 below 3·d",
            "l_a = ζ_a·l_ab ≥ 200 mm, l_h = 0.6·l_ab, l_ac = 0.7·l_a",
            "ζ_l = 1.2, 1.4, 1.6 for p_l up to 25, 50, 100 %, linear between",
            "l_l = ζ_l·l_a ≥ 300 mm, l_lc = 0.7·l_l ≥ 200 mm, l_z = 1.3·l_l",
        ),
        assumptions=("The bar reaches its design strength, unless stress_share says less.",),
        limitations=(
            SCOPE_CONCRETE,
            "Earthquake design needs longer anchorage and laps (11.1.7), which are not included.",
            "Bars that hang free in tension members must not be lapped.",
            "A plain bar in tension needs a hook of 180° at its end. Hooks and end plates follow Table 8.3.3.",
        ),
        sources=(
            gb50010("8.3.1 to 8.3.4", "Anchorage of bars."),
            gb50010("8.4.2 to 8.4.5", "Laps."),
        ),
        related=(
            "mechanical/C-1401",
            "mechanical/C-4106",
            "mechanical/C-4104",
        ),
        formula=_formula,
    )
)
