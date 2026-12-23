"""mechanical/C-4205 — Anchorage of the bars in a footing (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import SCOPE_CODES as SCOPE
from ._codes import YIELD_STRENGTH, aci318, check_range
from ._gb import positive
from .c1412_anchorage_by_code import _aci318 as development

CALC_ID = "mechanical/C-4205"


def _formula(v, ctx):
    f, fy, bar = v["concrete_strength"], v["yield_strength"], v["bar_diameter"]
    check_range("aci318_95", f, fy, CALC_ID)
    room = (v["footing_side"] * 1e3 - v["column_side"]) / 2.0 - v["side_cover"]
    if room <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no length is left between the column and the edge.",
            hint="footing_side is in m, column_side and side_cover in mm unless you give other units.",
        )
    data = {**v, "position": "bottom", "lap_share": 100.0}
    length = development(data, bar, f, fy, v["stress_share"] / 100.0)
    straight, hooked = length["anchorage_length"], length["bent_length"]
    end = 1.0 if straight <= room * (1.0 + 1e-9) else 2.0 if hooked <= room * (1.0 + 1e-9) else 3.0
    if end == 2.0:
        ctx.warn("hook_needed", "Straight bars are too short. Bend them up with a standard hook, or use thinner bars.")
    if end == 3.0:
        ctx.warn(
            "not_anchored", "Neither straight nor hooked bars are long enough. Use thinner bars or a larger footing."
        )
    return {
        "straight_utilization": 100.0 * straight / room,
        "hook_utilization": 100.0 * hooked / room,
        "bar_end": end,
        "available_length": room,
        "straight_length": straight,
        "hook_length": hooked,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Anchorage of the bars in a footing (ACI 318-95)",
        version="1.0.0",
        summary="Room for a footing bar between the column face and the edge of the footing, against the length it needs straight or with a standard hook, to ACI 318-95, 12 and 15.6.",
        keywords=(
            "development length in footing",
            "footing bars anchorage",
            "hooked bars",
            "ACI 318",
            "基础钢筋锚固",
            "锚固长度校核",
            "弯钩",
            "美标锚固",
        ),
        inputs=(
            positive("footing_side", "Side of the footing along the bar.", "m", "L"),
            positive("column_side", "Side of the column along the bar.", "mm", "c_1"),
            positive("side_cover", "Concrete cover at the end of the bar.", "mm", "c_e"),
            positive(
                "bar_diameter",
                "Diameter of the bar.",
                "mm",
                "φ",
                hard_max=36.0,
                range_reason="thicker bars have no standard rule for hooks",
            ),
            positive("concrete_strength", "Specified cylinder strength of the footing concrete.", "MPa", "f_ck"),
            YIELD_STRENGTH,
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
            positive(
                "cover",
                "Clear cover below the bar. Give cover and spacing to use the shorter lengths they allow.",
                "mm",
                "c",
                False,
            ),
            positive("spacing", "Clear distance between the bars.", "mm", "a", False),
            Param(
                "coating",
                "Coating of the bar.",
                kind="choice",
                choices=("none", "epoxy"),
                default="none",
                default_reason="most bars have no coating",
            ),
        ),
        outputs=(
            Output("straight_utilization", "Needed over available length, for a straight bar.", "percent", "η"),
            Output("hook_utilization", "The same for a bar with a standard hook.", "percent", "η_h"),
            Output("bar_end", "1: straight bars are enough. 2: hooks are needed. 3: neither is enough.", "1", "m"),
            Output("available_length", "Length from the column face to the end of the bar.", "mm", "l_a"),
            Output("straight_length", "Development length of a straight bar.", "mm", "l_d"),
            Output(
                "hook_length",
                "Development length of a bar with a standard hook, to the outside of the hook.",
                "mm",
                "l_dh",
            ),
        ),
        formulas=(
            "l_a = (L − c_1)/2 − c_e",
            "l_d = 3/40·f_yk/√f_ck·β·γ/k·φ·r_s in psi, ≥ 12 in",
            "k = min(c + φ/2, (a + φ)/2)/φ, 1 to 2.5, γ = 0.8 up to No. 6 bars",
            "l_dh = 1200·φ/√f_ck·f_yk/60000·r_s in psi, ≥ 8·φ and 6 in",
            "η = l_d/l_a, η_h = l_dh/l_a",
        ),
        assumptions=(
            "The section for the anchorage is the column face, as for the moment.",
            "If cover or spacing is missing, k is 1, the safe side.",
            "No gain from cross bars.",
        ),
        limitations=(
            SCOPE,
            "For a round column use the square of the same area, see mechanical/C-4201. Below a steel base plate take the line halfway between the column face and the edge of the plate.",
            "The extra steel may not cut the length where the full strength must be anchored, as in earthquake design.",
            "Stepped or sloped footings need this check at each change of section.",
        ),
        sources=(aci318("12.2, 12.5, 15.4.2 and 15.6", "Development of reinforcement in footings."),),
        related=(
            "mechanical/C-1412",
            "mechanical/C-4203",
            "mechanical/C-4204",
            "mechanical/C-4303",
        ),
        formula=_formula,
    )
)
