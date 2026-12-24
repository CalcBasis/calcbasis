"""mechanical/C-6803 — Round reinforced concrete section in bending (GB/T 50010 Appendix E)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, STEEL, gb50010, stress_block, weak_concrete
from ._gb import not_negative, positive, zero
from ._pile_body import SCOPE, round_moment

CALC_ID = "mechanical/C-6803"
_MOST = 0.08  # largest steel ratio that the search tries


def _capacity(v, steel, stress, strength):
    """Moment in N*mm that is left for the loads, share α, and extra eccentricity in mm."""
    radius, ring = v["diameter"] / 2.0, v["bar_circle"] / 2.0
    press, pull = v["axial_load"] * 1000.0, v["tension"] * 1000.0
    found = round_moment(press, radius, ring, steel, stress, strength)
    if found is None:
        return None
    share, moment = found
    if pull > 0.0:
        return moment * (1.0 - pull / (strength * steel)) if steel > 0.0 else -1.0, share, 0.0
    extra = max(20.0, v["diameter"] / 30.0) if press > 0.0 else 0.0
    return moment / v["second_order_factor"] - press * extra, share, extra


def _formula(v, ctx):
    if v["axial_load"] > 0.0 and v["tension"] > 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the pile is pressed and pulled at once.", hint="Give axial_load or tension."
        )
    if v["bar_circle"] >= v["diameter"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars lie outside the concrete.",
            hint="bar_circle goes through the centres of the bars.",
        )
    steel, moment = v.get("steel_area"), v.get("moment")
    if steel is None and moment is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give steel_area, moment, or both.",
            hint="steel_area gives the strength, moment gives the steel.",
        )
    weak_concrete(v["concrete"], v["steel"], ctx)
    stress = stress_block(v["concrete"])[0] * CONCRETE[v["concrete"]][0]
    strength = STEEL[v["steel"]][1]
    gross = math.pi * v["diameter"] ** 2 / 4.0
    result = {}
    if steel is not None:
        found = _capacity(v, steel, stress, strength)
        if found is None or found[0] <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the axial load alone is more than the section can take.",
                hint="Use more steel or a larger diameter.",
            )
        capacity, share, extra = found
        result = {
            "moment_capacity": capacity / 1e6,
            "compressed_share": share,
            "extra_eccentricity": extra,
            "steel_ratio": 100.0 * steel / gross,
        }
        if moment is not None:
            result["utilization"] = use = 100.0 * moment * 1e6 / capacity
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn("overloaded", f"The moment is {use:.4g} % of what the section can take.")
    if moment is not None:

        def enough(area):
            got = _capacity(v, area, stress, strength)
            return got is not None and got[0] >= moment * 1e6

        low, high = 0.0, _MOST * gross
        if not enough(high):
            ctx.warn("too_much_steel", "Even 8 % of steel is not enough. The section is too small.")
        elif enough(low):
            result["steel_needed"] = result["ratio_needed"] = 0.0
        else:
            for _ in range(80):
                mid = (low + high) / 2.0
                low, high = (low, mid) if enough(mid) else (mid, high)
            result["steel_needed"], result["ratio_needed"] = high, 100.0 * high / gross
        if "steel_needed" in result:
            ctx.warn("least_steel", "Compare the steel with the least steel of the code (C-6812 for bored piles).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Round reinforced concrete section in bending (GB/T 50010 Appendix E)",
        version="1.0.0",
        summary="Moment that a round concrete section with bars around its edge can take together with compression or tension, and the steel it needs, to GB/T 50010, E.0.2, E.0.4 and E.0.5.",
        keywords=(
            "圆桩受弯配多少钢筋",
            "圆桩配多少钢筋",
            "round section",
            "circular section",
            "bored pile bending",
            "pile reinforcement",
            "moment and axial force",
            "eccentric compression",
            "column",
            "圆形截面",
            "圆形截面受弯",
            "圆形截面压弯",
            "灌注桩配筋",
            "桩身配筋计算",
            "沿周边均匀配筋",
            "偏心受压",
            "支护桩配筋",
            "GB/T 50010",
        ),
        inputs=(
            positive("diameter", "Diameter of the pile.", "mm", "D"),
            positive("bar_circle", "Diameter of the circle through the centres of the bars.", "mm", "D_s"),
            Param("concrete", "Concrete grade.", kind="choice", choices=tuple(CONCRETE), symbol="C"),
            Param(
                "steel",
                "Steel grade of the bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="usual ribbed bars",
            ),
            positive(
                "steel_area",
                "Area of all bars, for the strength. Leave out to find only the steel that is needed.",
                "mm**2",
                "A_s",
                False,
            ),
            not_negative("moment", "Design moment, for a check and for the steel that is needed.", "kN*m", "M", False),
            zero(
                "axial_load",
                "Design compression that acts with the moment. Use the smallest value too: less compression often needs more steel.",
                "kN",
                "N",
                "bending alone",
            ),
            zero("tension", "Design tension that acts with the moment.", "kN", "N_t", "no tension"),
            Param(
                "second_order_factor",
                "Factor on the eccentricity for the bending of a slender pile (5.8.5 of JGJ 94).",
                unit="1",
                symbol="η_s",
                hard_min=1.0,
                default=1.0,
                default_reason="the soil holds the pile",
            ),
        ),
        outputs=(
            Output("moment_capacity", "Moment that the section can take together with the axial load.", "kN*m", "M_R"),
            Output("utilization", "Moment over strength.", "percent", "η"),
            Output("steel_needed", "Steel that the moment needs.", "mm**2", "A_s1"),
            Output("ratio_needed", "The same steel over the area of the pile.", "percent", "ρ_1"),
            Output("steel_ratio", "Steel over the area of the pile.", "percent", "ρ"),
            Output("compressed_share", "Half the angle of the pressed part, over 180 degrees.", "1", "α"),
            Output("extra_eccentricity", "Extra eccentricity.", "mm", "e_a"),
        ),
        formulas=(
            "N = α_1·f_c·A·(α − sin(2·π·α)/(2·π)) + (α − α_t)·f_y·A_s",
            "M_u = 2/3·α_1·f_c·A·r·sin³(π·α)/π + f_y·A_s·r_s·(sin(π·α) + sin(π·α_t))/π",
            "α_t = 1.25 − 2·α, between 0 and 1",
            "compression: M_R = M_u/η_s − N·e_a, e_a = max(20 mm, D/30)",
            "bending alone: N = 0, M_R = M_u",
            "tension: M_R = M_u·(1 − N_t/(f_y·A_s)), M_u at N = 0",
            "r = D/2, r_s = D_s/2, A = π·D²/4",
            "A_s1: least steel with M_R = M",
            "α_1 = 1.0 up to C50, 0.94 at C80, linear between",
        ),
        assumptions=(
            "At least six bars that stand evenly around the edge.",
            "The formulas of the code stand for a plane-strain calculation. They differ from it by a few per cent.",
            "The code does not name an upper limit of 1 for α_t. It is needed when there is very little steel.",
        ),
        limitations=(
            SCOPE,
            "For ring sections, such as pipe piles, see C-6806.",
            "For an earthquake divide the strength by the factor γ_RE of GB/T 50010, or multiply the loads by it.",
            "Bars that stand closer on one side, as in some retaining walls, are not covered.",
        ),
        sources=(
            gb50010("E.0.2, E.0.4, E.0.5", "Round sections with bars around the edge."),
            gb50010("6.2.5, 6.2.25", "Extra eccentricity, and tension with a moment."),
        ),
        related=(
            "mechanical/C-6804",
            "mechanical/C-6812",
            "mechanical/C-6601",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)
