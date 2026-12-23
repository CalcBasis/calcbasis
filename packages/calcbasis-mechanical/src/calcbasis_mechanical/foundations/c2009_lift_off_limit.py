"""mechanical/C-2009 — Limit for the part of a base that lifts off (GB 50135, JGJ 6, GB 50011)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE, gb50011, gb50135, jgj6

CALC_ID = "mechanical/C-2009"

LIMITS = {
    "television_tower_service": 0.0,
    "wind_turbine_operation": 0.0,
    "sightseeing_tower_seismic": 0.0,
    "process_tower_operation": 0.0,
    "process_tower_shutdown": 15.0,
    "other_tower": 25.0,
    "tall_building_no_seismic": 0.0,
    "slender_building_seismic": 0.0,
    "other_building_seismic": 15.0,
}


def _formula(v, ctx):
    lifted = 100.0 - v["contact_share"]
    limit = LIMITS[v["structure"]]
    if lifted > limit + 1e-9:
        ctx.warn("lift_off_too_large", f"{lifted:.3g} % of the base lifts off; the limit is {limit:g} %.")
    return {
        "lifted_share": lifted,
        "allowed_share": limit,
        "needed_contact": 100.0 - limit,
        "margin": limit - lifted,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Limit for the part of a base that lifts off (GB 50135, JGJ 6, GB 50011)",
        version="1.0.0",
        summary="Compares the part of a footing base without soil pressure with the largest part that the Chinese codes allow for towers, chimneys and buildings, for the load case in question.",
        keywords=(
            "zero pressure zone",
            "lift off limit",
            "base contact area",
            "footing uplift area",
            "零应力区",
            "脱开面积",
            "基底脱开",
            "高耸结构",
            "GB 50135",
            "JGJ 6",
        ),
        inputs=(
            Param(
                "contact_share",
                "Part of the base area that presses on the soil.",
                unit="percent",
                symbol="κ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "structure",
                "Structure and load case. seismic: with earthquake; slender: height over width above 4.",
                kind="choice",
                choices=tuple(LIMITS),
            ),
        ),
        outputs=(
            Output("lifted_share", "Part of the base without soil pressure.", "percent", "κ_0"),
            Output("allowed_share", "Largest part that the code allows.", "percent", "κ_T"),
            Output("needed_contact", "Smallest part of the base in contact.", "percent", "κ_min"),
            Output("margin", "Allowed part less the present part; negative when the rule is not met.", "percent", "Δκ"),
        ),
        formulas=(
            "κ_0 = 100 % − κ",
            "κ_T by structure and load case: 0, 15 % or 25 %",
            "κ_min = 100 % − κ_T, Δκ = κ_T − κ_0",
        ),
        assumptions=(
            "contact_share comes from the characteristic load combination, or from the seismic one where the choice says so.",
        ),
        limitations=(
            SCOPE,
            "For sightseeing towers and slender buildings under earthquake the codes say that lift-off should be avoided, not that it must be.",
            "For the strength of the footing itself, the design loads may lift off more than this.",
        ),
        sources=(
            gb50135("7.1.3", "Limits for towers: none, 15 % and 1/4."),
            jgj6("5.3.1 and 5.3.3", "Raft and box foundations of tall buildings."),
            gb50011("4.2.4", "Lift-off under earthquake: none above a height to width ratio of 4, otherwise 15 %."),
        ),
        related=(
            "mechanical/C-2001",
            "mechanical/C-2003",
            "mechanical/C-2004",
            "mechanical/C-2005",
        ),
        formula=_formula,
    )
)
