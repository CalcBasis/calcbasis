"""mechanical/Y-7006 — tapered sprue: flow, areas and Reynolds number."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, HYDRAULICS, NPTEL_CAST

CALC_ID = "mechanical/Y-7006"


def _formula(v, ctx):
    flow = v["poured_mass"] / v["metal_density"] / v["pouring_time"]  # m³/s
    head, total = v["basin_depth"] / 1000.0, (v["basin_depth"] + v["sprue_height"]) / 1000.0
    top = v["discharge_factor"] * math.sqrt(2.0 * GRAVITY * head)
    foot = v["discharge_factor"] * math.sqrt(2.0 * GRAVITY * total)
    areas = [1e6 * flow / speed for speed in (top, foot)]
    sizes = [math.sqrt(4.0 * area / math.pi) for area in areas]
    reynolds = 0.0
    if v["viscosity"] is not None:
        reynolds = 1000.0 * foot * sizes[1] / v["viscosity"]
        if reynolds > 2000.0:
            ctx.warn(
                "turbulent", "The flow at the foot is turbulent (Re above 2000); calm it in a well and the runner."
            )
    return {
        "flow": 1000.0 * flow,
        "top_speed": top,
        "foot_speed": foot,
        "top_area": areas[0],
        "foot_area": areas[1],
        "top_diameter": sizes[0],
        "foot_diameter": sizes[1],
        "area_ratio": areas[0] / areas[1],
        "reynolds": reynolds,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tapered sprue: flow, areas and Reynolds number",
        version="1.0.0",
        summary="Speed of the metal at the top and the foot of a sprue, the areas that keep it full, the taper and the Reynolds number at the foot.",
        keywords=(
            "sprue",
            "sprue taper",
            "pouring speed",
            "gating",
            "Reynolds number",
            "直浇道",
            "浇道锥度",
            "浇注速度",
            "雷诺数",
        ),
        inputs=(
            Param(
                "poured_mass",
                "Mass of metal poured into the mould.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("pouring_time", "Time to fill.", unit="s", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "metal_density",
                "Density of the liquid metal.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "basin_depth",
                "Depth of metal in the pouring basin over the top of the sprue.",
                unit="mm",
                symbol="h_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sprue_height", "Height of the sprue.", unit="mm", symbol="h_s", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "discharge_factor",
                "Real speed over speed without losses.",
                symbol="c",
                required=False,
                default=1.0,
                default_reason="no losses",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "viscosity",
                "Kinematic viscosity of the metal.",
                unit="mm**2/s",
                symbol="ν",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("flow", "Flow of metal.", "L/s", "Q"),
            Output("top_speed", "Speed at the top of the sprue.", "m/s", "v_t"),
            Output("foot_speed", "Speed at the foot.", "m/s", "v_f"),
            Output("top_area", "Area at the top.", "mm**2", "A_t"),
            Output("foot_area", "Area at the foot.", "mm**2", "A_f"),
            Output("top_diameter", "Diameter at the top.", "mm", "D_t"),
            Output("foot_diameter", "Diameter at the foot.", "mm", "D_f"),
            Output("area_ratio", "Area at the top over area at the foot.", "1", "R_A"),
            Output("reynolds", "Reynolds number at the foot; zero without a viscosity.", "1", "Re"),
        ),
        formulas=(
            "Q = m/(ρ·t)",
            "v_t = c·√(2·g·h_b), v_f = c·√(2·g·(h_b + h_s))",
            "A = Q/v, R_A = √((h_b + h_s)/h_b)",
            "Re = v_f·D_f/ν",
        ),
        assumptions=(
            "The basin is kept full and the metal leaves the foot against the pressure of the air.",
            "The loss factor is the same at the top and at the foot.",
        ),
        limitations=(
            "A sprue in practice is made with straight sides, a little wider than the curve of a free jet.",
            "Nearly every real sprue runs in the turbulent range; the number shows how strongly.",
            "If the runner chokes the flow, the sprue foot must be larger than given here.",
        ),
        sources=(
            HYDRAULICS,
            NPTEL_CAST,
        ),
        related=(
            "mechanical/Y-7007",
            "mechanical/Y-7012",
        ),
        formula=_formula,
    )
)
