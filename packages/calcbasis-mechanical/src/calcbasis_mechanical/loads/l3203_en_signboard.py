"""mechanical/L-3203 — wind force on signboards, EN 1991-1-4 7.4.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import PEAK_PRESSURE, en1991_1_4, length

CALC_ID = "mechanical/L-3203"
FORCE_COEFFICIENT = 1.80  # (7.7)


def _formula(v, ctx):
    b, h, zg = v["width"], v["height"], v["clearance"]
    if zg <= h / 4.0 and b > h:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a board wider than high and not more than h/4 above ground is treated as a boundary wall.",
            hint="Use the coefficients for free-standing walls (7.4.1).",
        )
    force = v["structural_factor"] * FORCE_COEFFICIENT * v["velocity_pressure"] * b * h
    e = 0.25 * b
    ze = zg + h / 2.0
    return {
        "wind_force": force,
        "torsional_moment": force * e,
        "overturning_moment": force * ze,
        "eccentricity": e,
        "reference_height": ze,
        "force_coefficient": FORCE_COEFFICIENT,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind force on a signboard (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Wind force on a signboard or billboard with the force coefficient 1.8 of EN 1991-1-4 7.4.3, the "
            "reference height at the centre of the board, the torsional moment from the eccentricity of a quarter of "
            "the width and the overturning moment at the ground."
        ),
        keywords=(
            "EN 1991-1-4",
            "signboard",
            "billboard",
            "sign wind load",
            "eccentricity",
            "欧标标志牌风荷载",
            "广告牌力系数",
        ),  # fmt: skip
        inputs=(
            length("width", "Width of the board.", "b"),
            length("height", "Height of the board.", "h"),
            length("clearance", "Clear height between the ground and the board.", "z_g", zero=True),
            PEAK_PRESSURE,
            Param(
                "structural_factor",
                "Structural factor c_s c_d.",
                symbol="c_s c_d",
                hard_min=0.5,
                hard_max=5.0,
                default=1.0,
                default_reason="Stiff board and posts; check slender posts separately.",
            ),  # fmt: skip
        ),
        outputs=(
            Output("wind_force", "Force normal to the board.", "kN", "F_w"),
            Output("torsional_moment", "Moment about the vertical axis from the eccentricity.", "kN*m", "T_w"),
            Output("overturning_moment", "Moment at ground level.", "kN*m", "M_w"),
            Output("reference_height", "Height of the force and reference height for q_p.", "m", "z_e"),
            Output("eccentricity", "Horizontal eccentricity, to either side.", "m", "e"),
            Output("force_coefficient", "Force coefficient.", "1", "c_f", intermediate=True),
        ),
        formulas=(
            "F_w = c_s c_d c_f q_p b h, c_f = 1.8",
            "z_e = z_g + h/2, M_w = F_w z_e",
            "e = ± 0.25 b, T_w = F_w e",
        ),
        assumptions=("Wind on the posts is not included.",),
        limitations=(
            "Not for boards wider than high within h/4 of the ground; those count as free-standing walls.",
            "Divergence and stall flutter must be checked separately.",
        ),
        sources=(
            en1991_1_4("7.4.3, expressions (7.7) and (7.8), Figure 7.21", "c_f = 1.80, e = ±0.25b, z_e = z_g + h/2."),
        ),
        related=("mechanical/L-3005", "mechanical/L-3204", "mechanical/L-3205"),
        formula=_formula,
    )
)
