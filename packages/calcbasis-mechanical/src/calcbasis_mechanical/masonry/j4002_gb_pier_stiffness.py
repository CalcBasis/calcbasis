"""mechanical/J-4002 — lateral stiffness of a masonry wall or pier in one storey (GB/T 50011)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SEISMIC_SCOPE, gb50011, pier_flexibility, scope_error

CALC_ID = "mechanical/J-4002"


_POINTS = ((0.0, 1.0), (0.10, 0.98), (0.20, 0.94), (0.30, 0.88))  # Table 7.2.3, from 1 without an opening


def _opening_factor(share: float) -> float:
    for (x0, y0), (x1, y1) in zip(_POINTS, _POINTS[1:], strict=False):
        if share <= x1 + 1e-9:
            return y0 + (y1 - y0) * (share - x0) / (x1 - x0)
    raise scope_error(
        CALC_ID, "openings take more than 0.30 of the wall.", "Divide the wall into piers and take each alone."
    )


def _formula(v, ctx):
    ratio, share = v["height"] / v["length"], v["opening_share"]
    if share > 0.0 and v["opening_height"] is not None and v["opening_height"] > 0.8 * v["height"] * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, "the opening is higher than 80 % of the storey.", "Divide the wall into piers and take each alone."
        )
    factor = _opening_factor(share) * (0.9 if share > 0.0 and v["off_centre"] == "yes" else 1.0)
    if ratio > 4.0 * (1.0 + 1e-9):
        ctx.warn("too_slender", "The pier is higher than 4 times its length: the code gives it no stiffness.")
        relative = 0.0
    else:
        relative = factor / pier_flexibility(ratio)
    bending = 0.0 if ratio < 1.0 else ratio**2 / (ratio**2 + 3.0)
    return {
        "stiffness": relative * v["modulus"] * v["thickness"] / 1000.0,
        "ratio": ratio,
        "relative_stiffness": relative,
        "opening_factor": factor,
        "bending_share": bending,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Lateral stiffness of a masonry wall or pier in one storey (GB/T 50011)",
        version="1.0.0",
        summary="Equivalent lateral stiffness of a masonry wall or pier in one storey from its height, length and thickness, with the factor for small openings.",
        keywords=(
            "lateral stiffness",
            "pier",
            "wall stiffness",
            "opening factor",
            "aspect ratio",
            "shear deformation",
            "侧向刚度",
            "墙段",
            "高宽比",
            "开洞率",
            "洞口影响系数",
            "侧移刚度",
            "masonry",
            "seismic",
            "earthquake",
            "砌体",
            "抗震",
            "地震",
        ),
        inputs=(
            Param(
                "height",
                "Height of the storey. For a small pier beside a window or door: clear height of the opening.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the wall or pier.", unit="m", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "modulus",
                "Elastic modulus of the masonry, from mechanical/J-1006.",
                unit="MPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_share",
                "Length of the openings over the length of the wall, for a wall with small openings and tie columns that counts as one. Up to 0.30. Count piers under 0.5 m between openings as opening.",
                symbol="ρ_o",
                required=False,
                default=0.0,
                default_reason="no opening",
                hard_min=0.0,
                hard_max=0.99,
            ),
            Param(
                "opening_height",
                "Height of the top of a door, or height of a window, to see if the table holds.",
                unit="m",
                symbol="h_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "off_centre",
                "yes: the middle of the opening lies more than a quarter of the length away from the middle of the wall.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="opening near the middle",
            ),
        ),
        outputs=(
            Output("stiffness", "Equivalent lateral stiffness of the wall.", "kN/mm", "K"),
            Output("ratio", "Height over length.", "1", "ρ"),
            Output("relative_stiffness", "Stiffness over E·t.", "1", "k"),
            Output("opening_factor", "Factor for the openings, Table 7.2.3.", "1", "η_o"),
            Output("bending_share", "Part of the movement that comes from bending.", "1", "δ_b"),
        ),
        formulas=(
            "ρ = h/b",
            "ρ < 1: K = η_o·E·t/(3·ρ)",
            "1 ≤ ρ ≤ 4: K = η_o·E·t/(ρ³ + 3·ρ)",
            "ρ > 4: K = 0",
            "η_o = 0.98, 0.94, 0.88 for openings of 0.10, 0.20, 0.30; times 0.9 off centre",
        ),
        assumptions=(
            "The wall is held at top and bottom, so that it bends in double curvature.",
            "The shear modulus is 0.4 times the elastic modulus, and the shear factor of a rectangle is 1.2.",
            "Below an opening share of 0.10 the factor runs in a line up to 1.",
        ),
        limitations=(
            SEISMIC_SCOPE,
            "The factor for openings holds for walls with tie columns that have small openings. Other walls are divided into piers at the openings.",
            "If the beam and wall above an opening are together lower than 20 % of the storey, the walls beside it are piers of their own.",
        ),
        sources=(gb50011("7.2.3", "Which deformations count for which ratio, and Table 7.2.3 with its notes."),),
        related=(
            "mechanical/J-4003",
            "mechanical/J-4005",
            "mechanical/J-1006",
        ),
        formula=_formula,
    )
)
