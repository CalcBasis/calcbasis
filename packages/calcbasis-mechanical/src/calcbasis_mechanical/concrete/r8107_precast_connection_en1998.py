"""mechanical/R-8107 — Forces for a precast beam connection in an earthquake (EN 1998-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    SCOPE_EN,
    en1998_1,
)
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-8107"


def _formula(v, ctx):
    high, away = v["ductility"] == "high", v["connection"] == "away"
    factor = (1.2 if high else 1.1) if away else (1.35 if high else 1.2)
    span, w, x = v["clear_span"], v["line_load"], v["distance"]
    if x >= span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: distance is not inside the span.",
            hint="Measure it from the end of the beam at the column.",
        )
    region = (1.5 if high else 1.0) * v["height"] / 1000.0
    largest = max(v["height"], v["width"]) / 1000.0
    if away and x < (region + largest) * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the connection is too close to the critical region.",
            hint=f"Put it at least {region + largest:.3g} m from the end of the beam, or make it overdesigned.",
        )
    share = min(v["column_ratio"], 1.0)
    first, second = v["near_strength"] * share, v["far_strength"] * share
    shear = factor * (first + second) / span + w * span / 2.0
    there = shear - w * x
    balance = factor * first - shear * x + w * x**2 / 2.0
    if away:
        moment = max(abs(v["analysis_moment"]), 0.5 * factor * v["near_strength"])
    else:
        moment = max(abs(balance), abs(v["analysis_moment"]))
    return {
        "design_moment": moment,
        "design_shear": max(abs(there), abs(factor * (first + second) / span - w * (span / 2.0 - x))),
        "overstrength": factor,
        "balance_moment": balance,
        "end_shear": shear,
        "critical_length": region,
        "least_distance": region + largest,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Forces for a precast beam connection in an earthquake (EN 1998-1)",
        version="1.0.0",
        summary="Design bending moment and shear for the connection of a precast beam in an earthquake, away from the critical region or made stronger than it, to EN 1998-1, 5.11.2.1.",
        keywords=(
            "precast frame",
            "connection",
            "overdesigned connection",
            "capacity design",
            "critical region",
            "seismic",
            "DCM",
            "DCH",
            "EN 1998-1",
            "Eurocode 8",
            "欧标",
            "抗震",
            "预制框架",
            "连接",
            "超强连接",
        ),
        inputs=(
            Param(
                "connection",
                "away: outside the critical region, in a calm part of the beam. overdesigned: stronger than the critical region next to it.",
                kind="choice",
                choices=("away", "overdesigned"),
            ),
            Param(
                "ductility", "Ductility class: medium is DCM, high is DCH.", kind="choice", choices=("medium", "high")
            ),
            positive(
                "near_strength",
                "Bending strength of the beam at the end next to the connection, tension at the top.",
                "kN*m",
                "M_R1",
            ),
            positive(
                "far_strength",
                "Bending strength at the other end for the same sidesway, tension at the bottom.",
                "kN*m",
                "M_R2",
            ),
            positive("clear_span", "Clear span of the beam.", "m", "l_cl"),
            not_negative("line_load", "Load along the beam in the earthquake case.", "kN/m", "w"),
            not_negative("distance", "Distance from the end of the beam at the column to the connection.", "m", "x"),
            positive("height", "Height of the beam.", "mm", "h_w"),
            positive("width", "Width of the beam.", "mm", "b_w"),
            Param(
                "analysis_moment",
                "Largest moment at the connection from the earthquake analysis.",
                unit="kN*m",
                symbol="M_a",
                default=0.0,
                default_reason="it does not control",
                hard_min=0.0,
            ),
            Param(
                "column_ratio",
                "Sum of the strengths of the columns over that of the beams at the joint. Only values below 1 change the result.",
                unit="1",
                symbol="k_c",
                default=1.0,
                default_reason="strong columns, so the beams yield",
                hard_min=0.1,
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("design_moment", "Design moment for the connection.", "kN*m", "M_Ed"),
            Output("design_shear", "Design shear for the connection.", "kN", "V_Ed"),
            Output("overstrength", "Overstrength factor.", "1", "γ_Rd"),
            Output(
                "balance_moment",
                "Moment at the connection from balance when both ends yield, tension at the top positive.",
                "kN*m",
                "M_x",
            ),
            Output("end_shear", "Largest shear at the end of the beam.", "kN", "V_1"),
            Output("critical_length", "Length of the critical region.", "m", "l_cr"),
            Output("least_distance", "Least distance for a connection of the kind away.", "m", "x_min"),
        ),
        formulas=(
            "away: γ_Rd = 1.1 (medium), 1.2 (high); overdesigned: γ_Rd = 1.2 (medium), 1.35 (high)",
            "V_1 = γ_Rd·k·(M_R1 + M_R2)/l_cl + w·l_cl/2, k = min(1, k_c)",
            "V_Ed = max(|V_1 − w·x|, |V_1 − w·l_cl + w·x|)",
            "M_x = γ_Rd·k·M_R1 − V_1·x + w·x²/2",
            "away: M_Ed = max(M_a, 0.5·γ_Rd·M_R1)",
            "overdesigned: M_Ed = max(|M_x|, M_a)",
            "l_cr = h_w (medium), 1.5·h_w (high); x_min = l_cr + max(h_w, b_w)",
        ),
        assumptions=(
            "The beam yields at both ends in the same sidesway, and its load is even.",
            "The shear for sway in the other direction uses the same two strengths, so the larger of both values counts.",
        ),
        limitations=(
            SCOPE_EN,
            "For a beam between two columns. Columns follow the same factors with the shear rule of 5.4.2.3.",
            "The connection itself needs its own design. Do not count friction from the pressure of outer loads against sliding.",
            "If the strengths at the two ends differ, run the page for sway in both directions.",
            "A connection that yields itself (energy dissipating) must meet the rules for the critical region or be tested.",
        ),
        sources=(
            en1998_1("5.11.2.1.1, 5.11.2.1.2", "Distance, moment and overstrength of the connections."),
            en1998_1("5.4.2.2, 5.4.3.1.2, 5.5.3.1.3", "Shear when the ends yield and length of the critical region."),
            statics,
        ),
        related=(
            "mechanical/R-8106",
            "mechanical/R-2803",
            "mechanical/R-6006",
        ),
        formula=_formula,
    )
)
