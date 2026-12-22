"""mechanical/T-7005 — remaining thickness of a tank bottom and time to the next internal inspection (API 653)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import optional_zero, positive
from ._inservice import INCH, INSPECTOR, OTHER_EDITIONS, api653

CALC_ID = "mechanical/T-7005"


def _formula(v, ctx):
    soil, product = v["soil_side_thickness"], v["product_side_thickness"]
    start = min(soil, product)
    rate = v["soil_side_rate"]
    if (v["original_thickness"] is None) != (v["age"] is None) or (rate is None) == (v["age"] is None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give either soil_side_rate, or original_thickness with age.",
            hint="Use soil_side_rate = 0 for a bottom with effective cathodic protection.",
        )
    if rate is None:
        rate = (v["original_thickness"] - soil) / v["age"]
        if rate < 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bottom is thicker than the original plate.",
                hint="Check original_thickness and soil_side_thickness.",
            )
    total = rate + v["product_side_rate"]
    floor = (0.10 if v["leak_protection"] == "none" else 0.05) * INCH
    if start <= floor:
        longest = 0.0
    elif total == 0.0:
        longest = 20.0
    else:
        longest = min(20.0, (start - floor) / total)
    out = {
        "longest_interval": longest,
        "required_thickness": floor,
        "total_rate": total,
        "governing_side": 1.0 if soil <= product else 2.0,
    }
    if v["interval"] is not None:
        years = v["interval"]
        remaining = start - years * total
        out["remaining_thickness"] = max(remaining, 0.0)
        out["start_thickness"] = floor + years * total
        if years > 20.0 * (1.0 + 1e-9):
            ctx.warn("above_20_years", "API 653 allows at most 20 years without a risk-based assessment.")
        if remaining < floor * (1.0 - 1e-9):
            ctx.warn(
                "bottom_too_thin", "The bottom will be too thin at the end. Repair or line it, or inspect earlier."
            )
    elif longest == 0.0:
        ctx.warn("bottom_too_thin", "The bottom is already too thin. Repair, line or replace it.")
    if v["critical_plate"] is not None and v["shell_minimum"] is not None:
        out["critical_zone_thickness"] = max(min(0.5 * v["critical_plate"], 0.5 * v["shell_minimum"]), 0.1 * INCH)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="API 653 tank bottom thickness and internal inspection interval",
        version="1.0.0",
        summary=(
            "Thickness that is left of a tank bottom at the next internal inspection after corrosion from both sides, and "
            "the longest interval until then."
        ),
        keywords=(
            "tank bottom minimum remaining thickness MRT",
            "API 653 internal inspection interval",
            "tank floor corrosion rate",
            "soil side corrosion tank bottom",
            "罐底剩余厚度",
            "罐底腐蚀",
            "储罐内部检验周期",
        ),
        inputs=(
            positive("soil_side_thickness", "Thickness left by corrosion from below, after repairs.", "mm", "RT_bc"),
            positive(
                "product_side_thickness", "Thickness left by corrosion from inside, after repairs.", "mm", "RT_ip"
            ),
            Param(
                "soil_side_rate",
                "Largest corrosion rate from below. 0 with effective cathodic protection.",
                unit="mm/year",
                symbol="UP_r",
                required=False,
                hard_min=0.0,
                hard_max=50.0,
            ),
            positive("original_thickness", "Original thickness of the bottom, to find the rate.", "mm", "t_o", False),
            positive("age", "Years in service of the bottom, to find the rate.", "year", "a", False),
            optional_zero(
                "product_side_rate",
                "Largest corrosion rate from inside. 0 for a coating that lasts the whole interval.",
                "mm/year",
                "StP_r",
                "no corrosion from inside given",
                hard_max=50.0,
            ),
            positive("interval", "Planned time to the next internal inspection.", "year", "O_r", False),
            Param(
                "leak_protection",
                "Protection against leaks: none, detection (with containment) or lining (reinforced, above 1.27 mm).",
                kind="choice",
                choices=("none", "detection", "lining"),
                default="none",
                default_reason="the thicker limit, on the safe side",
            ),
            positive(
                "critical_plate", "Original bottom plate at the shell, without its allowance.", "mm", "t_b", False
            ),
            positive("shell_minimum", "Smallest thickness of the lowest shell course, t_min.", "mm", "t_min", False),
        ),
        outputs=(
            Output("longest_interval", "Longest time to the next internal inspection.", "year", "O_max"),
            Output("remaining_thickness", "Thickness left at the end of the planned interval.", "mm", "MRT"),
            Output("required_thickness", "Smallest thickness at the next inspection.", "mm", "MRT_min"),
            Output("start_thickness", "Thickness that is needed now for the planned interval.", "mm", "RT_req"),
            Output("total_rate", "Corrosion rate from both sides.", "mm/year", "r"),
            Output("governing_side", "Side with the thinner plate: 1 = soil side, 2 = product side.", "1", "k"),
            Output("critical_zone_thickness", "Smallest thickness within 76 mm of the shell.", "mm", "t_cz"),
        ),
        formulas=(
            "MRT = min(RT_bc, RT_ip) − O_r·(StP_r + UP_r)",
            "UP_r = (t_o − RT_bc)/a if it is not given, r = StP_r + UP_r",
            "MRT_min = 2.54 mm without leak protection, 1.27 mm with detection and containment or a reinforced lining",
            "O_max = min(20 years, (min(RT_bc, RT_ip) − MRT_min)/r), RT_req = MRT_min + O_r·r",
            "t_cz = max(min(0.5·t_b, 0.5·t_min), 2.54 mm)",
        ),
        assumptions=("Corrosion goes on at a constant rate, and the deepest spots of both sides can meet.",),
        limitations=(
            OTHER_EDITIONS,
            INSPECTOR,
            "If no corrosion rate is known, also not from similar tanks, the interval is at most 10 years.",
            "Not for annular plates; see mechanical/T-7006. A risk-based interval is not covered.",
        ),
        sources=(api653("4.4.7, 6.4.2 and Table 6-1", "Formula for MRT, limits, longest interval, critical zone."),),
        related=("mechanical/T-7004", "mechanical/T-7006", "mechanical/T-3001"),
        formula=_formula,
    )
)
