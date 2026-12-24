"""mechanical/C-6106 — Capacity of a bored pile grouted after casting (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb55003, jgj94, positive
from ._piles import SAFETY, SCOPE, SOIL_VALUES, TESTS, layers

CALC_ID = "mechanical/C-6106"

_SIDE = (1.2, 1.3), (1.4, 1.8), (1.6, 2.0), (1.7, 2.1), (2.0, 2.5), (2.4, 3.0), (1.4, 1.8)
_TIP = None, (2.2, 2.5), (2.4, 2.8), (2.6, 3.0), (3.0, 3.5), (3.2, 4.0), (2.0, 2.4)


def _formula(v, ctx):
    d, place, rows = v["pile_diameter"], v["range_place"], v["layers"]
    length = sum(r["thickness"] for r in rows)
    wet = v["drilling"] == "wet"
    up, down = (12.0, 0.0) if wet else (6.0, 6.0)
    zones = [(length - up, length)]
    for r in v["shaft_grouting"] or ():
        if r["depth"] >= length:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: shaft grouting at {r['depth']:g} m lies below the pile of {length:g} m.",
                hint="Measure the depth from the pile head.",
            )
        zones.append((r["depth"] - up, r["depth"] + down))
    zones.sort()
    better = plain = improved = z = old = 0.0
    for r in rows:
        end = z + r["thickness"]
        inside, reached = 0.0, z
        for a, b in zones:
            low, high = max(a, reached), min(b, end)
            if high > low:
                inside += high - low
                reached = high
        soil = int(r["soil"]) - 1
        size = 1.0 if d <= 0.8 else (0.8 / d) ** (0.2 if soil < 2 else 1.0 / 3.0)
        low, high = _SIDE[soil]
        unit = math.pi * d * r["side_resistance"] * size
        better += unit * inside * (low + (high - low) * place)
        plain += unit * (r["thickness"] - inside)
        old += unit * r["thickness"]
        improved += inside
        z = end
    kind = int(rows[-1]["soil"]) - 1
    if _TIP[kind] is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pile ends in mud. The code gives no factor for a grouted tip there.",
            hint="Take the pile down to a bearing layer.",
        )
    low, high = _TIP[kind]
    factor = (low + (high - low) * place) * (1.0 if wet else 0.8 if 2 <= kind <= 5 else 0.6)
    size = 1.0 if d <= 0.8 else (0.8 / d) ** (0.25 if kind < 2 else 1.0 / 3.0)
    raw = size * v["tip_resistance"] * math.pi * d**2 / 4.0
    tip = factor * raw
    total = better + plain + tip
    result = {
        "capacity": total / v["safety_factor"],
        "ultimate_capacity": total,
        "grouted_side": better,
        "plain_side": plain,
        "tip_part": tip,
        "tip_factor": factor,
        "grouted_length": improved,
        "pile_length": length,
        "gain": 100.0 * (total / (old + raw) - 1.0),
    }
    if v["load"] is not None:
        result["utilization"] = use = 100.0 * v["load"] * v["safety_factor"] / total
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Capacity of a bored pile grouted after casting (JGJ 94)",
        version="1.0.0",
        summary="Capacity of a bored pile with grouting at the tip, and along the shaft if wanted, from the soil resistances and the gain factors of JGJ 94-2008, 5.3.10.",
        keywords=(
            "post grouting",
            "base grouting",
            "shaft grouting",
            "grouted pile",
            "tip grouting",
            "bored pile capacity",
            "后注浆",
            "后压浆",
            "桩端注浆",
            "桩侧注浆",
            "后注浆增强系数",
            "灌注桩承载力",
            "JGJ 94",
        ),
        inputs=(
            positive("pile_diameter", "Diameter of the pile.", "m", "d"),
            Param(
                "drilling",
                "wet: drilled with slurry. dry: drilled or dug above the ground water without slurry.",
                kind="choice",
                choices=("wet", "dry"),
            ),
            layers(
                "Ultimate side resistance without grouting.",
                Param(
                    "soil",
                    "Kind of soil: 1 mud, 2 clay or silt, 3 silty or fine sand, 4 medium sand, 5 coarse or gravelly sand, 6 gravel or cobbles, 7 fully or strongly weathered rock.",
                    symbol="S_i",
                    whole=True,
                    hard_min=1.0,
                    hard_max=7.0,
                ),
            ),
            positive(
                "tip_resistance",
                "Ultimate tip resistance without grouting, in the last layer of the table.",
                "kPa",
                "q_pk",
            ),
            Param(
                "shaft_grouting",
                "Grouting sections on the shaft, besides the one at the tip.",
                kind="table",
                min_rows=1,
                max_rows=20,
                required=False,
                fields=(
                    Param("depth", "Depth of the section below the pile head.", unit="m", symbol="z_g", hard_min=0.0),
                ),
            ),
            Param(
                "range_place",
                "Place in the range that the table gives: 0 is the low end, 1 the high end.",
                unit="1",
                symbol="p_r",
                default=0.0,
                default_reason="the low end is on the safe side",
                hard_min=0.0,
                hard_max=1.0,
            ),
            SAFETY,
            positive("load", "Characteristic load on the pile, for a check.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity.", "kN", "R_a"),
            Output("ultimate_capacity", "Ultimate capacity.", "kN", "Q_uk"),
            Output("utilization", "Load over the characteristic capacity.", "percent", "η"),
            Output("grouted_side", "Side resistance of the part that the grout improves.", "kN", "Q_gsk"),
            Output("plain_side", "Side resistance of the rest of the shaft.", "kN", "Q_sk"),
            Output("tip_part", "Resistance of the grouted tip.", "kN", "Q_gpk"),
            Output("tip_factor", "Gain factor of the tip that was used.", "1", "β_p"),
            Output("grouted_length", "Length of the shaft that the grout improves.", "m", "l_g"),
            Output("pile_length", "Length of the pile.", "m", "l"),
            Output("gain", "Gain in ultimate capacity over the same pile without grouting.", "percent", "g_Q"),
        ),
        formulas=(
            "R_a = Q_uk/K, Q_uk = Q_sk + Q_gsk + Q_gpk",
            "Q_sk = π·d·Σ ψ_si·q_si·l_j, outside the improved length",
            "Q_gsk = π·d·Σ β_si·ψ_si·q_si·l_gi, inside it",
            "Q_gpk = β_p·ψ_p·q_pk·π·d²/4",
            "d > 0.8 m, clay and silt: ψ_s = (0.8/d)^(1/5), ψ_p = (0.8/d)^(1/4)",
            "d > 0.8 m, sand, gravel, rock: ψ_s = ψ_p = (0.8/d)^(1/3)",
            "wet: 12 m above the tip and above each section",
            "dry: 6 m above the tip, 6 m up and down at each section",
        ),
        assumptions=(
            "The factors β_si and β_p lie in the ranges of Table 5.3.10. Overlapping improved lengths count once.",
            "In dry holes β_p falls by 0.6 with clay or silt at the tip and by 0.8 with sand or gravel. For weathered rock the code names no value; 0.6 is used.",
        ),
        limitations=(
            SCOPE,
            SOIL_VALUES,
            TESTS,
            "The grouting must follow 6.7 of the code (amount, pressure, time after casting).",
            "The strength of the pile body often decides for grouted piles, see mechanical/C-6801.",
        ),
        sources=(
            jgj94("5.3.10, Table 5.3.10, Table 5.3.6-2", "Formula, improved lengths, gain factors and size factors."),
            gb55003("5.2.4, 5.2.5", "Characteristic capacity; load tests."),
        ),
        related=(
            "mechanical/C-6101",
            "mechanical/C-6103",
            "mechanical/C-6801",
            "mechanical/C-6002",
        ),
        formula=_formula,
    )
)
