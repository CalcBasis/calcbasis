"""mechanical/C-4409 — Tie beam between footings (JGJ 94, Eurocode 8)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import en1998
from ._concrete import CONCRETE, STEEL, gb50010, side_ratio, stability, weak_concrete
from ._concrete import SCOPE_CONCRETE as SCOPE
from ._gb import gb50007, jgj94, positive, zero

CALC_ID = "mechanical/C-4409"

_GROUND = {"B": 0.3, "C": 0.4, "D": 0.6}


def _formula(v, ctx):
    rule = v["rule"]
    needs = {
        "column_shear": ("column_shear",),
        "tenth_of_load": ("column_load",),
        "eurocode8": ("column_load", "acceleration_ratio", "soil_factor", "ground_type"),
    }[rule]
    lost = [n for n in needs if v[n] is None]
    if lost:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the rule {rule} also needs {', '.join(lost)}.",
            hint="Give it, or choose another rule.",
        )
    if rule == "column_shear":
        axial = v["column_shear"]
    elif rule == "tenth_of_load":
        axial = v["column_load"] / 10.0
    else:
        axial = _GROUND[v["ground_type"]] * v["acceleration_ratio"] * v["soil_factor"] * v["column_load"]
    b, h, a, span = v["beam_width"], v["beam_height"], v["steel_cover"], v["beam_spacing"]
    if 2.0 * a >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: steel_cover must be less than half the height.",
            hint="It goes from the edge to the middle of the bars.",
        )
    fc = CONCRETE[v["concrete"]][0]
    fy = STEEL[v["steel"]][1]
    moment = v["line_load"] * span**2 / 8.0
    side = axial * 1e3 / (2.0 * fy) + moment * 1e6 / (fy * (h - 2.0 * a))
    least = max(side_ratio(v["concrete"], v["steel"]) * b * h, 2.0 * math.pi * 12.0**2 / 4.0)
    steel = max(side, least)
    slender = span * 1000.0 / min(b, h)
    phi = stability(slender)
    if phi is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the beam is too slender (length over width {slender:.3g}, above 50).",
            hint="Make the beam wider.",
        )
    ratio = 2.0 * steel / (b * h)
    concrete = b * h - (2.0 * steel if ratio > 0.03 else 0.0)
    squash = 0.9 * phi * (fc * concrete + min(fy, 400.0) * 2.0 * steel)
    use = 100.0 * axial * 1e3 / squash
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("compression_too_high", "The beam cannot carry the axial force in compression. Make it larger.")
    if side < least:
        ctx.warn("minimum_steel_governs", "The smallest steel decides.")
    if b < 250.0 or h < 400.0:
        ctx.warn("beam_too_small", "The codes ask for a width of at least 250 mm and a height of at least 400 mm.")
    if h < span * 1000.0 / 15.0 * (1.0 - 1e-9):
        ctx.warn(
            "shallow_beam",
            f"The usual height is 1/15 to 1/10 of the spacing, here at least {span * 1000.0 / 15.0:.4g} mm.",
        )
    weak_concrete(v["concrete"], v["steel"], ctx)
    return {
        "steel_per_side": steel,
        "axial_force": axial,
        "moment": moment,
        "steel_by_force": side,
        "minimum_steel": least,
        "compression_capacity": squash / 1e3,
        "compression_utilization": use,
        "stability_factor": phi,
        "low_height": max(span * 1000.0 / 15.0, 400.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tie beam between footings (JGJ 94, Eurocode 8)",
        version="1.0.0",
        summary="Axial force of a beam that ties footings or pile caps together, with a wall on it, and the steel for tension with bending, to JGJ 94-2008 or EN 1998-5 and GB/T 50010.",
        keywords=(
            "tie beam",
            "ground beam",
            "grade beam",
            "foundation tie",
            "Eurocode 8",
            "连系梁",
            "基础拉梁",
            "基础系梁",
            "联系梁",
            "拉梁",
            "拉梁配筋",
            "两个独立基础之间的拉梁",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "rule",
                "Where the axial force comes from. column_shear: the shear at the column foot (JGJ 94). tenth_of_load: a tenth of the column load, a rough rule of JGJ 94 for earthquake areas. eurocode8: EN 1998-5, 5.4.1.2.",
                kind="choice",
                choices=("column_shear", "tenth_of_load", "eurocode8"),
            ),
            positive("beam_spacing", "Distance between the middles of the footings or caps.", "m", "l"),
            positive("beam_width", "Width of the beam.", "mm", "b"),
            positive("beam_height", "Height of the beam.", "mm", "h"),
            positive(
                "steel_cover",
                "Distance from the edge to the middle of the bars, at the top and at the bottom.",
                "mm",
                "a_s",
            ),
            Param("concrete", "Strength grade of the concrete.", kind="choice", choices=tuple(CONCRETE)),
            Param(
                "steel",
                "Grade of the bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade",
            ),
            positive("column_shear", "Design shear at the foot of the column.", "kN", "V_c", False),
            positive(
                "column_load",
                "Design load of the column. For eurocode8 the mean of the two columns in the earthquake.",
                "kN",
                "N_c",
                False,
            ),
            zero(
                "line_load",
                "Design load on the beam from a wall and from its own weight.",
                "kN/m",
                "q",
                "the beam lies on the ground and carries no wall",
            ),
            Param("ground_type", "Ground type of EN 1998-1.", kind="choice", choices=("B", "C", "D"), required=False),
            positive("acceleration_ratio", "Design ground acceleration on type A ground over g.", "1", "α", False),
            positive("soil_factor", "Soil factor S of EN 1998-1.", "1", "S", False),
        ),
        outputs=(
            Output("steel_per_side", "Bars at the top and the same at the bottom.", "mm**2", "A_s"),
            Output("axial_force", "Axial force, in tension and in compression.", "kN", "N"),
            Output("moment", "Moment from the load on the beam.", "kN*m", "M"),
            Output("steel_by_force", "Bars per side that tension and moment need.", "mm**2", "A_n"),
            Output("minimum_steel", "Smallest bars per side.", "mm**2", "A_min"),
            Output("compression_capacity", "Axial force that the beam carries in compression.", "kN", "N_u"),
            Output("compression_utilization", "Axial force over this capacity.", "percent", "η"),
            Output("stability_factor", "Factor for slender members.", "1", "φ"),
            Output("low_height", "Smallest usual height.", "mm", "h_min"),
        ),
        formulas=(
            "JGJ 94: N = V_c, or roughly N = N_c/10",
            "EN 1998-5: N = 0.3·α·S·N_c (ground B), 0.4 (C), 0.6 (D)",
            "M = q·l²/8",
            "A_n = N/(2·f_y) + M/(f_y·(h − 2·a_s))",
            "A_min = max(0.002, 0.45·f_t/f_y)·b·h ≥ 2 bars of 12 mm, A_s = max(A_n, A_min)",
            "N_u = 0.9·φ·(f_c·b·h + f_y'·2·A_s), φ by l/min(b, h)",
            "h_min = max(l/15, 400 mm)",
        ),
        assumptions=(
            "The two layers of bars are equal.",
            "The beam is simply supported between the footings; the soil below it does not help.",
            "The compression is checked without the moment, as JGJ 94 does.",
        ),
        limitations=(
            SCOPE,
            "Moments that the beam takes over from an eccentric footing are not included.",
            "Uneven settlement of the footings strains the beam further.",
            "The bars must be anchored in the footings for full tension.",
            "The force of Eurocode 8 is combined here with the material strengths of GB/T 50010; for a design to EN 1992 use its own strengths.",
        ),
        sources=(
            jgj94("4.2.6 with its commentary", "Beams between pile caps."),
            en1998("5.4.1.2", "Horizontal connections between foundations."),
            gb50007("8.5.23", "Sizes and bars of tie beams."),
            gb50010("6.2.15, 6.2.23, 8.5.1 and Table 6.2.15", "Tension with bending, compression and smallest steel."),
        ),
        related=(
            "mechanical/C-4401",
            "mechanical/C-1403",
            "mechanical/C-2509",
            "mechanical/C-4404",
        ),
        formula=_formula,
    )
)
