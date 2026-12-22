"""mechanical/L-9103 — equivalent static pressure of a natural gas explosion, EN 1991-1-7 D.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_accidental import en1991_1_7
from ._gb_live_sources import gb50009

CALC_ID = "mechanical/L-9103"


def _formula(v, ctx):
    ratio = v["vent_area"] / v["room_volume"]
    if not 0.05 * (1 - 1e-9) <= ratio <= 0.15 * (1 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: A_v/V = {ratio:.4g} 1/m is outside 0.05 to 0.15.",
            hint="Change the vent area; the expressions are not valid outside this range.",
        )
    first = 3.0 + v["vent_failure_pressure"]
    second = 3.0 + 0.5 * v["vent_failure_pressure"] + 0.04 / ratio**2
    pressure = max(first, second)
    if pressure > 50.0:
        pressure = 50.0
        ctx.warn("pressure_capped", "No pressure above 50 kN/m² need be taken into account.")
    return {
        "design_pressure": pressure,
        "pressure_failure": first,
        "pressure_venting": second,
        "vent_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gas explosion pressure in a room with vents (EN 1991-1-7)",
        version="1.0.0",
        summary="Equivalent static pressure of an internal natural gas explosion in a room with windows or vent panels by EN 1991-1-7 D.2, the source of GB 50009-2012 10.2.3.",
        keywords=(
            "EN 1991-1-7",
            "GB 50009",
            "gas explosion",
            "internal explosion",
            "venting area",
            "deflagration",
            "vent panel",
            "燃气爆炸等效静力荷载",
            "室内爆炸压力",
            "泄压面积",
            "通口板",
            "偶然荷载",
        ),
        inputs=(
            Param(
                "vent_failure_pressure",
                "Static pressure at which the vents or windows fail; the largest value if they differ.",
                unit="kN/m^2",
                symbol="p_stat",
                hard_min=0.0,
            ),
            Param(
                "vent_area",
                "Area of the venting components.",
                unit="m^2",
                symbol="A_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "room_volume",
                "Volume of the room.",
                unit="m^3",
                symbol="V",
                hard_max=1000.0,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_pressure", "Equivalent static pressure on all surfaces of the room.", "kN/m^2", "p_d"),
            Output("pressure_failure", "Pressure from the failure of the vents.", "kN/m^2", "p_1"),
            Output("pressure_venting", "Pressure from the venting.", "kN/m^2", "p_2"),
            Output("vent_ratio", "Vent area over volume.", "1/m", "A_v/V"),
        ),
        formulas=(
            "p_1 = 3 + p_stat",
            "p_2 = 3 + p_stat/2 + 0.04/(A_v/V)²",
            "p_d = max(p_1, p_2) ≤ 50 kN/m²",
        ),
        assumptions=("The pressure acts at the same time on all bounding surfaces of the room.",),
        limitations=(
            "Valid for natural gas, V up to 1000 m³ and A_v/V from 0.05 to 0.15 1/m.",
            "The public copy of GB 50009-2012 prints the last term of (10.2.3-2) as 0.04 (A_v/V)², which would make it vanish. Its commentary names EN 1991-1-7 as the source, so the EN form is used here; it is on the safe side.",
            "Dust, vapour and tunnel explosions have other rules.",
        ),
        sources=(
            en1991_1_7("Annex D, D.2, expressions (D.4) to (D.6)", "Pressures in kN/m², area in m², volume in m³."),
            gb50009("10.2.3, expressions (10.2.3-1) and (10.2.3-2)", "Same limits of volume and vent ratio."),
        ),
        related=(
            "mechanical/L-9006",
            "mechanical/L-9107",
        ),
        formula=_formula,
    )
)
