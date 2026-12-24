"""mechanical/R-4309 — Extra seismic rules for frames of high-strength concrete (GB/T 50011)."""

from __future__ import annotations

from itertools import pairwise

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ..loads._gb_seismic_sources import gb50011
from ._beam import (
    CONCRETE,
    GRADES,
    SCOPE,
    STEEL,
    crushing,
    cube,
    gb50010,
)
from ._column import axial_limit
from .r4306_tie_volume import FLOOR, STEPS, VALUES

CALC_ID = "mechanical/R-4309"


def _formula(v, ctx):
    grade, ratio = v["seismic_grade"], v["axial_ratio"]
    size = cube(v["concrete"])
    fc = CONCRETE[v["concrete"]][0]
    normal = axial_limit(v["system"], grade, "C50", None, False, False)
    limit = axial_limit(v["system"], grade, v["concrete"], None, False, False)
    row = VALUES["three" if grade == "four" else grade, v["tie_form"]]
    if ratio > STEPS[len(row) - 1] * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the table for grade {grade} ends at an axial force ratio of {STEPS[len(row) - 1]:g}.",
            hint="Use a larger section.",
        )
    value = row[0]
    for (x0, y0), (x1, y1) in pairwise(zip(STEPS, row, strict=False)):
        if x0 < ratio <= x1 * (1.0 + 1e-12):
            value = y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
    more = 0.0 if size <= 60.0 else 0.02 if ratio <= 0.6 else 0.03
    volume = max(100.0 * (value + more) * fc / STEEL[v["tie_steel"]][1], FLOOR[grade])
    diameter = {"one": 10.0, "two": 8.0, "three": 8.0, "four": 6.0}[grade] + 2.0
    result = {
        "strength_factor": crushing(v["concrete"]),
        "axial_limit": limit,
        "limit_drop": normal - limit,
        "utilization": 100.0 * ratio / limit,
        "tie_value": value + more,
        "value_rise": more,
        "tie_volume": volume,
        "bar_ratio_rise": 0.1 if size > 60.0 else 0.0,
        "beam_stirrup_diameter": diameter,
        "stress_limit": 0.20 * crushing(v["concrete"]) * fc / 0.85,
    }
    top = {"HRB335": 3.0, "HRB400": 2.6}.get(v["beam_steel"])
    if top is not None:
        result["beam_bar_limit"] = top
    if v["beam_ratio"] is not None and v["beam_ratio"] > (top or 2.6) * (1.0 + 1e-9):
        ctx.warn("too_many_beam_bars", "The beam has more tension bars at its end than the annex advises.")
    if ratio > limit * (1.0 + 1e-9):
        ctx.warn("above_limit", "The axial force ratio of the column is above its limit.")
    if size > 60.0 and v["tie_form"] == "ties":
        ctx.warn("cross_the_ties", "Above C60 crossed ties or spirals should be used, not single ties.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Extra seismic rules for frames of high-strength concrete (GB/T 50011)",
        version="1.0.0",
        summary="How the limits for beams and columns of an earthquake-resisting frame change for concrete from C55 to C80: axial force ratio, ties, bars and stirrups, to GB/T 50011, annex B.",
        keywords=(
            "high-strength concrete",
            "seismic frame",
            "axial force ratio limit",
            "ties",
            "C60",
            "C80",
            "高强混凝土",
            "高强混凝土结构抗震",
            "轴压比限值",
            "附录B",
            "配箍特征值",
            "混凝土强度影响系数",
        ),
        inputs=(
            Param(
                "concrete",
                "Strength grade of the concrete.",
                kind="choice",
                choices=("C55", "C60", "C65", "C70", "C75", "C80"),
            ),
            GRADES,
            Param(
                "system",
                "frame: frames alone. wall: frames together with walls or a tube.",
                kind="choice",
                choices=("frame", "wall"),
            ),
            positive("axial_ratio", "Axial force ratio of the column (mechanical/R-4304).", "1", "μ_N"),
            Param(
                "tie_form",
                "ties: crossed or ordinary ties. spiral: spirals, crossed spirals or one continuous crossed tie.",
                kind="choice",
                choices=("ties", "spiral"),
                default="ties",
                default_reason="the usual form",
            ),
            Param(
                "tie_steel",
                "Grade of the ties.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade of ties",
            ),
            Param(
                "beam_steel",
                "Grade of the tension bars of the beam.",
                kind="choice",
                choices=("HRB335", "HRB400", "HRB500"),
                default="HRB400",
                default_reason="the usual grade",
            ),
            positive("beam_ratio", "Tension bars at the end of the beam over b·h_0.", "percent", "ρ_b", False),
        ),
        outputs=(
            Output("strength_factor", "Factor on f_c in the limits for shear.", "1", "β_c"),
            Output(
                "axial_limit",
                "Largest axial force ratio of the column, without the notes for dense ties or short columns.",
                "1",
                "μ_l",
            ),
            Output("limit_drop", "How much lower this is than for ordinary concrete.", "1", "Δ μ"),
            Output("utilization", "Axial force ratio over its limit.", "percent", "η"),
            Output("tie_value", "Least characteristic value of the ties at the ends.", "1", "λ_v"),
            Output("value_rise", "Part of it that comes from the annex.", "1", "Δ λ"),
            Output("tie_volume", "Least amount of ties by volume.", "percent", "ρ_v"),
            Output("bar_ratio_rise", "How much more bars the column needs at least.", "percent", "Δ ρ"),
            Output("beam_stirrup_diameter", "Least diameter of the dense stirrups of the beam.", "mm", "d_min"),
            Output(
                "beam_bar_limit",
                "Most tension bars at the end of the beam. None is given for HRB500.",
                "percent",
                "ρ_max",
            ),
            Output(
                "stress_limit",
                "Largest mean shear stress V/(b·h_0) for spans above 2.5 times the height, with γ_RE.",
                "MPa",
                "τ_max",
            ),
        ),
        formulas=(
            "β_c = 1.0 at C50 to 0.8 at C80, a line between",
            "Δ μ = 0 up to C60, 0.05 for C65 and C70, 0.10 for C75 and C80",
            "above C60: Δ λ = 0.02 for μ_N ≤ 0.6, else 0.03; Δ ρ = 0.1 %",
            "ρ_v = λ_v·f_c/f_yv, not below 0.8, 0.6, 0.4, 0.4 % for grades one to four",
            "ρ_max = 3 % for HRB335, 2.6 % for HRB400",
            "d_min = 12, 10, 10, 8 mm for grades one to four",
            "τ_max = 0.20·β_c·f_c/γ_RE, γ_RE = 0.85",
        ),
        assumptions=("The design strengths are those of GB/T 50010.",),
        limitations=(
            SCOPE,
            "Walls above C60 need a special study (B.0.4).",
            "The code allows such concrete only up to C60 at intensity 9 and up to C70 at intensity 8 (3.9.3).",
            "A beam with more than 2 % of tension bars at its end needs stirrups 2 mm thicker still (mechanical/R-2803).",
        ),
        sources=(
            gb50011("B.0.2", "Factor of the strength in the limits for shear."),
            gb50011("B.0.3", "Beams and columns of high-strength concrete."),
            gb50010("11.4.16 and 11.4.17", "Axial force ratio and ties."),
        ),
        related=(
            "mechanical/R-4304",
            "mechanical/R-4305",
            "mechanical/R-4306",
        ),
        formula=_formula,
    )
)
