"""mechanical/S-6305 — layers of support balls and load on the grid of a fixed bed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import BED_SUPPORT, G, positive

CALC_ID = "mechanical/S-6305"


def _formula(v, ctx):
    growth = v["bottom_ball"] / v["particle_size"]
    layers = max(1, math.ceil(math.log(growth) / math.log(v["greatest_step"]) - 1e-9))
    step = growth ** (1.0 / layers)
    area = math.pi * (v["vessel_diameter"] / 1000.0) ** 2 / 4.0
    depth = layers * v["layer_depth"] / 1000.0
    bed = v["bed_density"] * v["bed_height"] * area * G
    balls = v["ball_density"] * depth * area * G
    push = v["pressure_drop"] * 1000.0 * area
    total = bed + balls + (push if v["flow_direction"] == "down" else -push)
    out = {
        "layers": float(layers),
        "size_step": step,
        "top_ball": v["particle_size"] * step,
        "support_depth": depth * 1000.0,
        "ball_mass": balls / G,
        "bed_mass": bed / G,
        "flow_force": push / 1000.0,
        "grid_load": total / 1000.0,
        "grid_pressure": total / area / 1000.0,
    }
    if v["grid_opening"] is not None and v["grid_opening"] >= v["bottom_ball"]:
        ctx.warn("balls_fall_through", "The balls of the lowest layer fall through the openings of the grid.")
    if v["layer_depth"] < 100.0 * (1.0 - 1e-9):
        ctx.warn("thin_layer", "Layers of support balls should be at least 100 mm deep.")
    if total < 0.0:
        ctx.warn("bed_lifts", "The flow pushes up more than bed and balls weigh; the bed starts to move.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Support balls under a fixed bed and load on the grid",
        version="1.0.0",
        summary=(
            "Number and size of the layers of support balls between a catalyst or adsorbent and its grid, their "
            "depth and mass, and the load on the grid from bed, balls and pressure loss."
        ),
        keywords=(
            "catalyst bed support",
            "ceramic support balls",
            "inert balls layers",
            "support grid load",
            "ball grading reactor",
            "catalyst support grid",
            "瓷球",
            "瓷球级配",
            "催化剂床层支承",
            "格栅载荷",
            "支承栅板",
            "惰性瓷球",
        ),
        inputs=(
            positive(
                "particle_size",
                "Size of the smallest catalyst or adsorbent particle that has to stay in the bed.",
                "mm",
                "d_p",
            ),
            positive(
                "bottom_ball",
                "Diameter of the balls of the lowest layer, larger than the openings of the grid.",
                "mm",
                "d_b",
            ),
            Param(
                "greatest_step",
                "Greatest size ratio between two neighbouring layers.",
                unit="1",
                symbol="r_m",
                hard_min=1.1,
                hard_max=4.0,
                required=False,
                default=2.0,
                default_reason="rule of the source",
            ),
            positive(
                "layer_depth",
                "Depth of each layer of balls.",
                "mm",
                "h",
                required=False,
                default=100,
                default_reason="least depth in the source",
            ),
            positive("vessel_diameter", "Inside diameter of the vessel.", "mm", "D"),
            positive("bed_height", "Height of the catalyst or adsorbent.", "m", "H"),
            positive(
                "bed_density",
                "Bulk density of the bed; for liquids and trickle beds with the liquid in it.",
                "kg/m**3",
                "ρ_b",
            ),
            positive("ball_density", "Bulk density of the ball layers, from the maker.", "kg/m**3", "ρ_k"),
            Param(
                "pressure_drop",
                "Pressure loss of bed and balls, at the end of the run.",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
            ),
            Param(
                "flow_direction",
                "Direction of the flow. down presses the bed on the grid, up takes load off.",
                kind="choice",
                choices=("down", "up"),
                required=False,
                default="down",
                default_reason="usual for fixed beds",
            ),
            positive("grid_opening", "Opening of the grid or its screen.", "mm", "s", required=False),
        ),
        checks=(
            Check(
                "ball_larger",
                "hard",
                "The lowest balls must be larger than the particles of the bed.",
                lambda v: v["bottom_ball"] > v["particle_size"],
                hint="Without a difference no layers are needed.",
            ),
        ),
        outputs=(
            Output("layers", "Number of layers of balls.", "1", "n"),
            Output("size_step", "Size ratio from layer to layer.", "1", "r"),
            Output("top_ball", "Diameter of the balls right under the bed.", "mm", "d_t"),
            Output("support_depth", "Depth of all layers.", "mm", "H_k"),
            Output("ball_mass", "Mass of the balls.", "kg", "m_k"),
            Output("bed_mass", "Mass of the bed.", "kg", "m_b"),
            Output("flow_force", "Force of the flow on bed and balls.", "kN", "F_p"),
            Output("grid_load", "Load on the grid.", "kN", "F"),
            Output("grid_pressure", "Load per area of the grid.", "kPa", "q"),
        ),
        formulas=(
            "n = ln(d_b/d_p)/ln(r_m), rounded up",
            "r = (d_b/d_p)^(1/n), d_t = r·d_p",
            "H_k = n·h, A = π·D²/4",
            "m_b = ρ_b·H·A, m_k = ρ_k·H_k·A",
            "F_p = Δp·A, F = g·(m_b + m_k) ± F_p",
            "q = F/A",
        ),
        assumptions=(
            ("Every layer grows by the same ratio. In practice take the next standard sizes and keep the ratio."),
            ("The walls carry nothing, which is on the safe side for the grid."),
        ),
        limitations=(
            (
                "The rule of a ratio of at most two is given for balls; here it also counts from the bed to the "
                "first layer."
            ),
            ("The strength of balls and particles under this load comes from the maker."),
            ("The strength of the grid and its beams is not checked."),
        ),
        sources=(BED_SUPPORT,),
        related=(
            "mechanical/S-6301",
            "mechanical/S-6304",
            "mechanical/S-6306",
        ),
        formula=_formula,
    )
)
