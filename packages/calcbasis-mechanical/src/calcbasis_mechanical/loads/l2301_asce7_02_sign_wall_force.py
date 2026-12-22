"""mechanical/L-2301 — wind force on solid signs and freestanding walls, ASCE 7-02 6.5.13 and Figure 6-20."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-2301"


def _formula(v, ctx):
    warn_edition(ctx)
    width, height, gap = v["width"], v["height"], v["clearance"]
    gross = width * height
    if v["opening_area"] >= gross:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the openings are as large as the sign.",
            hint="Give the area of openings within the gross area width times height.",
        )
    openings = v["opening_area"] / gross
    if openings >= 0.3:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: openings take {openings:.0%} of the gross area; from 30 % on it is an open sign.",
            hint="Use the force coefficients for open signs and lattice frameworks (Figure 6-21).",
        )
    ground = gap < 0.25 * height
    ratio = height / width if ground else max(width, height) / min(width, height)
    if ground:
        ctx.warn(
            "ground_level",
            "The sign counts as at ground level: read C_f in the first column of Figure 6-20 with height over width.",
        )
    else:
        ctx.warn(
            "above_ground",
            "The sign counts as above ground: read C_f in the second column of Figure 6-20 with the larger over the smaller dimension.",
        )
    out = {"figure_ratio": ratio, "at_ground_level": 1.0 if ground else 0.0, "eccentricity": 0.2 * width}
    if v["force_coefficient"] is not None:
        p = v["velocity_pressure"] * v["gust_factor"] * v["force_coefficient"]
        force = p * (gross - v["opening_area"])
        out |= {
            "force": force,
            "pressure": p,
            "torsion": force * 0.2 * width,
            "base_moment": force * (gap + height / 2.0),
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind force on solid signs and freestanding walls (ASCE 7-02)",
        version="1.0.0",
        summary="Wind force, eccentric case and base moment of a solid sign or freestanding wall to ASCE 7-02, with the check for solid or open sign and for ground level that selects the column of Figure 6-20.",
        keywords=(
            "ASCE 7-02",
            "solid sign wind load",
            "freestanding wall wind",
            "billboard wind force",
            "eccentricity 0.2 width",
            "force coefficient Cf",
            "美标风荷载",
            "标志牌风荷载",
            "独立墙风荷载",
            "广告牌",
        ),
        inputs=(
            Param(
                "width",
                "Horizontal dimension of the sign or wall.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Vertical dimension of the sign or wall.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clearance",
                "Height of the lower edge above the ground.",
                unit="m",
                symbol="h_c",
                default=0.0,
                default_reason="The wall stands on the ground.",
                hard_min=0.0,
            ),
            Param(
                "opening_area",
                "Area of openings in the sign.",
                unit="m^2",
                symbol="A_o",
                default=0.0,
                default_reason="No openings.",
                hard_min=0.0,
            ),
            Param(
                "velocity_pressure",
                "Velocity pressure at the centre of the area (mechanical/L-2007).",
                unit="kN/m^2",
                symbol="q_z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gust_factor",
                "Gust effect factor (mechanical/L-2008 or L-2009).",
                symbol="G",
                default=0.85,
                default_reason="Value of 6.5.8.1 for rigid structures.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "force_coefficient",
                "Force coefficient from Figure 6-20 for the ratio in the result; leave out to get the ratio first.",
                symbol="C_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("force", "Wind force normal to the sign.", "kN", "F"),
            Output("torsion", "Torsional moment of the eccentric case.", "kN*m", "T"),
            Output("base_moment", "Moment about the ground.", "kN*m", "M"),
            Output("pressure", "Wind force per area.", "kN/m^2", "p"),
            Output("figure_ratio", "Ratio to enter Figure 6-20 with.", "1", "ratio"),
            Output(
                "eccentricity", "Distance of the force from the centre in the second case, to either side.", "m", "e"
            ),
            Output("at_ground_level", "1 when the sign counts as at ground level, otherwise 0.", "1", "ground"),
        ),
        formulas=(
            "F = q_z G C_f A_f, A_f = B s − A_o",
            "ground level when h_c < 0.25 s: ratio = s/B; otherwise ratio = max(B, s)/min(B, s)",
            "e = 0.2 B, T = F e",
            "M = F (h_c + s/2)",
            "solid sign: A_o < 0.3 B s",
        ),
        assumptions=("The sign is a vertical rectangle and the openings are spread evenly.",),
        limitations=(
            "C_f is an input, because it comes from a table of the standard.",
            "The force must reach the minimum of mechanical/L-2108.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.5.13, Eq. 6-25, Figure 6-20 notes 1 to 5",
                "Force equation, solid sign limit, ground level rule and eccentric case.",
            ),
        ),
        related=(
            "mechanical/L-2007",
            "mechanical/L-2008",
            "mechanical/L-2108",
        ),
        formula=_formula,
    )
)
