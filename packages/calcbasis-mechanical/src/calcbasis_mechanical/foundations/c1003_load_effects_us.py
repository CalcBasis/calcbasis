"""mechanical/C-1003 — Load combinations for the design of a footing (ACI 318-95, ASCE 7-02)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..loads._asce7_02 import asce7_02
from ._codes import SCOPE_CODES as SCOPE
from ._codes import aci318
from ._gb import positive

CALC_ID = "mechanical/C-1003"

_RULES = {
    # factors on dead, live, roof, wind and earthquake: first for the size of the base, then for the strength
    "aci318_95": (
        ((1, 0, 0, 0, 0), (1, 1, 1, 0, 0), (1, 1, 1, 1, 0), (1, 0, 0, 1, 0), (1, 1, 1, 0, 1), (1, 0, 0, 0, 1)),
        (
            (1.4, 1.7, 1.7, 0, 0),
            (1.05, 1.275, 1.275, 1.275, 0),
            (1.05, 0, 0, 1.275, 0),
            (0.9, 0, 0, 1.3, 0),
            (1.05, 1.275, 1.275, 0, 1.4025),
            (1.05, 0, 0, 0, 1.4025),
            (0.9, 0, 0, 0, 1.43),
        ),
    ),
    "asce7_02": (
        (
            (1, 0, 0, 0, 0),
            (1, 1, 0, 0, 0),
            (1, 0, 1, 0, 0),
            (1, 0.75, 0.75, 0, 0),
            (1, 0, 0, 1, 0),
            (1, 0, 0, 0, 0.7),
            (1, 0.75, 0.75, 0.75, 0),
            (1, 0.75, 0.75, 0, 0.525),
            (0.6, 0, 0, 1, 0),
            (0.6, 0, 0, 0, 0.7),
        ),
        (
            (1.4, 0, 0, 0, 0),
            (1.2, 1.6, 0.5, 0, 0),
            (1.2, 1.0, 1.6, 0, 0),
            (1.2, 0, 1.6, 0.8, 0),
            (1.2, 1.0, 0.5, 1.6, 0),
            (1.2, 1.0, 0.2, 0, 1.0),
            (0.9, 0, 0, 1.6, 0),
            (0.9, 0, 0, 0, 1.0),
        ),
    ),
}
_NAMES = ("dead", "live", "roof", "wind", "earthquake")


def _cases(rows, loads, moments):
    """(load, moment, number) of all combinations. Wind and earthquake act in both directions."""
    out = []
    for number, row in enumerate(rows, 1):
        side = bool(row[3] or row[4])
        if side and not any(f and (n or m) for f, n, m in zip(row[3:], loads[3:], moments[3:], strict=True)):
            continue
        for sign in (1.0, -1.0) if side else (1.0,):
            factors = [f * (sign if i > 2 else 1.0) for i, f in enumerate(row)]
            out.append(
                (
                    sum(f * n for f, n in zip(factors, loads, strict=True)),
                    sum(f * m for f, m in zip(factors, moments, strict=True)),
                    number,
                )
            )
    return out


def _pick(cases):
    """The case with the largest load, and the one whose resultant lies farthest from the centre."""
    first = max(cases, key=lambda c: (round(c[0], 9), abs(c[1])))
    lowest = min(cases, key=lambda c: c[0])
    if lowest[0] <= 0.0:
        return first, lowest
    return first, max(cases, key=lambda c: (round(abs(c[1]) / c[0], 12), -c[0]))


def _formula(v, ctx):
    loads = [v[f"{n}_load"] for n in _NAMES]
    moments = [v[f"{n}_moment"] for n in _NAMES]
    size, strength = (_pick(_cases(rows, loads, moments)) for rows in _RULES[v["rules"]])
    result = {}
    for prefix, (most, tilt) in (("service", size), ("factored", strength)):
        result |= {
            f"{prefix}_load": most[0],
            f"{prefix}_moment": most[1] + 0.0,
            f"{prefix}_case": float(most[2]),
            f"{prefix}_tilt_load": tilt[0],
            f"{prefix}_tilt_moment": tilt[1] + 0.0,
            f"{prefix}_tilt_case": float(tilt[2]),
        }
    if size[1][0] > 0.0:
        result["service_eccentricity"] = abs(size[1][1]) / size[1][0]
    if min(size[1][0], strength[1][0]) <= 0.0:
        ctx.warn(
            "uplift",
            "In at least one combination the footing is pulled up. The second case then shows the combination with the least load.",
        )
    result["load_ratio"] = strength[0][0] / size[0][0]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Load combinations for the design of a footing (ACI 318-95, ASCE 7-02)",
        version="1.0.0",
        summary="Service loads to size the base of a footing and factored loads to design its concrete, from dead, live, roof, wind and earthquake effects, to ACI 318-95 or ASCE 7-02.",
        keywords=(
            "load combination",
            "service load",
            "factored load",
            "footing size",
            "soil pressure loads",
            "ACI 318",
            "ASCE 7",
            "allowable stress design",
            "LRFD",
            "美标荷载组合",
            "使用荷载",
            "乘系数荷载",
            "美标基础",
        ),
        inputs=(
            Param(
                "rules",
                "aci318_95: factors of ACI 318-95, 9.2, and plain service loads. asce7_02: ASCE 7-02, 2.3.2 for strength and 2.4.1 for the size.",
                kind="choice",
                choices=("aci318_95", "asce7_02"),
            ),
            positive("dead_load", "Dead load on the footing.", "kN", "N_D"),
            Param(
                "dead_moment",
                "Moment at the base from dead load.",
                unit="kN*m",
                symbol="M_D",
                default=0.0,
                default_reason="the dead load acts through the centre",
            ),
            Param(
                "live_load",
                "Live load of the floors.",
                unit="kN",
                symbol="N_L",
                default=0.0,
                default_reason="no such load",
                hard_min=0.0,
            ),
            Param(
                "live_moment",
                "Moment at the base from it.",
                unit="kN*m",
                symbol="M_L",
                default=0.0,
                default_reason="no such moment",
            ),
            Param(
                "roof_load",
                "Largest of roof live load, snow and rain.",
                unit="kN",
                symbol="N_S",
                default=0.0,
                default_reason="no such load",
                hard_min=0.0,
            ),
            Param(
                "roof_moment",
                "Moment at the base from it.",
                unit="kN*m",
                symbol="M_S",
                default=0.0,
                default_reason="no such moment",
            ),
            Param(
                "wind_load",
                "Load from wind, with the sign that goes with the moment.",
                unit="kN",
                symbol="N_W",
                default=0.0,
                default_reason="no such load",
            ),
            Param(
                "wind_moment",
                "Moment at the base from it.",
                unit="kN*m",
                symbol="M_W",
                default=0.0,
                default_reason="no such moment",
            ),
            Param(
                "earthquake_load",
                "Load from earthquake: at service level for aci318_95, at strength level for asce7_02.",
                unit="kN",
                symbol="N_E",
                default=0.0,
                default_reason="no such load",
            ),
            Param(
                "earthquake_moment",
                "Moment at the base from it.",
                unit="kN*m",
                symbol="M_E",
                default=0.0,
                default_reason="no such moment",
            ),
        ),
        outputs=(
            Output("service_load", "Largest load for the size of the base.", "kN", "N_s"),
            Output("service_moment", "Moment with it.", "kN*m", "M_s"),
            Output("service_case", "Number of this combination.", "1", "n_s"),
            Output("service_tilt_load", "Load in the service combination with the largest eccentricity.", "kN", "N_s2"),
            Output("service_tilt_moment", "Moment with it.", "kN*m", "M_s2"),
            Output("service_tilt_case", "Number of this combination.", "1", "n_s2"),
            Output(
                "service_eccentricity",
                "Largest eccentricity of the service loads, without the weight of the footing.",
                "m",
                "e_s",
            ),
            Output("factored_load", "Largest load for the strength of the footing.", "kN", "N_u"),
            Output("factored_moment", "Moment with it.", "kN*m", "M_u"),
            Output("factored_case", "Number of this combination.", "1", "n_u"),
            Output(
                "factored_tilt_load", "Load in the factored combination with the largest eccentricity.", "kN", "N_u2"
            ),
            Output("factored_tilt_moment", "Moment with it.", "kN*m", "M_u2"),
            Output("factored_tilt_case", "Number of this combination.", "1", "n_u2"),
            Output("load_ratio", "Largest factored load over largest service load.", "1", "k_u"),
        ),
        formulas=(
            "ACI size: 1 D; 2 D+L+S; 3 D+L+S±W; 4 D±W; 5 D+L+S±E; 6 D±E",
            "ACI strength: 1 1.4D+1.7(L+S); 2 0.75(1.4D+1.7(L+S)±1.7W)",
            "ACI strength: 3 as 2 without L, S; 4 0.9D±1.3W; 5 to 7 as 2 to 4 with 1.1E for W",
            "ASCE size: 1 D; 2 D+L; 3 D+S; 4 D+0.75(L+S); 5 D±W; 6 D±0.7E",
            "ASCE size: 7 D+0.75(L+S±W); 8 D+0.75(L+S±0.7E); 9 0.6D±W; 10 0.6D±0.7E",
            "ASCE strength: 1 1.4D; 2 1.2D+1.6L+0.5S; 3 1.2D+1.6S+L; 4 1.2D+1.6S±0.8W",
            "ASCE strength: 5 1.2D±1.6W+L+0.5S; 6 1.2D±E+L+0.2S; 7 0.9D±1.6W; 8 0.9D±E",
            "e_s = |M_s2|/N_s2, k_u = N_u/N_s",
        ),
        assumptions=(
            "Wind and earthquake can act in both directions.",
            "All moments act about the same axis of the base.",
            "With ACI 318-95 roof load and snow count as live load.",
        ),
        limitations=(
            SCOPE,
            "The factored loads of ACI 318-95 belong with its own strength reduction factors. Do not mix the two sets.",
            "The weight of the footing and the soil on it is not included; add it for the soil pressure.",
            "Earth pressure, fluids, flood, ice and temperature are left out; mechanical/G-1001 and G-1002 have them.",
            "Some building codes allow a higher soil pressure for wind and earthquake with service loads. Do not use this on top of the 0.75 of ASCE 7.",
        ),
        sources=(
            aci318("9.2, 15.2.1 and 15.2.2", "Factored loads, and unfactored loads for the size of the base."),
            asce7_02("2.3.2 and 2.4.1", "Combinations for strength design and for allowable stress design."),
        ),
        related=(
            "mechanical/C-1002",
            "mechanical/G-1001",
            "mechanical/G-1002",
            "mechanical/C-4201",
        ),
        formula=_formula,
    )
)
