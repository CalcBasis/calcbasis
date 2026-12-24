"""mechanical/R-5003 — Shear strength of a concrete wall (JGJ 3)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    crushing,
    gb50010,
    jgj3,
    stirrup_strength,
    weak_concrete,
)
from ._wall import (
    EDGE_COVER,
    GAMMA,
    GEOMETRY,
    QUAKE,
    SCOPE_WALL,
    SLOPE,
    effective_length,
    shear_limit,
)

CALC_ID = "mechanical/R-5003"


def _formula(v, ctx):
    h0 = effective_length(v, CALC_ID)
    quake = v["earthquake"] == "yes"
    gamma = GAMMA if quake else 1.0
    fc, ft, _ = CONCRETE[v["concrete"]]
    b, h = v["thickness"], v["length"]
    share, push, ties = (0.4, 0.1, 0.8) if quake else (0.5, 0.13, 1.0)
    slope = min(max(v["shear_span_ratio"], 1.5), 2.2)
    limit = shear_limit(v["shear_span_ratio"], quake) * crushing(v["concrete"]) * fc * b * h0
    web = b * h
    part = web / (web + v["flange_area"])
    axial = v["force"] * 1000.0
    tension = v["axial_kind"] == "tension"
    counted = axial if tension else min(axial, 0.2 * fc * web)
    plain = share * ft * b * h0 / (slope - 0.5)
    help_ = push * counted * part / (slope - 0.5) * (-1.0 if tension else 1.0)
    fyh = stirrup_strength(v["bar_steel"])
    demand = gamma * v["shear"] * 1000.0
    needed = max(demand - max(plain + help_, 0.0), 0.0)
    area = v["layers"] * math.pi * v["bar_diameter"] ** 2 / 4.0
    result = {
        "concrete_share": plain / gamma / 1000.0,
        "axial_share": help_ / gamma / 1000.0,
        "section_limit": limit / gamma / 1000.0,
        "needed_steel": 1000.0 * needed / (ties * fyh * h0),
        "ratio_used": slope,
    }
    if needed > 0.0:
        result["largest_spacing"] = area * ties * fyh * h0 / needed
    spacing = v["spacing"] if v["spacing"] is not None else min(result.get("largest_spacing", 300.0), 300.0)
    steel = ties * fyh * area / spacing * h0
    strength = min(max(plain + help_, 0.0) + steel, limit)
    result.update(
        {
            "spacing_used": spacing,
            "steel_share": steel / gamma / 1000.0,
            "capacity": strength / gamma / 1000.0,
            "utilization": 100.0 * demand / strength,
            "steel_ratio": 100.0 * area / (b * spacing),
        }
    )
    if demand > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The shear force is above the limit of the section (7.2.7). More bars do not help, the wall must be thicker or longer.",
        )
    if steel < needed * (1.0 - 1e-9):
        ctx.warn("too_few_bars", "The horizontal bars are too few for this shear force.")
    if spacing > 300.0:
        ctx.warn("spacing", "The bars stand more than 300 mm apart (7.2.18).")
    weak_concrete(v["concrete"], v["bar_steel"], ctx)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a concrete wall (JGJ 3)",
        version="1.0.0",
        summary="Shear strength and horizontal bars of a concrete shear wall with axial compression or tension, with and without an earthquake, to JGJ 3, 7.2.7, 7.2.10 and 7.2.11.",
        keywords=(
            "shear wall",
            "wall shear strength",
            "horizontal bars",
            "web reinforcement",
            "剪力墙受剪",
            "斜截面受剪",
            "水平分布钢筋",
            "墙肢抗剪",
            "JGJ 3",
        ),
        inputs=(
            positive("shear", "Design shear force, with the factors of mechanical/R-5004.", "kN", "V"),
            not_negative(
                "force",
                "Axial force that acts at the same time. Take the smallest compression or the largest tension.",
                "kN",
                "N",
            ),
            Param(
                "axial_kind",
                "Compression helps, tension hurts.",
                kind="choice",
                choices=("compression", "tension"),
                default="compression",
                default_reason="the usual case",
            ),
            *GEOMETRY,
            EDGE_COVER,
            SLOPE,
            zero("flange_area", "Area of the flanges beside the wall itself.", "mm**2", "A_f", "a straight wall"),
            CONCRETE_GRADE,
            positive("bar_diameter", "Diameter of the horizontal bars.", "mm", "d"),
            Param(
                "layers",
                "Number of layers of bars over the thickness.",
                unit="1",
                symbol="n",
                default=2.0,
                default_reason="two faces",
                hard_min=1.0,
                hard_max=6.0,
            ),
            positive(
                "spacing",
                "Spacing of the horizontal bars. Left out: the largest that is enough, at most 300 mm.",
                "mm",
                "s",
                False,
            ),
            Param(
                "bar_steel",
                "Grade of the horizontal bars. At most 360 MPa count (GB/T 50010, 4.2.3).",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade",
            ),
            QUAKE,
        ),
        outputs=(
            Output("capacity", "Shear strength.", "kN", "V_u"),
            Output("utilization", "Shear force over strength.", "percent", "η"),
            Output("needed_steel", "Horizontal bars for each metre of height, by strength alone.", "mm**2/m", "a_n"),
            Output("largest_spacing", "Largest spacing by strength. Left out if no bars are needed.", "mm", "s_n"),
            Output("spacing_used", "Spacing that the strength is for.", "mm", "s_u"),
            Output("steel_ratio", "Ratio of the horizontal bars.", "percent", "ρ_sh"),
            Output("concrete_share", "Share of the concrete.", "kN", "V_c"),
            Output("axial_share", "Share of the axial force, negative for tension.", "kN", "V_N"),
            Output("steel_share", "Share of the horizontal bars.", "kN", "V_s"),
            Output("section_limit", "Largest shear force for this section.", "kN", "V_max"),
            Output("ratio_used", "Shear span ratio in the strength, between 1.5 and 2.2.", "1", "λ_u"),
        ),
        formulas=(
            "V_u = min(max(V_c + V_N, 0) + V_s, V_max), η = V/V_u",
            "V_c = 0.5·f_t·b_w·h_w0/(λ_u − 0.5), V_s = f_yh·A_sh·h_w0/s_u, A_sh = n·π·d²/4, h_w0 = h_w − a'_s",
            "V_N = ±0.13·N·A_w/A/(λ_u − 0.5), + for compression with N ≤ 0.2·f_c·b_w·h_w, − for tension; A_w = b_w·h_w, A = A_w + A_f",
            "V_max = 0.25·β_c·f_c·b_w·h_w0",
            "earthquake: 0.4 for 0.5, 0.1 for 0.13, 0.8·V_s for V_s, all over γ_RE = 0.85",
            "earthquake: V_max = k_s·β_c·f_c·b_w·h_w0/γ_RE, k_s = 0.20 for λ > 2.5, else 0.15",
            "λ_u = λ, but 1.5 ≤ λ_u ≤ 2.2",
            "a_n = (V − max(V_c + V_N, 0))/(f_yh·h_w0), s_n = A_sh/a_n",
        ),
        assumptions=("The horizontal bars cross every sloping crack and are anchored at the ends of the wall.",),
        limitations=(
            SCOPE_WALL,
            "Closer to the foot than half of h_w0, take the shear span ratio at half of h_w0 above the foot.",
            "The least ratio of the bars is not checked (mechanical/R-5105).",
        ),
        sources=(
            jgj3("7.2.7, 7.2.10, 7.2.11, 7.2.18", "Section limit and shear strength of walls."),
            gb50010("4.2.3, 6.3.1", "Strength of the bars for shear and factor for high strength concrete."),
        ),
        related=(
            "mechanical/R-5004",
            "mechanical/R-5105",
            "mechanical/R-5005",
        ),
        formula=_formula,
    )
)
