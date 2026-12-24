"""mechanical/R-9001 — Hoop bars and cracks of a round silo wall (GB 50077)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE_GRADE,
    STEEL,
    gb50010,
    need_together,
    strain_factor,
)
from ._silo import SCOPE_SILO, gb50077

CALC_ID = "mechanical/R-9001"


def _formula(v, ctx):
    diameter, t = v["diameter"], v["thickness"]
    pull = v["pressure"] * diameter / 2.0
    design = v["factor"] * pull
    fy, modulus = STEEL[v["steel"]][1:]
    needed = 1000.0 * design / fy
    least = v["least_share"] / 100.0 * 1000.0 * t
    advice = 10.0 * diameter + (100.0 if diameter < 30.0 else 50.0)
    result = {
        "hoop_force": pull,
        "design_force": design,
        "needed_bars": max(needed, least),
        "bars_for_force": needed,
        "least_bars": least,
        "advised_thickness": advice,
    }
    if t < 0.9 * advice:
        ctx.warn("thin_wall", "The wall is much thinner than the usual value of 3.3.2. Look at the cracks.")
    if need_together(
        CALC_ID,
        "Give both for the check of the bars, or leave both out.",
        bar_diameter=v["bar_diameter"],
        bar_spacing=v["bar_spacing"],
    ):
        d = v["bar_diameter"]
        area = v["layers"] * math.pi * d**2 / 4.0 * 1000.0 / v["bar_spacing"]
        stress = 1000.0 * v["long_share"] * pull / area
        ratio = max(area / (1000.0 * t), 0.01)
        psi = strain_factor(v["concrete"], ratio, stress)
        bond = 0.7 if v["steel"] == "HPB300" else 1.0
        cover = min(max(v["cover"], 20.0), 65.0)
        crack = 2.7 * psi * stress / modulus * (1.9 * cover + 0.08 * d / bond / ratio)
        result.update(
            {
                "bars": area,
                "utilization": 100.0 * result["needed_bars"] / area,
                "crack_width": crack,
                "bar_stress": stress,
                "strain_factor": psi,
            }
        )
        if area < result["needed_bars"] * (1.0 - 1e-9):
            ctx.warn("too_few_bars", "The hoop bars are below the area that is needed.")
        if crack > v["allowed_width"] * (1.0 + 1e-9):
            ctx.warn("crack_too_wide", "The cracks are wider than allowed. Use more or thinner bars.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Hoop bars and cracks of a round silo wall (GB 50077)",
        version="1.0.0",
        summary="Hoop tension in the wall of a round concrete silo, the hoop bars that it needs, the least ratio, and the crack width of the chosen bars, to GB 50077 and GB/T 50010.",
        keywords=(
            "silo wall",
            "hoop tension",
            "hoop reinforcement",
            "crack width",
            "axial tension",
            "circular bin",
            "筒仓仓壁",
            "环向拉力",
            "水平钢筋",
            "裂缝宽度",
            "圆形筒仓",
            "GB 50077",
        ),
        inputs=(
            positive(
                "pressure", "Side pressure of the goods at this level, characteristic value (R-9004).", "kPa", "p_h"
            ),
            positive("diameter", "Inner diameter of the silo.", "m", "d_n"),
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            CONCRETE_GRADE,
            BARS,
            Param(
                "factor",
                "Partial factor of the stored goods.",
                unit="1",
                symbol="γ_Q",
                default=1.3,
                default_reason="GB 50077, 4.1.6",
                hard_min=1.0,
                hard_max=1.6,
            ),
            Param(
                "least_share",
                "Least ratio of all hoop bars.",
                unit="percent",
                symbol="ρ_min",
                default=0.3,
                default_reason="GB 50077, 6.1.7; 0.4 for silos with hot cement",
                hard_min=0.25,
                hard_max=1.0,
            ),
            positive("bar_diameter", "Diameter of the hoop bars.", "mm", "d", False),
            positive("bar_spacing", "Spacing of the hoop bars up the wall.", "mm", "s", False),
            Param(
                "layers",
                "Layers of hoop bars in the wall.",
                whole=True,
                unit="1",
                symbol="m",
                hard_min=1,
                default=2,
                default_reason="one layer near each face",
            ),
            Param(
                "cover",
                "Cover of the hoop bars.",
                unit="mm",
                symbol="c",
                default=30.0,
                default_reason="usual for outer walls",
                hard_min=10.0,
                hard_max=100.0,
            ),
            Param(
                "long_share",
                "Part of the pressure that lasts, for the cracks.",
                unit="1",
                symbol="ψ_q",
                default=1.0,
                default_reason="the goods stay for a long time",
                hard_min=0.3,
                hard_max=1.0,
            ),
            Param(
                "allowed_width",
                "Largest crack width allowed.",
                unit="mm",
                symbol="w_lim",
                default=0.2,
                default_reason="GB 50077, 5.1.5; 0.3 in very dry regions",
                hard_min=0.05,
                hard_max=0.3,
            ),
        ),
        outputs=(
            Output("needed_bars", "Hoop bars per metre of height that are needed.", "mm**2", "A_n"),
            Output("utilization", "Needed over chosen bars.", "percent", "η"),
            Output("crack_width", "Largest crack width.", "mm", "w_max"),
            Output("hoop_force", "Hoop tension per metre of height, characteristic value.", "kN/m", "N_k"),
            Output("design_force", "Hoop tension per metre of height, design value.", "kN/m", "N_d"),
            Output("bars_for_force", "Bars for the tension alone.", "mm**2", "A_N"),
            Output("least_bars", "Bars from the least ratio.", "mm**2", "A_min"),
            Output("bars", "Chosen bars per metre of height.", "mm**2", "A_s"),
            Output("bar_stress", "Stress of the bars in use.", "MPa", "σ_s"),
            Output("strain_factor", "Factor for the concrete between the cracks.", "1", "ψ"),
            Output("advised_thickness", "Usual wall thickness for this diameter.", "mm", "t_a"),
        ),
        formulas=(
            "N_k = p_h·d_n/2, N_d = γ_Q·N_k",
            "A_n = max(N_d/f_y, ρ_min·t)",
            "w_max = 2.7·ψ·σ_s/E_s·(1.9·c + 0.08·d/(ν·ρ_te)), 20 ≤ c ≤ 65 mm, ν = 1, plain bars 0.7",
            "σ_s = ψ_q·N_k/A_s, ρ_te = A_s/t ≥ 0.01",
            "ψ = 1.1 − 0.65·f_tk/(ρ_te·σ_s), 0.2 ≤ ψ ≤ 1",
            "t_a = d_n/100 + 100 mm, from 30 m on d_n/100 + 50 mm",
        ),
        assumptions=("The wall is a thin ring. The hoop bars carry all of the tension.",),
        limitations=(
            SCOPE_SILO,
            "At the bottom the floor holds the wall, so the wall bends there (5.2.1). That moment is not included.",
            "Heat in the goods adds tension at the outer face (5.1 and 6.1.7).",
            "Silos with tendons follow 5.3 of the code.",
            "Joined cells of a group also get moments where they meet (appendix G).",
        ),
        sources=(
            gb50077("3.3.2, 4.1.6, 5.1.5, 5.2.1 and 6.1.7", "Wall thickness, factors, crack limits and least bars."),
            gb50010("6.2.22 and 7.1.2", "Axial tension and crack width."),
        ),
        related=(
            "mechanical/R-9004",
            "mechanical/R-9002",
            "mechanical/R-9101",
        ),
        formula=_formula,
    )
)
