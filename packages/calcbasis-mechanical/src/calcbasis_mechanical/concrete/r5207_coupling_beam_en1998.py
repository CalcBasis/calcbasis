"""mechanical/R-5207 — Coupling beam of high ductility (EN 1998-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
    en1998_1,
    en_tension,
)

CALC_ID = "mechanical/R-5207"


def _formula(v, ctx):
    f, b, h, d, span = v["concrete_strength"], v["width"], v["height"], v["effective_depth"], v["clear_span"]
    check_range("en1992", f, v["yield_strength"], CALC_ID)
    if d >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="It ends at the centre of the bars.",
        )
    if (v["shear"] is None) == (v["end_moment"] is None):
        raise CalcError(
            "missing_input" if v["shear"] is None else "invalid_value",
            f"{CALC_ID}: give either shear or end_moment.",
            hint="With the design moment at the ends, the shear force is 2·M/l.",
        )
    force = v["shear"] if v["shear"] is not None else 2.0 * v["end_moment"] / (span / 1e3)
    limit = en_tension(f) * b * d / 1e3
    slim = span / h
    if v["bar_angle"] is not None:
        angle = v["bar_angle"]
    else:
        lift = h - 2.0 * v["diagonal_edge"]
        if lift <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: diagonal_edge leaves no height for the diagonals.",
                hint="It goes from the edge of the beam to the axis of the diagonal at the wall.",
            )
        angle = math.degrees(math.atan(lift / span))
    ordinary = force <= limit * (1.0 + 1e-9) or slim >= 3.0 * (1.0 - 1e-9)
    result = {
        "design_shear": force,
        "crack_limit": limit,
        "crack_use": 100.0 * force / limit,
        "slenderness": slim,
        "ordinary_beam": 1.0 if ordinary else 0.0,
        "diagonal_angle": angle,
        "diagonal_steel": force * 1e3 / (2.0 * v["yield_strength"] / 1.15 * math.sin(math.radians(angle))),
        "cage_side": 0.5 * b,
    }
    if v["anchorage_length"] is not None:
        result["diagonal_anchorage"] = 1.5 * v["anchorage_length"]
    given = v["diagonal_area"]
    if given is not None:
        carried = 2.0 * given * v["yield_strength"] / 1.15 * math.sin(math.radians(angle)) / 1e3
        result.update({"diagonal_shear": carried, "diagonal_use": 100.0 * force / carried})
        if not ordinary and force > carried * (1.0 + 1e-9):
            ctx.warn("diagonals_too_weak", "The diagonal bars cannot carry the shear force.")
    if not ordinary:
        ctx.warn("needs_diagonals", "The beam is short and cracks along both diagonals, so it needs diagonal bars.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Coupling beam of high ductility (EN 1998-1)",
        version="1.0.0",
        summary="Whether a coupling beam between two walls may be designed as an ordinary beam, and the diagonal bars it needs if not, for ductility class high, to EN 1998-1, 5.5.3.5.",
        keywords=(
            "coupling beam",
            "diagonal reinforcement",
            "coupled walls",
            "ductility class high",
            "DCH",
            "EN 1998-1",
            "Eurocode 8",
            "欧标",
            "连梁",
            "对角斜筋",
            "抗震墙",
        ),
        inputs=(
            positive("shear", "Design shear force of the beam. Give this or end_moment.", "kN", "V_E", False),
            positive(
                "end_moment", "Design moment at the ends of the beam, the same at both ends.", "kN*m", "M_Ed", False
            ),
            positive("clear_span", "Clear span between the walls.", "mm", "l"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "Effective depth.", "mm", "d"),
            positive("width", "Width of the beam.", "mm", "b_w"),
            CYLINDER,
            Param(
                "yield_strength",
                "Characteristic yield strength of the diagonal bars.",
                unit="MPa",
                symbol="f_yk",
                default=500.0,
                default_reason="B500 bars",
                hard_min=250.0,
                hard_max=600.0,
            ),
            Param(
                "diagonal_edge",
                "Distance from the edge of the beam to the axis of the diagonal at the wall. Used for the angle.",
                unit="mm",
                symbol="a_d",
                default=100.0,
                default_reason="a cage of four bars near the corner",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_angle",
                "Angle between the diagonals and the axis of the beam, if you know it.",
                unit="deg",
                symbol="α_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=80.0,
            ),
            positive("diagonal_area", "Area of the bars in one diagonal, for a check.", "mm**2", "A_g", False),
            positive(
                "anchorage_length",
                "Anchorage length of these bars by EN 1992-1-1, from mechanical/R-6401.",
                "mm",
                "l_bd",
                False,
            ),
        ),
        outputs=(
            Output("design_shear", "Design shear force.", "kN", "V_Ed"),
            Output(
                "ordinary_beam",
                "1 if the beam may be designed as an ordinary beam, 0 if it needs diagonals.",
                "1",
                "ok",
            ),
            Output("crack_limit", "Largest shear force without cracks along both diagonals.", "kN", "V_cr"),
            Output("crack_use", "Shear force over this limit.", "percent", "η_cr"),
            Output("slenderness", "Clear span over height.", "1", "λ"),
            Output("diagonal_angle", "Angle of the diagonals.", "deg", "α"),
            Output("diagonal_steel", "Bars in each diagonal, if they carry all of the shear force.", "mm**2", "A_si"),
            Output("diagonal_shear", "Shear force that the given diagonals carry.", "kN", "V_g"),
            Output("diagonal_use", "Shear force over this value.", "percent", "η_g"),
            Output("cage_side", "Least side of the cage around a diagonal.", "mm", "b_c"),
            Output("diagonal_anchorage", "Anchorage length of the diagonals in the wall.", "mm", "l_a"),
        ),
        formulas=(
            "V_Ed = 2·M_Ed/l",
            "Ordinary beam if V_Ed ≤ V_cr = f_ctd·b_w·d or l/h ≥ 3",
            "f_ctd = 0.7·f_ctm/1.5",
            "tan α = (h − 2·a_d)/l",
            "A_si = V_Ed/(2·f_yd·sin α), V_g = 2·A_g·f_yd·sin α, f_yd = f_yk/1.15",
            "b_c = 0.5·b_w, l_a = 1.5·l_bd",
        ),
        assumptions=(
            "Both diagonals work together, one pulled and one pressed.",
            "The partial factors are the ones for lasting loads, as EN 1998-1 recommends (5.2.4).",
        ),
        limitations=(
            SCOPE_EN,
            "Slabs must not count as coupling of walls.",
            "The cages around the diagonals need closed links as in critical column regions (5.5.3.2.2 (12)).",
            "Both sides of the beam also need a mesh as for deep beams of EN 1992-1-1. Its level bars run only 150 mm into the walls.",
            "An ordinary beam must follow the rules for beams of ductility class high (5.5.3.1).",
        ),
        sources=(
            en1998_1("5.5.3.5, Expressions (5.48) and (5.49), Figure 5.12", "Coupling elements."),
            en1992("3.1.3 and 3.1.6 (2)", "Design tensile strength."),
        ),
        related=(
            "mechanical/R-5205",
            "mechanical/R-5502",
            "mechanical/R-5302",
            "mechanical/R-6401",
        ),
        formula=_formula,
    )
)
