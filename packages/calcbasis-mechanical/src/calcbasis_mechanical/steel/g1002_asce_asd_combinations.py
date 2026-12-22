"""mechanical/G-1002 — nominal load combinations for allowable stress design, ASCE 7-02 section 2.4."""

from __future__ import annotations

from calcbasis import Calculation, register

from ..loads._asce7_02 import asce7_02
from ._asce7_combinations import ASSUMPTIONS, DEAD, OTHERS, extremes, outputs

CALC_ID = "mechanical/G-1002"


def _combinations(t, v):
    """(code, factor on D, effect of the other loads) by 2.4.1, and 2.4.2 and 2.4.3 when flood or ice is given."""
    roof = max(t["Lr"], t["S"], t["R"])
    base = t["H"] + t["F"]
    side = max(t["W"], 0.7 * t["E"])
    gravity = 0.75 * t["L"] + 0.75 * roof
    out = [
        (1, 1.0, t["F"]),
        (2, 1.0, base + t["L"] + t["T"]),
        (3, 1.0, base + roof),
        (4, 1.0, base + gravity + 0.75 * t["T"]),
        (5, 1.0, base + side),
        (6, 1.0, base + 0.75 * side + gravity),
        (7, 0.6, t["W"] + t["H"]),
        (8, 0.6, 0.7 * t["E"] + t["H"]),
    ]
    if v["flood_effect"] is not None:
        flood = (1.5 if v["flood_zone"] == "v_or_coastal_a" else 0.75) * t["Fa"]
        out += [
            (15, 1.0, base + t["W"] + flood),
            (16, 1.0, base + 0.75 * t["W"] + gravity + flood),
            (17, 0.6, t["W"] + t["H"] + flood),
        ]
    if v["ice_effect"] is not None or v["wind_on_ice_effect"] is not None:
        ice = 0.7 * t["Di"] + 0.7 * t["Wi"]
        out += [
            (22, 1.0, base + t["L"] + t["T"] + 0.7 * t["Di"]),
            (23, 1.0, base + ice + t["S"]),
            (27, 0.6, ice + t["H"]),
        ]
    return out


def _formula(v, ctx):
    return extremes(v, ctx, CALC_ID, _combinations)


register(
    Calculation(
        id=CALC_ID,
        name="ASD load combinations (ASCE 7-02)",
        version="1.0.0",
        summary=(
            "Largest and smallest effect on a member and the governing combination, from the eight allowable stress design "
            "combinations of ASCE 7-02 section 2.4, with the factor 0.75 on simultaneous variable loads, and those with "
            "flood or ice. Effects of one kind in any consistent unit."
        ),
        keywords=(
            "ASD load combinations",
            "allowable stress design combinations",
            "D + 0.75L + 0.75S",
            "0.6D + W uplift",
            "0.7E ASD",
            "ASCE 7-02 2.4.1",
            "美标 荷载组合 ASD",
            "容许应力法 荷载组合",
            "0.75 组合系数",
        ),
        inputs=(DEAD, *OTHERS),
        outputs=outputs("effect"),
        formulas=(
            "1: D + F",
            "2: D + H + F + L + T",
            "3: D + H + F + (L_r or S or R)",
            "4: D + H + F + 0.75(L + T) + 0.75(L_r or S or R)",
            "5: D + H + F + (W or 0.7E)",
            "6: D + H + F + 0.75(W or 0.7E) + 0.75L + 0.75(L_r or S or R)",
            "7: 0.6D + W + H",
            "8: 0.6D + 0.7E + H",
        ),
        assumptions=ASSUMPTIONS,
        limitations=(
            "The factors belong to the 2002 edition and to loads of that edition; do not mix them with wind loads of an "
            "edition that has other wind speed maps.",
            "Do not raise the allowable stress on top of these combinations unless the effect of load duration justifies it.",
            "Earthquake combinations with the overstrength factor and extraordinary events are not covered.",
        ),
        sources=(
            asce7_02(
                "2.2, 2.4.1 combinations 1 to 8, 2.4.2, 2.4.3",
                "With flood, 1.5F_a in V and coastal A zones or 0.75F_a in other A zones is added to combinations 5, 6 and 7 "
                "without earthquake. With ice, 0.7D_i is added to combination 2, 0.7D_i + 0.7W_i + S replaces the roof loads "
                "of combination 3 and 0.7D_i + 0.7W_i replaces W in combination 7.",
            ),
        ),
        related=("mechanical/G-1001", "mechanical/G-1006", "mechanical/G-1004"),
        formula=_formula,
    )
)
