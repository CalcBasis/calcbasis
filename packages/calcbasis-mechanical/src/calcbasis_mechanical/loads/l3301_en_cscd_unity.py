"""mechanical/L-3301 — when the structural factor c_s c_d may be taken as 1, EN 1991-1-4 6.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_wind import en1991_1_4, length, need

CALC_ID = "mechanical/L-3301"


def _formula(v, ctx):
    kind, h = v["structure"], v["height"]
    if kind == "building":
        need(v, CALC_ID, ("height",), "a building")
        ratios = (h / 15.0,)
    elif kind == "framed_building":
        need(v, CALC_ID, ("height", "depth"), "a framed building with structural walls")
        ratios = (h / 100.0, h / (4.0 * v["depth"]))
    elif kind == "chimney":
        need(v, CALC_ID, ("height", "diameter"), "a circular chimney")
        ratios = (h / 60.0, h / (6.5 * v["diameter"]))
    else:
        need(v, CALC_ID, ("natural_frequency",), "a facade or roof element")
        ratios = (5.0 / v["natural_frequency"],)
    ratio = max(ratios)
    out = {"limit_ratio": ratio, "allowed": 1 if ratio < 1.0 else 0}
    if ratio < 1.0:
        out["structural_factor"] = 1.0
    else:
        ctx.warn(
            "detailed_procedure",
            "The simple condition is not met: derive c_s c_d from 6.3 (Annex B or C) or Annex D.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Structural factor c_s c_d = 1 conditions (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Checks the four conditions of EN 1991-1-4 6.2 under which the structural factor c_s c_d may be taken as "
            "1: buildings under 15 m, facade and roof elements above 5 Hz, framed buildings with structural walls "
            "under 100 m and 4 times the depth, and circular chimneys under 60 m and 6.5 diameters."
        ),
        keywords=(
            "EN 1991-1-4",
            "structural factor",
            "cscd",
            "dynamic response",
            "结构系数cscd",
            "欧标风振",
            "cscd取1",
        ),  # fmt: skip
        inputs=(
            Param(
                "structure",
                "building, framed_building (with structural walls), chimney (circular) or facade_element.",
                kind="choice",
                choices=("building", "framed_building", "chimney", "facade_element"),
            ),  # fmt: skip
            length("height", "Height of the building or chimney.", "h", required=False),
            length("depth", "In-wind depth of a framed building.", "d", required=False),
            length("diameter", "Diameter of a chimney.", "b", required=False),
            Param(
                "natural_frequency",
                "Natural frequency of a facade or roof element.",
                unit="Hz",
                symbol="n_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),  # fmt: skip
        ),
        outputs=(
            Output("allowed", "1 if c_s c_d may be taken as 1, otherwise 0.", "1", "I_1"),
            Output("limit_ratio", "Largest ratio to a limit; below 1 meets every limit.", "1", "R_lim"),
            Output("structural_factor", "Structural factor, when the condition is met.", "1", "c_s c_d"),
        ),
        formulas=(
            "building: h < 15 m",
            "framed building: h < 100 m and h < 4d",
            "chimney: h < 60 m and h < 6.5b",
            "facade or roof element: n_1 > 5 Hz",
        ),
        assumptions=("The limits are strict: a value equal to a limit does not meet the condition.",),
        limitations=(
            "Bridges are covered by Section 8 of the code, and other civil engineering works need 6.3 or Annex D.",
        ),
        sources=(en1991_1_4("6.2(1) a) to f)", "Conditions for c_s c_d = 1."),),
        related=("mechanical/L-3305", "mechanical/L-3306"),
        formula=_formula,
    )
)
