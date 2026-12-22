"""mechanical/L-4402 — wind load on the pipes of a pipe rack, GB 51006-2014 7.4.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb51006 import CONDITIONS, design_pressure, gb51006

CALC_ID = "mechanical/L-4402"


def _formula(v, ctx):
    pressure = design_pressure(v, ctx) * v["height_factor"]
    depth = (v["largest_diameter"] + 2.0 * v["insulation"]) / 1000.0 + 0.1 * v["beam_length"]
    area = depth * v["bent_spacing"]
    out = {
        "pipe_force": 0.7 * pressure * area,
        "pipe_area": area,
        "effective_depth": depth,
        "design_pressure": pressure / v["height_factor"],
    }
    if v["riser_height"] is not None:
        out["riser_area"] = 0.9 * v["beam_length"] * v["riser_height"]
        out["riser_force"] = 1.3 * pressure * out["riser_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on the pipes of a pipe rack (GB 51006)",
        version="1.0.0",
        summary="Wind force on the pipes of one pipe rack level to GB 51006-2014, from the largest pipe plus 10 % of the beam length, and the longitudinal force on groups of vertical bends.",
        keywords=(
            "GB 51006",
            "pipe rack wind load",
            "pipeway",
            "largest pipe diameter plus 10 % of rack width",
            "tributary length",
            "vertical bends",
            "管架风荷载",
            "管道挡风面积",
            "管廊风荷载",
            "竖向弯管",
        ),
        inputs=(
            Param(
                "basic_wind_pressure",
                "Basic wind pressure of the site (mechanical/L-4001).",
                unit="kN/m^2",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "height_factor",
                "Height factor of the wind pressure at the level (mechanical/L-4003).",
                symbol="μ_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "condition",
                "Load condition; the water test uses 0.15 and work with an outdoor crane 0.30 kN/m² instead of the site pressure.",
                kind="choice",
                choices=CONDITIONS,
                default="operation",
                default_reason="Normal operation.",
            ),
            Param(
                "largest_diameter",
                "Outside diameter of the largest pipe of the level.",
                unit="mm",
                symbol="D_max",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5000.0,
            ),
            Param(
                "insulation",
                "Thickness of the insulation.",
                unit="mm",
                symbol="t_i",
                default=0.0,
                default_reason="Not insulated.",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "beam_length",
                "Length of the rack beam across the pipes.",
                unit="m",
                symbol="L_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "bent_spacing",
                "Spacing of the rack frames along the pipes.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "riser_height",
                "Height of a group of vertical bends, where the pipes change level.",
                unit="m",
                symbol="h_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pipe_force", "Wind force across the pipes on one frame.", "kN", "F_p"),
            Output("pipe_area", "Wind area of the pipes for one frame.", "m^2", "A_p"),
            Output("effective_depth", "Depth of the area.", "m", "d_e"),
            Output("design_pressure", "Basic wind pressure used.", "kN/m^2", "w_d"),
            Output("riser_force", "Longitudinal force on one group of vertical bends.", "kN", "F_r"),
            Output("riser_area", "Wind area of the vertical bends.", "m^2", "A_v"),
        ),
        formulas=(
            "d_e = D_max + 2 t_i + 0.1 L_b",
            "A_p = d_e s, F_p = 0.7 μ_z w_d A_p",
            "A_v = 0.9 L_b h_r, F_r = 1.3 μ_z w_d A_v",
            "w_d = max(w_0, 0.35) in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane (kN/m²)",
        ),
        assumptions=(
            "Pipe racks need no vibration factor, and wind along straight pipes is left out (7.4.4).",
            "The rule follows the ASCE guide for petrochemical facilities, as the commentary says.",
        ),
        limitations=(
            "The wind on the rack columns, beams, ladders and handrails comes on top (mechanical/L-4408), as does that on cable trays (mechanical/L-4403).",
            "Groups of vertical bends do not shield each other.",
        ),
        sources=(
            gb51006("7.4.4", "Pipe area, shape coefficients 0.7 and 1.3 and the rule for vertical bends."),
            gb51006(
                "7.4.1",
                "Basic wind pressure at least 0.35 kN/m² in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane.",
            ),
        ),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4003",
            "mechanical/L-4403",
            "mechanical/L-4408",
        ),
        formula=_formula,
    )
)
