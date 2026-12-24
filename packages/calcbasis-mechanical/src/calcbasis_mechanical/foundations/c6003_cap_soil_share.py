"""mechanical/C-6003 — Pile capacity with help from the soil below the cap (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj94, positive
from ._ground import _between as between
from ._piles import SCOPE, TESTS, solid

CALC_ID = "mechanical/C-6003"

_GRID = (
    ((0.06, 0.14, 0.22, 0.32), (0.08, 0.17, 0.26, 0.38)),
    ((0.08, 0.17, 0.26, 0.38), (0.10, 0.20, 0.30, 0.44)),
    ((0.10, 0.20, 0.30, 0.44), (0.12, 0.22, 0.34, 0.50)),
)
_ROW = (0.15, 0.25, 0.38, 0.50), (0.18, 0.30, 0.45, 0.60)


def _formula(v, ctx):
    size, count, width = v["pile_size"], v["pile_count"], v["cap_width"]
    _, section = solid(v["shape"], size)
    net = v["cap_area"] / count - section
    if net <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the piles fill the whole cap.",
            hint="cap_area is the whole area of the cap in m², pile_count the number of piles below it.",
        )
    spacing = (v["spacing"] if v["spacing"] is not None else math.sqrt(v["cap_area"] / count)) / size
    if spacing < 3.0 * (1.0 - 1e-6):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the piles stand {spacing:.3g} diameters apart. The table starts at 3.",
            hint="So close together the soil between the piles goes down with them. Leave out the help of the cap.",
        )
    ratio = width / v["pile_length"]
    in_row = v["layout"] == "single_row" and width >= 1.5 * size * (1.0 - 1e-9)
    if spacing > 6.0 * (1.0 + 1e-6):
        low, high = 0.5, 0.8
    else:
        rows = _ROW if in_row else _GRID[0 if ratio <= 0.4 else 1 if ratio <= 0.8 else 2]
        low, high = (between(spacing, (3.0, 4.0, 5.0, 6.0), r) for r in rows)
    soil, place = v["soil_condition"], v["range_place"]
    if soil != "normal" and place > 0.0:
        ctx.warn("low_end_used", "For this kind of pile or soil the low end of the range counts.")
    factor = low + (high - low) * (place if soil == "normal" else 0.0)
    factor *= {"soft": 0.8, "no_support": 0.0}.get(soil, 1.0)
    quake = v["seismic_factor"]
    help_ = factor * v["soil_capacity"] * net * (1.0 if quake is None else quake / 1.25)
    total = v["pile_capacity"] + help_
    result = {
        "capacity": total,
        "cap_part": help_,
        "cap_factor": factor,
        "net_area": net,
        "spacing_ratio": spacing,
        "width_ratio": ratio,
        "gain": 100.0 * help_ / v["pile_capacity"],
    }
    if v["load"] is not None:
        result["utilization"] = use = 100.0 * v["load"] / (total * (1.0 if quake is None else 1.25))
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pile capacity with help from the soil below the cap (JGJ 94)",
        version="1.0.0",
        summary="Characteristic capacity of a pile together with the soil pressure below its share of the cap, for friction piles, to JGJ 94-2008, 5.2.3 to 5.2.5.",
        keywords=(
            "承台底下的土分担荷载",
            "pile cap effect",
            "composite pile",
            "piled raft",
            "soil under the cap",
            "cap bearing",
            "复合基桩",
            "承台效应系数",
            "承台土反力",
            "桩土共同作用",
            "桩间土承载力",
            "复合桩基",
            "JGJ 94",
        ),
        inputs=(
            positive("pile_capacity", "Characteristic capacity of one pile, R_a = Q_uk/2 (C-6101).", "kN", "R_a"),
            positive(
                "soil_capacity",
                "Characteristic bearing capacity of the soil below the cap, averaged by thickness over half the cap width but no more than 5 m.",
                "kPa",
                "f_ak",
            ),
            positive(
                "cap_area",
                "Area of the cap that belongs to the piles: the whole cap below a column; for a raft see the limits.",
                "m**2",
                "A",
            ),
            Param("pile_count", "Number of piles on this area.", unit="1", symbol="n", whole=True, hard_min=1.0),
            positive("cap_width", "Width of the cap.", "m", "B_c"),
            positive("pile_length", "Length of the piles.", "m", "l"),
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter, or side of a square pile.", "m", "d"),
            positive(
                "spacing", "Distance between pile axes. Without it, the root of the area per pile.", "m", "s_a", False
            ),
            Param(
                "layout",
                "Several rows, or one row below a strip cap. Piles below the walls of a box or raft count as single_row.",
                kind="choice",
                choices=("grid", "single_row"),
                default="grid",
                default_reason="it has the smaller factors",
            ),
            Param(
                "soil_condition",
                "normal; grouted: bored piles grouted after casting; soft: soft ground, or displacement piles in saturated clay; no_support: soil that can liquefy, collapse or still settles, sensitive soft soil and new fill.",
                kind="choice",
                choices=("normal", "grouted", "soft", "no_support"),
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
            positive(
                "seismic_factor",
                "Factor ζ_a on the bearing capacity in an earthquake (C-2501). Give it only for an earthquake check.",
                "1",
                "ζ_a",
                False,
            ),
            positive("load", "Mean load on a pile, characteristic value, for a check.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity of the pile with its part of the cap.", "kN", "R"),
            Output("cap_part", "Part that the soil below the cap takes.", "kN", "R_c"),
            Output(
                "utilization", "Load over the capacity; in an earthquake over 1.25 times the capacity.", "percent", "η"
            ),
            Output("cap_factor", "Cap effect factor.", "1", "η_c"),
            Output("net_area", "Area of the cap for one pile, without the pile.", "m**2", "A_c"),
            Output("spacing_ratio", "Spacing over pile size.", "1", "s_a/d"),
            Output("width_ratio", "Width of the cap over the pile length.", "1", "B_c/l"),
            Output("gain", "Gain over the pile alone.", "percent", "g_R"),
        ),
        formulas=(
            "R = R_a + R_c",
            "R_c = η_c·f_ak·A_c; earthquake: R_c = ζ_a/1.25·η_c·f_ak·A_c",
            "A_c = A/n − A_ps",
            "s_a = √(A/n) unless given",
            "η = N_k/R; earthquake: η = N_k/(1.25·R)",
            "g_R = R_c/R_a",
        ),
        assumptions=(
            "η_c comes from Table 5.2.5: straight lines between s_a/d of 3, 4, 5 and 6, and steps at B_c/l of 0.4 and 0.8.",
            "A single row below a strip narrower than 1.5·d uses the values for several rows.",
            "On soft ground the factor is 0.8 times the low end, on soil that gives no support it is zero.",
        ),
        limitations=(
            SCOPE,
            "Only for friction piles in one of these cases (5.2.4): a stiff building of simple shape, a structure that tolerates uneven settlement, parts of a raft with softened pile support, or widely spaced piles that only reduce settlement on soft ground.",
            "For end-bearing piles, for fewer than four piles below a column, and where the soil may settle away from the cap, take the pile alone.",
            "For a piled raft the area reaches half a span around the column or wall and 2.5 times the raft thickness over the edge.",
            TESTS,
        ),
        sources=(jgj94("5.2.3 to 5.2.5, Table 5.2.5", "When the cap may count, the formulas and the factors."),),
        related=(
            "mechanical/C-6002",
            "mechanical/C-6101",
            "mechanical/C-6004",
            "mechanical/C-2501",
        ),
        formula=_formula,
    )
)
