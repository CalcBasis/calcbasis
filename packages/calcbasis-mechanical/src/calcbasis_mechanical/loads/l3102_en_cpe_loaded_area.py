"""mechanical/L-3102 — external pressure coefficient by loaded area, EN 1991-1-4 7.2.1."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._en_wind import en1991_1_4

CALC_ID = "mechanical/L-3102"


def _formula(v, ctx):
    c1, c10, area = v["cpe_1"], v["cpe_10"], v["loaded_area"]
    if abs(c1) < abs(c10):
        ctx.warn("order", "c_pe,1 is smaller in size than c_pe,10; check that the two were not swapped.")
    t = min(max(math.log10(area), 0.0), 1.0)
    out = {"cpe": c1 - (c1 - c10) * t}
    if v["velocity_pressure"] is not None:
        out["external_pressure"] = v["velocity_pressure"] * out["cpe"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="External pressure coefficient by loaded area (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "External pressure coefficient c_pe for a loaded area between 1 and 10 m² by the logarithmic "
            "interpolation of EN 1991-1-4 Figure 7.2 between c_pe,1 (small elements and fixings) and c_pe,10 "
            "(overall structure), and the external wind pressure w_e = q_p c_pe."
        ),
        keywords=(
            "EN 1991-1-4",
            "cpe",
            "cpe,1",
            "cpe,10",
            "loaded area",
            "cladding pressure",
            "外压系数插值",
            "受荷面积",
            "欧标围护风压",
        ),  # fmt: skip
        inputs=(
            Param("cpe_1", "Local coefficient for 1 m² (Tables 7.1 to 7.5).", symbol="c_pe,1"),
            Param("cpe_10", "Overall coefficient for 10 m² (Tables 7.1 to 7.5).", symbol="c_pe,10"),
            Param(
                "loaded_area",
                "Loaded area of the element.",
                unit="m^2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "velocity_pressure",
                "Peak velocity pressure at the reference height, for the wind pressure.",
                unit="kN/m^2",
                symbol="q_p",
                hard_min=0.0,
                required=False,
            ),  # fmt: skip
        ),
        outputs=(
            Output("cpe", "External pressure coefficient for the loaded area.", "1", "c_pe"),
            Output("external_pressure", "External wind pressure (negative is suction).", "kN/m^2", "w_e"),
        ),
        formulas=("c_pe = c_pe,1 − (c_pe,1 − c_pe,10) log10(A) for 1 m² < A < 10 m²", "w_e = q_p c_pe"),
        assumptions=("Below 1 m² c_pe,1 applies and above 10 m² c_pe,10.",),
        limitations=("The coefficients are inputs from the table of the wall or roof zone; both of the same zone.",),
        sources=(en1991_1_4("7.2.1(1), Figure 7.2", "Recommended logarithmic interpolation between 1 and 10 m²."),),
        related=("mechanical/L-3005", "mechanical/L-3109", "mechanical/L-3009"),
        formula=_formula,
    )
)
