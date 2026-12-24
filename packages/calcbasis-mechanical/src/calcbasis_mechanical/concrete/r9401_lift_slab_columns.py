"""mechanical/R-9401 — Lift slab: stability of the columns while lifting (GB/T 50130)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE_GRADE,
    modulus_of_concrete,
    need_together,
)
from ._flat_slab import SCOPE_LIFT, gb50130
from ._prestress import (
    interpolate,
)

CALC_ID = "mechanical/R-9401"
# share of the stiffness that works, by the eccentricity over the depth of the column (Table 4.2.9)
SOFTENING = (
    (0.05, 0.776),
    (0.10, 0.715),
    (0.15, 0.668),
    (0.20, 0.631),
    (0.25, 0.601),
    (0.30, 0.577),
    (0.35, 0.555),
    (0.40, 0.538),
    (0.50, 0.509),
    (0.60, 0.488),
    (0.70, 0.471),
    (0.80, 0.459),
    (0.90, 0.447),
    (1.00, 0.440),
)
LOAD_FACTOR = 1.10  # factor of 4.2.9 for the load


def parked(place):
    """Share of the weight of a slab that hangs at this part of the height (4.2.13, equation 2)."""
    return place - math.sin(math.pi * place) / math.pi


def lifted(place):
    """The same for the slab that moves up now (equation 3). It hangs from the top of the column."""
    return 1.0 if place >= 1.0 else 1.0 - 0.75 * math.cos(math.pi * place / 2.0) ** 2 / (1.0 - place)


def _formula(v, ctx):
    spacing = v["slab_spacing"]
    count = round(v["parked_slabs"])
    levels = [v["first_slab"] + spacing * i for i in range(count)]
    lifting = need_together(
        CALC_ID,
        "All three belong to a slab on its way up.",
        lifted_weight=v["lifted_weight"],
        lifted_height=v["lifted_height"],
        jack_height=v["jack_height"],
    )
    if count == 0 and not lifting:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: there is no slab on the columns.",
            hint="Give parked_slabs, or the slab that is lifted.",
        )
    high = v["jack_height"] if lifting else levels[-1]
    if (
        high > v["column_height"] * (1.0 + 1e-9)
        or (levels and levels[-1] > high * (1.0 + 1e-9))
        or (lifting and v["lifted_height"] > high)
    ):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a slab lies above the columns or above the jacks.",
            hint="lifted_height and the parked slabs must be below jack_height, and jack_height below column_height.",
        )
    number = round(v["columns"])
    own = v["own_factor"] * v["unit_weight"] * v["column_width"] * v["column_depth"] / 1e6 * number
    whole = v["column_height"]
    column = 0.315 * own * whole * (whole / high) ** 2
    slabs = v["slab_weight"] * math.fsum(parked(z / high) for z in levels)
    moving = v["lifted_weight"] * lifted(v["lifted_height"] / high) if lifting else 0.0
    load = slabs + moving + column + v["jack_weight"]
    moment = (
        v["slab_wind"] * math.fsum(levels)
        + v["column_wind"] * whole**2 / 2.0
        + v["slab_weight"] * math.fsum(levels) / 1000.0
    )
    total = v["slab_weight"] * count + own * whole + v["jack_weight"]
    if lifting:
        moment += v["lifted_wind"] * high + v["lifted_weight"] * high / 1000.0
        total += v["lifted_weight"]
    offset = 1000.0 * moment / total
    soft = interpolate(SOFTENING, offset / v["column_depth"])
    stiff = number * modulus_of_concrete(v["concrete"]) * v["column_width"] * v["column_depth"] ** 3 / 12.0
    limit = math.pi**2 * soft * v["taper_factor"] * stiff / (2000.0 * high) ** 2 / 1000.0
    share = LOAD_FACTOR * load / limit
    if share >= 1.0:
        raise CalcError(
            "no_solution",
            f"{CALC_ID}: the columns buckle: the load is {100.0 * share:.4g} % of what they can hold.",
            hint="Change the order of lifting, cast lower joints first or use larger columns.",
        )
    growth = 1.0 / (1.0 - share)
    if growth > 3.0 * (1.0 + 1e-9):
        ctx.warn("not_stable_enough", "The factor η is above 3. Change the order of lifting, or use larger columns.")
    return {
        "growth_factor": growth,
        "utilization": 100.0 * growth / 3.0,
        "converted_load": load,
        "buckling_load": limit,
        "column_part": column,
        "buckling_length": 2.0 * high,
        "eccentricity": offset,
        "stiffness_share": soft,
        "moment": moment,
        "design_moment": growth * moment,
        "column_moment": growth * moment / number,
        "column_force": total / number,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Lift slab: stability of the columns while lifting (GB/T 50130)",
        version="1.0.0",
        summary="Stability of all columns of a lifting unit together, with the slabs parked on them and one slab on its way up, to GB/T 50130, 4.2.9 to 4.2.14.",
        keywords=(
            "lift slab",
            "column stability",
            "lifting stage",
            "group of columns",
            "second order",
            "eccentricity",
            "jack",
            "GB/T 50130",
            "升板结构",
            "群柱稳定",
            "提升阶段",
            "等代悬臂柱",
            "偏心距增大系数",
        ),
        inputs=(
            Param(
                "columns",
                "Number of columns in the lifting unit.",
                unit="1",
                symbol="n_c",
                whole=True,
                hard_min=1,
                hard_max=200,
            ),
            positive("column_width", "Side of a column across the direction to check.", "mm", "b"),
            positive("column_depth", "Side of a column along this direction.", "mm", "h_c"),
            CONCRETE_GRADE,
            positive("column_height", "Height of the columns above their base.", "m", "H_c"),
            Param(
                "unit_weight",
                "Unit weight of the columns.",
                unit="kN/m**3",
                symbol="γ_c",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "own_factor",
                "Load factor for the weight of the columns.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "parked_slabs",
                "Number of slabs that are parked on the columns.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=0,
                hard_max=60,
            ),
            Param(
                "first_slab",
                "Height of the lowest parked slab above the base.",
                unit="m",
                symbol="H_1l",
                default=4.0,
                default_reason="a usual storey",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slab_spacing",
                "Distance between parked slabs.",
                unit="m",
                symbol="h_s",
                default=4.0,
                default_reason="a usual storey",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            not_negative("slab_weight", "Design weight of one parked slab of the unit, with loads.", "kN", "G_0i"),
            not_negative("slab_wind", "Design wind force at each parked slab.", "kN", "W_i"),
            not_negative("column_wind", "Design wind load on all columns for each metre.", "kN/m", "w"),
            positive(
                "lifted_weight",
                "Design weight of the slab that moves up, without a dynamic factor.",
                "kN",
                "G_01",
                False,
            ),
            positive("lifted_height", "Height of this slab now.", "m", "H_l", False),
            positive("jack_height", "Height of the seat of the jacks.", "m", "H_j", False),
            Param(
                "lifted_wind",
                "Design wind force on this slab.",
                unit="kN",
                symbol="W_l",
                default=0.0,
                default_reason="no wind on it",
                hard_min=0.0,
            ),
            not_negative("jack_weight", "Design weight of all jacks on the columns.", "kN", "G_0"),
            Param(
                "taper_factor",
                "Factor for columns with a changing section (Appendix A of the standard).",
                unit="1",
                symbol="ξ",
                default=1.0,
                default_reason="the same section over the height",
                hard_min=0.05,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("growth_factor", "Factor for the growth of the moment. It must be 3 or less.", "1", "η"),
            Output("utilization", "η over 3.", "percent", "η/3"),
            Output("converted_load", "All weights moved to the highest seat.", "kN", "F_c"),
            Output("buckling_load", "Load at which all columns buckle together.", "kN", "F_cr"),
            Output("column_part", "Part of the columns themselves in F_c.", "kN", "G_0c"),
            Output("buckling_length", "Buckling length.", "m", "l_0"),
            Output("eccentricity", "Moment over the weight at the base.", "mm", "e_0"),
            Output("stiffness_share", "Part of the stiffness that works.", "1", "α_s"),
            Output("moment", "Moment at the base from wind and lean.", "kN*m", "M"),
            Output("design_moment", "This moment with its growth.", "kN*m", "M_d"),
            Output("column_moment", "Its share for one column.", "kN*m", "M_c"),
            Output("column_force", "Mean force of one column at the base.", "kN", "N_c"),
        ),
        formulas=(
            "l_0 = 2·H_nl, H_nl = H_j while lifting, else the height of the highest parked slab",
            "β = x − sin(π·x)/π, x = H_il/H_nl",
            "γ_1 = 1 − 0.75·cos²(π·x_1/2)/(1 − x_1), x_1 = H_l/H_nl",
            "G_0c = 0.315·g_01·H_c·(H_c/H_nl)²",
            "F_c = ΣG_0i·β_i + G_01·γ_1 + G_0c + G_0",
            "M = Σ(W_i·H_il) + w·H_c²/2 + Σ(G_0i·H_il)/1000",
            "e_0 = M/N, α_s from Table 4.2.9",
            "F_cr = π²·α_s·ξ·EI/l_0²",
            "η = 1/(1 − 1.10·F_c/F_cr) ≤ 3",
            "M_d = η·M",
        ),
        assumptions=(
            "The slabs tie all columns together, so they buckle as one. The slabs do not hold them against turning.",
            "The columns are equal, and no joint is cast yet.",
            "The parked slabs have the same weight and the same spacing.",
            "For the slab on its way up, its wind and lean count at the seat of the jacks (4.2.14).",
        ),
        limitations=(
            SCOPE_LIFT,
            "Check every step of the lifting, in both directions of the grid.",
            "Table 4.2.13-1 prints 0.132 at half the height. The equation of the standard gives 0.182, which also fits the values beside it. The page uses the equation.",
            "If lower joints are cast or a core holds the slabs, the buckling length is shorter (4.2.12). This page does not cover it.",
            "Wind is the wind of 10 years (4.2.8).",
            "Check the strength of the columns with M_c and N_c, and the slab in the lifting stage.",
        ),
        sources=(gb50130("4.2.7 to 4.2.14, Tables 4.2.9 and 4.2.13", "Stability of the group of columns."),),
        related=(
            "mechanical/R-3201",
            "mechanical/R-3202",
            "mechanical/R-4105",
        ),
        formula=_formula,
    )
)
