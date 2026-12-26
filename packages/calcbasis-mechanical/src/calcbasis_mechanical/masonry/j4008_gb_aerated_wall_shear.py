"""mechanical/J-4008 — seismic shear of an aerated concrete block wall (JGJ/T 17)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import jgj17, on_line, scope_error

CALC_ID = "mechanical/J-4008"


_STRESS = (
    (0.0, 0.80),
    (1.0, 1.00),
    (2.0, 1.16),
    (3.0, 1.29),
    (4.0, 1.41),
    (5.0, 1.53),
    (6.0, 1.63),
    (7.0, 1.73),
    (8.0, 1.82),
    (9.0, 1.91),
)  # Table 6.2.8


def _formula(v, ctx):
    ratio = v["vertical_stress"] / v["splitting_strength"]
    if ratio > 9.0 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            "the vertical stress is above 9 times the splitting strength, where the table ends.",
            "Use stronger blocks or a thicker wall.",
        )
    share = v["bar_ratio"]
    if 0.0 < share < 0.05 * (1.0 - 1e-9):
        ctx.warn("few_bars", "Bars below 0.05 % are not counted.")
        share = 0.0
    if share > 0.11 * (1.0 + 1e-9):
        ctx.warn("many_bars", "Only bars up to 0.11 % are counted.")
        share = 0.11
    factor, area = on_line(_STRESS, ratio), v["length"] * v["thickness"] / 1000.0
    plain = 0.53 * v["splitting_strength"] * factor * area
    capacity = plain + 0.53 * v["bar_strength"] * share / 100.0 * area
    use = v["shear_force"] / capacity
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The wall carries less than the design shear force.")
    return {
        "utilization": use,
        "capacity": capacity,
        "plain_capacity": plain,
        "stress_factor": factor,
        "stress_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic shear of an aerated concrete block wall (JGJ/T 17)",
        version="1.0.0",
        summary="Seismic shear resistance of a load-bearing wall of aerated concrete blocks from the splitting strength of the blocks, the vertical stress and the bars in the bed joints.",
        keywords=(
            "autoclaved aerated concrete",
            "AAC block wall",
            "seismic shear",
            "splitting strength",
            "bed joint bars",
            "加气混凝土砌块墙",
            "抗震受剪承载力",
            "劈拉强度",
            "水平配筋",
            "masonry",
            "砌体结构",
            "JGJ/T 17",
        ),
        inputs=(
            Param(
                "shear_force",
                "Design shear force with earthquake.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the wall.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "splitting_strength",
                "Design splitting strength of the load-bearing aerated concrete.",
                unit="MPa",
                symbol="f_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vertical_stress",
                "Mean vertical stress from the gravity load that acts with the earthquake.",
                unit="MPa",
                symbol="σ_0",
                hard_min=0.0,
            ),
            Param(
                "bar_ratio",
                "Level bars over the upright section of the wall, in percent. 0.05 to 0.11 count.",
                symbol="ρ",
                required=False,
                default=0.0,
                default_reason="no bars",
                hard_min=0.0,
            ),
            Param(
                "bar_strength",
                "Design strength of the bars.",
                unit="MPa",
                symbol="f_y",
                required=False,
                default=270.0,
                default_reason="HPB300",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("capacity", "Shear force that the wall carries.", "kN", "V_u"),
            Output("plain_capacity", "The same without bars.", "kN", "V_p"),
            Output("stress_factor", "Factor for the vertical stress.", "1", "ζ_t"),
            Output("stress_ratio", "Vertical stress over splitting strength.", "1", "r_σ"),
        ),
        formulas=("V ≤ 0.53·(f_t·ζ_t + f_y·ρ_s)·A/γ_RE, γ_RE = 1.0",),
        assumptions=(
            "γ_RE = 1.0 for all walls, as this code says.",
            "Straight lines between the values of the table.",
        ),
        limitations=(
            "Follows JGJ/T 17-2020. GB 55007-2021 goes first where the two differ.",
            "The equation comes from tests of a few dozen walls, which carried 1.55 times its values on average.",
            "Tie columns and ring beams of 6.3 are needed as well; they are not counted.",
        ),
        sources=(jgj17("6.2.8, Table 6.2.8", "Equation 6.2.8 and the factor for the vertical stress."),),
        related=(
            "mechanical/J-1009",
            "mechanical/J-2007",
            "mechanical/J-4004",
            "mechanical/J-4005",
        ),
        formula=_formula,
    )
)
