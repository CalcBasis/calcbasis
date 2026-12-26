"""mechanical/Y-5007 — centre of pressure of a blanking die."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CENTROID, scope_error

CALC_ID = "mechanical/Y-5007"


def _formula(v, ctx):
    parts = [
        (math.hypot(r["x_2"] - r["x_1"], r["y_2"] - r["y_1"]), (r["x_1"] + r["x_2"]) / 2.0, (r["y_1"] + r["y_2"]) / 2.0)
        for r in v["lines"] or ()
    ]
    parts += [(math.pi * r["diameter"], r["x"], r["y"]) for r in v["circles"] or ()]
    parts += [(r["cut_length"], r["x"], r["y"]) for r in v["shapes"] or ()]
    length = sum(p[0] for p in parts)
    if length <= 0.0:
        raise scope_error(CALC_ID, "there is no cutting line.", "Give lines, circles or shapes.")
    out = {
        "x": sum(p[0] * p[1] for p in parts) / length,
        "y": sum(p[0] * p[2] for p in parts) / length,
        "total_length": length,
    }
    if v["force_per_length"] is not None:
        out["force"] = v["force_per_length"] * length / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Centre of pressure of a blanking die",
        version="1.0.0",
        summary="Point where the resultant of all cutting forces acts, from straight lines, circles and other shapes, so that it can be put under the ram.",
        keywords=(
            "centre of pressure",
            "center of pressure die",
            "ram axis",
            "blanking die",
            "压力中心",
            "冲模",
            "模柄位置",
            "偏载",
        ),
        inputs=(
            Param(
                "lines",
                "Straight cutting lines.",
                kind="table",
                fields=(
                    Param("x_1", "First end, x.", unit="mm", symbol="x_1"),
                    Param("y_1", "First end, y.", unit="mm", symbol="y_1"),
                    Param("x_2", "Second end, x.", unit="mm", symbol="x_2"),
                    Param("y_2", "Second end, y.", unit="mm", symbol="y_2"),
                ),
                min_rows=1,
                max_rows=100,
                required=False,
            ),
            Param(
                "circles",
                "Round holes or blanks.",
                kind="table",
                fields=(
                    Param("x", "Centre, x.", unit="mm", symbol="x_c"),
                    Param("y", "Centre, y.", unit="mm", symbol="y_c"),
                    Param("diameter", "Diameter.", unit="mm", symbol="d_c", hard_min=0.0, hard_min_exclusive=True),
                ),
                min_rows=1,
                max_rows=100,
                required=False,
            ),
            Param(
                "shapes",
                "Other shapes with a known centre of their cutting line.",
                kind="table",
                fields=(
                    Param("x", "Centre, x.", unit="mm", symbol="x_s"),
                    Param("y", "Centre, y.", unit="mm", symbol="y_s"),
                    Param(
                        "cut_length",
                        "Length of the cutting line.",
                        unit="mm",
                        symbol="L_s",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=100,
                required=False,
            ),
            Param(
                "force_per_length",
                "Blanking force for each unit of length (thickness times shear strength), for the force.",
                unit="N/mm",
                symbol="q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("x", "Centre of pressure, x.", "mm", "x_0"),
            Output("y", "Centre of pressure, y.", "mm", "y_0"),
            Output("total_length", "Length of all cutting lines.", "mm", "L"),
            Output("force", "Force of all cutting lines.", "kN", "F"),
        ),
        formulas=(
            "x_0 = Σ L_i·x_i/Σ L_i, y_0 = Σ L_i·y_i/Σ L_i",
            "L_i = √((x_2 − x_1)² + (y_2 − y_1)²), L_i = π·d_c",
            "F = q·Σ L_i",
        ),
        assumptions=("All lines cut the same sheet at the same time with flat edges, so force goes with length.",),
        limitations=(
            "Bending and drawing stations of a compound tool have other forces; enter them as shapes with an equivalent length.",
            "The centre of the cutting lines is not the centre of the area of the blank.",
        ),
        sources=(CENTROID,),
        related=(
            "mechanical/Y-5001",
            "mechanical/Y-5002",
        ),
        formula=_formula,
    )
)
