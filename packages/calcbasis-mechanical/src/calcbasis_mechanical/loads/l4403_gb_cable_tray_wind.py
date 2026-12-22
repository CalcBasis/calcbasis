"""mechanical/L-4403 — wind load on cable trays on a pipe rack, GB 51006-2014 7.4.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb51006 import CONDITIONS, design_pressure, gb51006

CALC_ID = "mechanical/L-4403"


def _formula(v, ctx):
    pressure = design_pressure(v, ctx) * v["height_factor"]
    depth = v["tray_height"] / 1000.0
    if v["arrangement"] == "single_layer":
        depth += 0.1 * v["beam_length"]
    area = depth * v["bent_spacing"]
    return {
        "tray_force": 1.3 * pressure * area,
        "tray_area": area,
        "force_per_length": 1.3 * pressure * depth,
        "design_pressure": pressure / v["height_factor"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on cable trays on a pipe rack (GB 51006)",
        version="1.0.0",
        summary="Wind force across a single layer of cable trays or a stacked cable rack between two pipe rack frames to GB 51006-2014.",
        keywords=(
            "GB 51006",
            "cable tray wind load",
            "cable ladder",
            "cable rack",
            "tray height plus 10 % of beam length",
            "电缆桥架风荷载",
            "电缆槽盒",
            "桥架挡风面积",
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
                "arrangement",
                "One layer of trays side by side, or trays stacked in a rack.",
                kind="choice",
                choices=("single_layer", "stacked"),
            ),
            Param(
                "tray_height",
                "Height of the tray in a single layer, or total height of the stacked rack.",
                unit="mm",
                symbol="h_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10000.0,
            ),
            Param(
                "beam_length",
                "Length of the beam that carries the layer; it counts only for a single layer.",
                unit="m",
                symbol="L_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "bent_spacing",
                "Spacing of the rack frames.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
        ),
        outputs=(
            Output("tray_force", "Wind force on one frame.", "kN", "F_t"),
            Output("tray_area", "Wind area for one frame.", "m^2", "A_t"),
            Output("force_per_length", "Wind force per length of tray.", "kN/m", "f_t"),
            Output("design_pressure", "Basic wind pressure used.", "kN/m^2", "w_d"),
        ),
        formulas=(
            "Single layer: A_t = (h_t + 0.1 L_b) s",
            "Stacked: A_t = h_t s",
            "F_t = 1.3 μ_z w_d A_t, f_t = F_t/s",
            "w_d = max(w_0, 0.35) in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane (kN/m²)",
        ),
        assumptions=("Wind along the trays is left out.",),
        limitations=("The stacked rack counts with its full outline, without openings.",),
        sources=(
            gb51006("7.4.4", "Wind area of cable trays and shape coefficient 1.3."),
            gb51006(
                "7.4.1",
                "Basic wind pressure at least 0.35 kN/m² in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane.",
            ),
        ),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4003",
            "mechanical/L-4402",
        ),
        formula=_formula,
    )
)
