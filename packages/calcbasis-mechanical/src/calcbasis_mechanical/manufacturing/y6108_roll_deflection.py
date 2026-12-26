"""mechanical/Y-6108 — bending of rolls and grinding crown."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BEAM, ROLL_CROWN, part_load_sag, ring_inertia, round_area, scope_error

CALC_ID = "mechanical/Y-6108"


def _formula(v, ctx):
    width, span, size = v["strip_width"], v["bearing_distance"], v["roll_diameter"]
    if width > v["body_length"] or v["body_length"] >= span:
        raise scope_error(
            CALC_ID, "the strip must fit the body and the body must fit between the bearings.", "Check widths."
        )
    force, modulus, poisson = 1000.0 * v["rolling_force"], 1000.0 * v["elastic_modulus"], v["poisson_ratio"]
    inertia = ring_inertia(size, 0.0)
    line = force / width
    shear = modulus / (2.0 * (1.0 + poisson)) * round_area(size) * 6.0 * (1.0 + poisson) / (7.0 + 6.0 * poisson)
    whole = part_load_sag(line, width, span, modulus * inertia, shear)
    slide = line * width**2 / (8.0 * shear)
    needed = 2.0 * whole - v["expansion"] * v["heat_difference"] * size
    if size > span / 2.0:
        ctx.warn("stout_roll", "The roll is short against its diameter: beam theory gives only the order of size.")
    return {
        "deflection": whole,
        "bending_part": whole - slide,
        "shear_part": slide,
        "crown_needed": needed,
        "strip_crown": needed - v["ground_crown"],
        "bending_stress": force * (2.0 * span - width) / 8.0 * size / 2.0 / inertia,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bending of rolls and grinding crown",
        version="1.0.0",
        summary="Deflection of a roll between the middle and the edge of the strip from the rolling force, the crown to grind on the roll, and the crown of the strip that is left with the crown and the heat bulge given.",
        keywords=(
            "roll deflection",
            "roll crown",
            "strip crown",
            "camber",
            "rolling mill",
            "轧辊挠度",
            "辊型",
            "凸度",
            "板凸度",
            "轧机",
        ),
        inputs=(
            Param("rolling_force", "Rolling force.", unit="kN", symbol="F", hard_min=0.0, hard_min_exclusive=True),
            Param("strip_width", "Width of the strip.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "roll_diameter",
                "Diameter of the roll body.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "body_length",
                "Length of the roll body.",
                unit="mm",
                symbol="L_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_distance",
                "Distance between the centres of the bearings.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the roll.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the roll.",
                symbol="ν",
                required=False,
                default=0.3,
                default_reason="steel and iron",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "ground_crown",
                "Crown ground on the diameter over the width of the strip.",
                unit="mm",
                symbol="c_g",
                required=False,
                default=0.0,
                default_reason="straight roll",
            ),
            Param(
                "heat_difference",
                "Temperature of the middle of the roll above that at the edge of the strip.",
                unit="delta_degC",
                symbol="ΔT",
                required=False,
                default=0.0,
                default_reason="even temperature",
            ),
            Param(
                "expansion",
                "Coefficient of thermal expansion.",
                unit="1/K",
                symbol="α_T",
                required=False,
                default=1.2e-05,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("deflection", "Deflection of the roll between middle and strip edge.", "mm", "δ"),
            Output("bending_part", "Part of the deflection from bending.", "mm", "δ_b"),
            Output("shear_part", "Part of the deflection from shear.", "mm", "δ_s"),
            Output("crown_needed", "Crown on the diameter for a flat gap.", "mm", "c_n"),
            Output("strip_crown", "Strip thicker in the middle than at the edge by.", "mm", "c_s"),
            Output("bending_stress", "Bending stress in the middle of the roll.", "MPa", "σ_b"),
        ),
        formulas=(
            "δ_b = F·b²·(12·L − 7·b)/(384·E·I)",
            "δ_s = F·b/(8·k·G·A), k = 6·(1 + ν)/(7 + 6·ν)",
            "c_n = 2·δ − α_T·ΔT·D",
            "c_s = c_n − c_g",
        ),
        assumptions=(
            "Two-high stand with equal rolls and an even force over the width of the strip.",
            "Both rolls bend apart by the same amount, so the gap opens by twice the deflection of one.",
        ),
        limitations=(
            "Flattening of the rolls near the strip edge and the necks are not included; the necks move the whole roll and do not change the crown.",
            "Four-high mills need the contact of work and backup roll.",
        ),
        sources=(
            BEAM,
            ROLL_CROWN,
        ),
        related=(
            "mechanical/Y-6101",
            "mechanical/Y-6102",
            "mechanical/Y-5111",
        ),
        formula=_formula,
    )
)
