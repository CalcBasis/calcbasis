"""mechanical/C-6305 — Continuous flight auger pile capacity (FHWA GEC 8)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec8, not_negative, positive, zero
from ._ground import _between as between
from ._piles import FACTOR, FS, LOAD, UNIT_WEIGHT, usable

CALC_ID = "mechanical/C-6305"

_AIR = 101.325  # kPa
_FOOT = 0.3048
_TSF = 95.76051796  # kPa
SCOPE = "Follows a manual of the FHWA. The AASHTO specifications decide for a bridge in the United States."


def _formula(v, ctx):
    size, lost, scour = v["pile_diameter"], v["head_depth"], v["scour_depth"]
    rows = v["layers"]
    for i, r in enumerate(rows, 1):
        if (r["undrained_strength"] > 0.0) == (r["blow_count"] > 0.0):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: layer {i} needs either undrained_strength (clay) or blow_count (sand).",
                hint="Set the other one to zero.",
            )
        if r["undrained_strength"] > 250.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: layer {i} is stronger than 250 kPa and counts as intermediate geomaterial.",
                hint="GEC 8, 5.3.3, treats soft rock and very hard clay.",
            )
    depth = sum(r["thickness"] for r in rows)
    first = max(lost, scour)
    if depth <= first:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pile ends above the depth that does not count.",
            hint="The layers run from the ground surface down to the tip.",
        )
    most = max(r["undrained_strength"] for r in rows)
    alpha = between(most / _AIR, (1.5, 2.5), (0.55, 0.45))
    top = stress = side = 0.0
    lowest, highest = math.inf, 0.0
    for r in rows:
        bottom, clay = top + r["thickness"], r["undrained_strength"] > 0.0
        start = max(top, first, 1.5, v["seasonal_depth"]) if clay else max(top, first)
        end = min(bottom, depth - size) if clay else bottom
        begin = max(top, scour)
        if end > start:
            if clay:
                unit = alpha * r["undrained_strength"]
            else:
                middle = (start + end) / 2.0
                factor = 1.5 - 0.135 * math.sqrt((middle - scour) / _FOOT)
                factor = min(max(factor * min(r["blow_count"] / 15.0, 1.0), 0.25), 1.2)
                lowest, highest = min(lowest, factor), max(highest, factor)
                unit = min(factor * (stress + r["unit_weight"] * (middle - begin)), 200.0)
            side += math.pi * size * (end - start) * unit
        stress += r["unit_weight"] * max(bottom - begin, 0.0)
        top = bottom
    if (v["toe_strength"] is None) == (v["toe_blow_count"] is None):
        raise CalcError(
            "invalid_value" if v["toe_strength"] is not None else "missing_input",
            f"{CALC_ID}: give toe_strength or toe_blow_count, one of the two.",
            hint="toe_strength for clay below the tip, toe_blow_count for sand. Zero leaves the tip out.",
        )
    if v["toe_strength"] is not None:
        su = v["toe_strength"]
        if su > 250.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the ground below the tip is stronger than 250 kPa.",
                hint="GEC 8, 5.3.3, treats soft rock and very hard clay.",
            )
        bearing = 9.0 if su > 200.0 else between(su, (25.0, 50.0, 100.0, 200.0), (6.5, 8.0, 8.7, 8.9))
        if depth - scour < 3.0 * size:
            bearing *= 2.0 / 3.0 * (1.0 + (depth - scour) / (6.0 * size))
        unit = bearing * su
    else:
        unit = 0.6 * _TSF * min(v["toe_blow_count"], 75.0)
    tip = unit * math.pi * size**2 / 4.0
    total = side + tip
    if total <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: no layer and no tip counts.", hint="Check the depths that do not count."
        )
    return {
        "nominal_resistance": total,
        **usable(v, total, ctx, CALC_ID),
        "side_resistance": side,
        "tip_resistance": tip,
        "unit_tip": unit,
        "length": depth - lost,
        **({"adhesion_factor": alpha} if most > 0.0 else {}),
        **({"lowest_beta": lowest, "highest_beta": highest} if highest > 0.0 else {}),
        **({"tip_factor": bearing} if v["toe_strength"] else {}),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Continuous flight auger pile capacity (FHWA GEC 8)",
        version="1.0.0",
        summary="Side and tip resistance of a continuous flight auger (CFA) pile in clay, sand or layers of both, by the methods that FHWA GEC 8 recommends.",
        keywords=(
            "CFA pile",
            "auger cast pile",
            "continuous flight auger",
            "augered cast in place",
            "ACIP",
            "pile capacity",
            "alpha method",
            "beta method",
            "螺旋钻孔灌注桩",
            "长螺旋",
            "CFA 桩",
            "桩承载力",
            "美国桩基",
        ),
        inputs=(
            positive("pile_diameter", "Diameter of the auger.", "m", "D"),
            not_negative("head_depth", "Depth of the pile head below the ground surface.", "m", "z_h"),
            zero("scour_depth", "Depth of soil that a flood or a dig may take away.", "m", "z_s", "no scour"),
            zero(
                "seasonal_depth",
                "Depth to which clay swells and shrinks over the year. In clay the top 1.5 m never counts.",
                "m",
                "z_w",
                "1.5 m then governs",
            ),
            Param(
                "layers",
                "Soil layers from the ground surface down to the tip. Start a new layer at the water table, and split thick sand layers.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    positive("thickness", "Thickness of the layer.", "m", "l_i"),
                    not_negative("undrained_strength", "Clay: mean undrained shear strength. Sand: 0.", "kPa", "s_ui"),
                    not_negative("blow_count", "Sand: mean blow count for 60 % energy. Clay: 0.", "1", "N_i"),
                    UNIT_WEIGHT,
                ),
            ),
            not_negative(
                "toe_strength",
                "Clay below the tip: mean undrained strength over two diameters below it.",
                "kPa",
                "s_ut",
                False,
            ),
            not_negative(
                "toe_blow_count", "Sand below the tip: mean blow count for 60 % energy near the tip.", "1", "N_t", False
            ),
            FACTOR,
            FS,
            LOAD,
        ),
        outputs=(
            Output("nominal_resistance", "Nominal resistance of the pile.", "kN", "R_n"),
            Output(
                "usable_resistance",
                "Resistance that may be used, with the resistance factor or the safety factor.",
                "kN",
                "R_a",
            ),
            Output("utilization", "Load over the usable resistance.", "percent", "η"),
            Output("side_resistance", "Side resistance.", "kN", "R_s"),
            Output("tip_resistance", "Tip resistance.", "kN", "R_b"),
            Output("unit_tip", "Unit tip resistance.", "kPa", "q_p"),
            Output("length", "Length of the pile.", "m", "L"),
            Output("adhesion_factor", "Factor on the strength of clay.", "1", "α"),
            Output("lowest_beta", "Smallest factor on the stress in sand.", "1", "β_min"),
            Output("highest_beta", "Largest factor on the stress in sand.", "1", "β_max"),
            Output("tip_factor", "Bearing factor of the tip in clay.", "1", "N_c"),
        ),
        formulas=(
            "R_n = π·D·Σ f_i·l_i + q_p·π·D²/4",
            "clay: f_i = α·s_ui, α = 0.55 to s_u/p_a = 1.5, then down to 0.45 at 2.5",
            "sand: f_i = β·σ_v ≤ 200 kPa",
            "β = 1.5 − 0.135·√Z (Z in ft), 0.25 ≤ β ≤ 1.2; N below 15: β·N/15",
            "clay: q_p = N_c·s_ut; L below 3·D: times 2/3·(1 + L/(6·D))",
            "sand: q_p = 0.6 tsf·N_t, N_t ≤ 75",
            "R_a = φ·R_n or R_n/F_S",
            "η = N/R_a",
        ),
        assumptions=(
            "α follows from the strongest clay layer and counts for all of them, on the safe side.",
            "β and the stress of a sand layer are taken at the middle of its part that counts.",
            "The lowest diameter of the pile gives no side resistance in clay.",
            "Scour takes the soil away over a wide area, so stresses and depths start at the scoured ground.",
        ),
        limitations=(
            SCOPE,
            "For clay up to an undrained strength of 250 kPa and for sand. Not for drilled displacement piles, soft rock or very shelly sand.",
            "Sand needs good control of the auger. Drilling too slowly loosens the ground and lowers the side resistance.",
            "Groups, settlement and the strength of the pile itself need their own checks.",
        ),
        sources=(
            gec8("5.3.1.1, 5.3.2.1, Table 5.1, examples 5.8.1 and 5.8.2", "Side and tip resistance in clay and sand."),
        ),
        related=(
            "mechanical/C-6301",
            "mechanical/C-6302",
            "mechanical/C-6202",
            "mechanical/C-6207",
        ),
        formula=_formula,
    )
)
