"""mechanical/G-1001 — factored load combinations for strength design, ASCE 7-02 section 2.3."""

from __future__ import annotations

from calcbasis import Calculation, Param, register

from ..loads._asce7_02 import asce7_02
from ._asce7_combinations import ASSUMPTIONS, DEAD, OTHERS, extremes, outputs

CALC_ID = "mechanical/G-1001"


def _combinations(t, v):
    """(code, factor on D, effect of the other loads) by 2.3.2, and 2.3.3 and 2.3.4 when flood or ice is given."""
    live = t["L"] * (0.5 if v["companion_live_factor"] == "half" else 1.0)
    roof = max(t["Lr"], t["S"], t["R"])
    second = 1.2 * (t["F"] + t["T"]) + 1.6 * (t["L"] + t["H"])
    out = [
        (1, 1.4, 1.4 * t["F"]),
        (2, 1.2, second + 0.5 * roof),
        (3, 1.2, 1.6 * roof + max(live, 0.8 * t["W"])),
        (4, 1.2, 1.6 * t["W"] + live + 0.5 * roof),
        (5, 1.2, t["E"] + live + 0.2 * t["S"]),
        (6, 0.9, 1.6 * t["W"] + 1.6 * t["H"]),
        (7, 0.9, t["E"] + 1.6 * t["H"]),
    ]
    if v["flood_effect"] is not None:
        coastal = v["flood_zone"] == "v_or_coastal_a"
        flood = 1.6 * t["W"] + 2.0 * t["Fa"] if coastal else 0.8 * t["W"] + t["Fa"]
        out += [(14, 1.2, flood + live + 0.5 * roof), (16, 0.9, flood + 1.6 * t["H"])]
    if v["ice_effect"] is not None or v["wind_on_ice_effect"] is not None:
        ice = t["Di"] + t["Wi"]
        out += [
            (22, 1.2, second + 0.2 * t["Di"] + 0.5 * t["S"]),
            (24, 1.2, ice + live + 0.5 * t["S"]),
            (26, 0.9, ice + 1.6 * t["H"]),
        ]
    return out


def _formula(v, ctx):
    return extremes(v, ctx, CALC_ID, _combinations)


register(
    Calculation(
        id=CALC_ID,
        name="LRFD load combinations (ASCE 7-02)",
        version="1.0.0",
        summary=(
            "Largest and smallest factored effect on a member and the governing combination, from the seven strength design "
            "combinations of ASCE 7-02 section 2.3 and those with flood or ice. Effects of one kind in any consistent unit."
        ),
        keywords=(
            "LRFD load combinations",
            "ASCE 7 strength design combinations",
            "1.2D + 1.6L",
            "0.9D + 1.6W uplift",
            "factored load governing combination",
            "ASCE 7-02 2.3.2",
            "美标 荷载组合 LRFD",
            "ASCE 7 基本组合",
            "控制组合 1.2D+1.6L",
        ),
        inputs=(
            DEAD,
            *OTHERS,
            Param(
                "companion_live_factor",
                "Factor on the live load in combinations 3 to 5: full is 1.0. Half (0.5) is allowed for a live load up to "
                "100 psf (4.79 kN/m²), but not in garages or places of public assembly.",
                kind="choice",
                choices=("full", "half"),
                default="full",
                default_reason="The larger factor.",
            ),
        ),
        outputs=outputs("factored effect"),
        formulas=(
            "1: 1.4(D + F)",
            "2: 1.2(D + F + T) + 1.6(L + H) + 0.5(L_r or S or R)",
            "3: 1.2D + 1.6(L_r or S or R) + (L or 0.8W)",
            "4: 1.2D + 1.6W + L + 0.5(L_r or S or R)",
            "5: 1.2D + 1.0E + L + 0.2S",
            "6: 0.9D + 1.6W + 1.6H",
            "7: 0.9D + 1.0E + 1.6H",
        ),
        assumptions=ASSUMPTIONS,
        limitations=(
            "The factors belong to the 2002 edition and to loads of that edition; do not mix them with wind loads of an "
            "edition that has other wind speed maps.",
            "Earthquake combinations with the overstrength factor and extraordinary events are not covered.",
            "Earth pressure that resists other loads belongs in the resistance, not here.",
        ),
        sources=(
            asce7_02(
                "2.2, 2.3.2 combinations 1 to 7 with exceptions 1 and 2, 2.3.3, 2.3.4",
                "With flood, 1.6W becomes 1.6W + 2.0F_a in V and coastal A zones and 0.8W + 1.0F_a in other A zones "
                "(combinations 4 and 6). With ice, 0.2D_i + 0.5S, D_i + W_i + 0.5S and D_i + W_i replace the terms of "
                "combinations 2, 4 and 6.",
            ),
        ),
        related=("mechanical/G-1002", "mechanical/G-1006", "mechanical/G-1003"),
        formula=_formula,
    )
)
