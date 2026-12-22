"""mechanical/L-3311 — divergence and flutter of plate-like structures, EN 1991-1-4 Annex E.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import DENSITY, en1991_1_4, length

CALC_ID = "mechanical/L-3311"


def moment_slope(ratio: float) -> float:
    """dc_M/dθ about the geometric centre of a rectangle, equation printed in Figure E.6 (b/d up to 0.25)."""
    return -6.3 * ratio**2 - 0.38 * ratio + 1.6


def _formula(v, ctx):
    b, d = v["thickness"], v["depth"]
    ratio = b / d
    centred = abs(v["torsion_centre_ratio"] - 0.5) < 1e-9
    slope = v["moment_slope"]
    if slope is None:
        if ratio > 0.25 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: b/d = {ratio:.3g} is above 0.25, the end of Figure E.6; such a section is not prone to "
                "divergence or flutter by E.4.2.",
                hint="No divergence check is needed, or give moment_slope yourself.",
            )
        if not centred:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: Figure E.6 holds for torsion about the geometric centre; give moment_slope for a torsional "
                "centre elsewhere.",
                hint="Find dc_M/dθ about your torsional centre from tests or literature.",
            )
        slope = moment_slope(ratio)
    criteria = (
        ratio < 0.25,
        v["torsion_centre_ratio"] >= 0.25,
        v["torsional_frequency"] < 2.0 * v["bending_frequency"],
    )
    velocity = math.sqrt(2.0 * 1000.0 * v["torsional_stiffness"] / (v["air_density"] * d**2 * slope))
    use = 2.0 * v["mean_velocity"] / velocity
    if all(criteria):
        ctx.warn(
            "prone_to_flutter",
            "All three criteria of E.4.2 are met: the structure is prone to divergence or flutter. The code recommends "
            "specialist advice; this check covers divergence only.",
        )
        if use >= 1.0:
            ctx.warn("divergence", "v_div does not exceed 2 v_m: divergence is possible at the design wind velocity.")
    return {
        "divergence_velocity": velocity,
        "utilization": use,
        "criteria_met": float(sum(criteria)),
        "moment_slope_used": slope,
        "thickness_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Divergence velocity of plate-like structures (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Critical wind velocity for torsional divergence of signboards, canopies and other plate-like structures by "
            "EN 1991-1-4 Annex E.4, the check v_div > 2 v_m, and the three criteria that decide whether the structure "
            "is prone to divergence or flutter at all."
        ),
        keywords=(
            "EN 1991-1-4",
            "divergence",
            "flutter",
            "plate-like structure",
            "torsional instability",
            "signboard",
            "发散风速",
            "颤振判别",
            "扭转发散",
            "板式结构",
        ),  # fmt: skip
        inputs=(
            length("thickness", "Thickness b of the plate-like section.", "b"),
            length("depth", "Depth d along the wind (chord), normal to the torsional axis.", "d"),
            Param(
                "torsional_stiffness",
                "Torsional stiffness per unit length: moment per metre for one radian.",
                unit="kN*m/m",
                symbol="k_θ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mean_velocity",
                "Mean wind velocity at the reference height z_s.",
                unit="m/s",
                symbol="v_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "torsional_frequency",
                "Lowest natural frequency in torsion.",
                unit="Hz",
                symbol="n_θ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_frequency",
                "Lowest natural frequency in translation.",
                unit="Hz",
                symbol="n_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "torsion_centre_ratio",
                "Distance of the torsional centre from the windward edge over d: 0.5 centre, 1 downwind edge.",
                symbol="x_t/d",
                hard_min=0.0,
                hard_max=1.0,
                default=0.5,
                default_reason="Centrally supported plate, the case of Figure E.6.",
            ),
            Param(
                "moment_slope",
                "Rate of change of the moment coefficient per radian about the torsional centre, when it is not a "
                "rectangle turning about its centre.",
                symbol="dc_M/dθ",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            DENSITY,
        ),
        outputs=(
            Output("divergence_velocity", "Critical wind velocity for divergence.", "m/s", "v_div"),
            Output("utilization", "2 v_m over v_div; must stay below 1.", "1", "2 v_m/v_div"),
            Output(
                "criteria_met", "Criteria of E.4.2 that are met; 3 means prone to divergence or flutter.", "1", "n_c"
            ),
            Output("moment_slope_used", "Rate of change of the moment coefficient used.", "1", "c_M'"),
            Output("thickness_ratio", "Thickness over depth.", "1", "b/d"),
        ),
        formulas=(
            "v_div = √[2 k_θ/(ρ d² dc_M/dθ)]",
            "dc_M/dθ = −6.3(b/d)² − 0.38 b/d + 1.6",
            "v_div > 2 v_m",
            "prone if b/d < 0.25, x_t ≥ d/4 and n_θ < 2 n_b",
        ),
        assumptions=("Wind normal to the torsional axis and in the plane of the plate.",),
        limitations=(
            "Divergence only; the flutter velocity needs specialist methods.",
            "The aerodynamic moment slope of Figure E.6 is for rectangles about their geometric centre.",
        ),
        sources=(
            en1991_1_4(
                "Annex E.4.2 and E.4.3, expressions (E.24) to (E.26), Figure E.6",
                "The equation of dc_M/dθ is the one printed in Figure E.6 of the A1:2010 edition.",
            ),
        ),
        related=("mechanical/L-3203", "mechanical/L-3309"),
        formula=_formula,
    )
)
