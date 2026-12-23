"""mechanical/C-6211 — Pile capacity from driving, Gates and Engineering News formulas (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, positive
from ._piles import LOAD

CALC_ID = "mechanical/C-6211"

_KIP = 4.4482216152605  # kN
_FOOT_POUND = 1.3558179483314e-3  # kJ
SCOPE = "Follows a manual of the FHWA. The AASHTO specifications decide for a bridge in the United States."


def _formula(v, ctx):
    energy, gates = v["hammer_energy"] / _FOOT_POUND, v["formula"] == "gates"
    root, extra = 1.75 * math.sqrt(energy), 1.0 if v["hammer"] == "drop" else 0.1
    safety = v["safety_factor"]
    result = {}
    if v["penetration"] is None and v["wanted_capacity"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give penetration, wanted_capacity or both.",
            hint="penetration is the mean movement per blow at the end of driving.",
        )
    if v["penetration"] is not None:
        inches = v["penetration"] / 25.4
        if gates:
            ultimate = (root * math.log10(10.0 / inches) - 100.0) * _KIP
            if ultimate <= 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the Gates formula gives no capacity for this hammer and penetration.",
                    hint="The pile still goes in too easily. Check the energy in kJ and the penetration in mm per blow.",
                )
            allowed = ultimate / safety
            result = {"ultimate_capacity": ultimate}
            if ultimate > 600.0 * _KIP:
                ctx.warn(
                    "large_capacity", "The formula is usually kept to ultimate capacities below 2670 kN (600 kips)."
                )
        else:
            allowed = 2.0 * energy / 1000.0 / (inches + extra) * _KIP
        result = {"allowable_load": allowed, **result, "blows_per_foot": 12.0 / inches}
        if v["load"] is not None:
            result["utilization"] = use = 100.0 * v["load"] / allowed
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
        if 12.0 / inches > 144.0:
            ctx.warn("hard_driving", "More than 144 blows per 0.3 m: a larger hammer is better than longer driving.")
    if v["wanted_capacity"] is not None:
        wanted = v["wanted_capacity"] / _KIP
        if gates:
            needed = 10.0 / 10.0 ** ((wanted * safety + 100.0) / root)
        else:
            needed = 2.0 * energy / 1000.0 / wanted - extra
            if needed <= 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: this hammer cannot reach the wanted capacity.",
                    hint="Take a hammer with more energy.",
                )
        result |= {"needed_penetration": 25.4 * needed, "needed_blows": 12.0 / needed}
    if not gates:
        ctx.warn(
            "poor_formula",
            "The real safety factor of the Engineering News formula may lie between 2/3 and 20. FHWA prefers the Gates formula.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pile capacity from driving, Gates and Engineering News formulas (FHWA)",
        version="1.0.0",
        summary="Capacity of a driven pile from the hammer energy and the penetration per blow, by the FHWA modified Gates formula or the Engineering News formula, and the penetration that a wanted capacity needs.",
        keywords=(
            "blows per foot needed for a pile load",
            "how many blows per foot",
            "桩打到每英尺多少锤",
            "打桩多少锤可以停",
            "Gates formula",
            "ENR formula",
            "Engineering News",
            "dynamic formula",
            "pile driving formula",
            "blow count",
            "set per blow",
            "hammer energy",
            "动力打桩公式",
            "Gates 公式",
            "贯入度",
            "锤击数",
            "打桩能量",
            "工程新闻公式",
        ),
        inputs=(
            Param(
                "formula",
                "modified Gates formula, or the old Engineering News formula.",
                kind="choice",
                choices=("gates", "engineering_news"),
                default="gates",
                default_reason="the more reliable one of the two, as the manual says",
            ),
            positive("hammer_energy", "Rated energy of the hammer at the stroke that was observed.", "kJ", "E_r"),
            positive("penetration", "Penetration per blow at the end of driving.", "mm", "s", False),
            positive(
                "wanted_capacity",
                "Allowable load that the pile shall reach, for the penetration it needs.",
                "kN",
                "P_w",
                False,
            ),
            Param(
                "hammer",
                "Engineering News: drop hammer, or single acting steam or air hammer.",
                kind="choice",
                choices=("drop", "single_acting"),
                default="drop",
                default_reason="it gives the lower load",
            ),
            positive(
                "safety_factor",
                "Gates: safety factor on the ultimate capacity.",
                "1",
                "F_S",
                default=3.5,
                default_reason="FHWA value for the Gates formula",
            ),
            LOAD,
        ),
        outputs=(
            Output("allowable_load", "Allowable load on the pile.", "kN", "P_a"),
            Output("utilization", "Load over the allowable load.", "percent", "η"),
            Output("ultimate_capacity", "Gates: ultimate capacity.", "kN", "R_u"),
            Output("blows_per_foot", "Blows per 0.3 m (1 ft).", "1", "N_b"),
            Output("needed_penetration", "Largest penetration per blow for the wanted load.", "mm", "s_w"),
            Output("needed_blows", "Blows per 0.3 m (1 ft) for the wanted load.", "1", "N_w"),
        ),
        formulas=(
            "Gates: R_u = 1.75·√E_r·log₁₀(10·25.4 mm/s) − 100 (kip, ft·lb)",
            "P_a = R_u/F_S",
            "Engineering News: P_a = 2·E_r/(s + k) (kip, ft·kip, in)",
            "N_b = 304.8 mm/s",
            "η = N/P_a",
            "Gates: s_w = 254 mm/10^x, x = (F_S·P_w + 100)/(1.75·√E_r)",
        ),
        assumptions=(
            "The constants belong to US units. Inputs and results are converted.",
            "k is 1.0 in for a drop hammer and 0.1 in for a single acting hammer. The Engineering News formula has a safety factor of 6 built in.",
        ),
        limitations=(
            SCOPE,
            "Dynamic formulas do not know the pile length, the cushion or the change of the soil with time. The manual prefers a wave equation analysis and dynamic or static tests.",
            "The Gates formula is not meant for ultimate capacities above about 600 kip.",
        ),
        sources=(fhwa_soils("9.9.4, equations 9-22 to 9-26", "Engineering News formula and modified Gates formula."),),
        related=(
            "mechanical/C-6402",
            "mechanical/C-6210",
            "mechanical/C-6202",
            "mechanical/C-6903",
        ),
        formula=_formula,
    )
)
