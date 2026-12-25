"""mechanical/C-6808 — Steel piles: local buckling and corrosion (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj94, positive, zero
from ._piles import SCOPE

CALC_ID = "mechanical/C-6808"

_RATES = {"above_ground": 0.1, "above_water": 0.05, "below_water": 0.03, "changing_water": 0.3}
_NEEDS = {"pipe": ("diameter", "wall"), "h_section": ("depth", "flange_width", "web", "flange")}


def _formula(v, ctx):
    kind = v["section"]
    lost = [n for n in _NEEDS[kind] if v[n] is None]
    if lost:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the section {kind} also needs {', '.join(lost)}.", hint="All sizes are in mm."
        )
    extra = [n for k, names in _NEEDS.items() if k != kind for n in names if v[n] is not None]
    if extra:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {', '.join(extra)} does not belong to a {kind}.",
            hint="Leave it out, or change section.",
        )
    rate = v["corrosion_rate"] if v["corrosion_rate"] is not None else _RATES[v["surroundings"]]
    face = rate * max(v["years"] - v["protected_years"], 0.0)
    strength, modulus = v["steel_strength"], v["steel_modulus"]
    result = {}
    if kind == "pipe":
        d, t = v["diameter"], v["wall"]
        if 2.0 * t >= d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: two walls of {t:g} mm do not fit into {d:g} mm.",
                hint="Give the wall thickness, not the inner diameter.",
            )
        left = t - face * (2.0 if v["inside"] == "open" else 1.0)
        area = math.pi * (d - t) * t
        rest = math.pi * (d - 2.0 * face - left) * left
        if d <= 600.0:
            limit = 1.0 / 80.0
        else:
            limit = strength / (0.388 * modulus)
            if d >= 900.0:
                limit = max(limit, math.sqrt(strength / (14.5 * modulus)))
        result = {"wall_ratio": t / d, "least_ratio": limit, "least_wall": limit * d, "wall_use": 100.0 * limit * d / t}
        if t < limit * d * (1.0 - 1e-9):
            ctx.warn(
                "wall_too_thin",
                f"The wall of {t:g} mm is thinner than {limit * d:.4g} mm and may buckle during driving.",
            )
    else:
        h, b, tw, tf = v["depth"], v["flange_width"], v["web"], v["flange"]
        if 2.0 * tf >= h or tw >= b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the plates do not fit into the section.",
                hint="depth is the whole height of the section, web and flange are thicknesses.",
            )
        left = min(tw, tf) - 2.0 * face
        area = 2.0 * b * tf + (h - 2.0 * tf) * tw
        rest = 2.0 * (b - 2.0 * face) * (tf - 2.0 * face) + (h - 2.0 * tf + 2.0 * face) * (tw - 2.0 * face)
    if left <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: nothing is left of the thinnest plate after {v['years']:g} years.",
            hint="Take a thicker section, or protect it with a coating or a cathodic system.",
        )
    result |= {
        "loss_per_face": face,
        "thickness_left": left,
        "area_new": area,
        "area_left": rest,
        "area_loss": 100.0 * (1.0 - rest / area),
        "strength_left": rest * strength / 1000.0,
    }
    if v["load"] is not None:
        result["utilization"] = use = 100.0 * v["load"] / result["strength_left"]
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Steel piles: local buckling and corrosion (JGJ 94)",
        version="1.0.0",
        summary="Least wall of a driven steel pipe pile against local buckling, and the section of a pipe or H pile that is left after years of corrosion, to JGJ 94-2008, 5.8.6 and 4.1.18.",
        keywords=(
            "steel pipe pile",
            "H pile",
            "corrosion allowance",
            "pile local buckling",
            "pile wall thickness",
            "sacrificial thickness",
            "corrosion rate",
            "钢管桩",
            "H型钢桩",
            "钢桩局部压屈",
            "腐蚀裕量",
            "钢桩腐蚀速率",
            "钢管桩壁厚",
            "JGJ 94",
        ),
        inputs=(
            Param("section", "Steel pipe or H section.", kind="choice", choices=("pipe", "h_section")),
            positive("diameter", "Pipe: outer diameter.", "mm", "d", False),
            positive("wall", "Pipe: thickness of the wall.", "mm", "t", False),
            positive("depth", "H section: whole height.", "mm", "h", False),
            positive("flange_width", "H section: width of the flange.", "mm", "b", False),
            positive("web", "H section: thickness of the web.", "mm", "t_w", False),
            positive("flange", "H section: thickness of the flange.", "mm", "t_f", False),
            positive("steel_strength", "Design compressive strength of the steel.", "MPa", "f_y"),
            positive(
                "steel_modulus",
                "Elastic modulus of the steel.",
                "MPa",
                "E",
                default=206000.0,
                default_reason="structural steel",
            ),
            positive("years", "Design life in years.", "1", "T_y"),
            zero("protected_years", "Years that a coating or a cathodic system holds.", "1", "T_p", "no protection"),
            Param(
                "surroundings",
                "Where the pile is weakest: above the ground, in the ground above the water, below the water, or where the water level changes.",
                kind="choice",
                choices=("above_ground", "above_water", "below_water", "changing_water"),
                default="changing_water",
                default_reason="the fastest corrosion",
            ),
            positive(
                "corrosion_rate",
                "Measured corrosion of one face, in mm a year. Without it, the upper value of the table.",
                "1",
                "v_c",
                False,
            ),
            Param(
                "inside",
                "Inside of a pipe: sealed from the air and water outside, or open.",
                kind="choice",
                choices=("sealed", "open"),
                default="open",
                default_reason="corrosion on both faces",
            ),
            positive("load", "Design load of the pile, for a check of the steel section.", "kN", "N", False),
        ),
        outputs=(
            Output("thickness_left", "Thickness of the thinnest plate at the end of the design life.", "mm", "t_e"),
            Output("loss_per_face", "Corrosion of one face.", "mm", "c"),
            Output("wall_ratio", "Wall over diameter.", "1", "t/d"),
            Output("least_ratio", "Least wall over diameter against local buckling.", "1", "ρ_min"),
            Output("least_wall", "Least wall against local buckling.", "mm", "t_min"),
            Output("wall_use", "Least wall over the given wall.", "percent", "η_t"),
            Output("area_new", "Steel area of the new pile.", "mm**2", "A_0"),
            Output("area_left", "Steel area at the end of the design life.", "mm**2", "A_e"),
            Output("area_loss", "Part of the steel that is lost.", "percent", "g_A"),
            Output("strength_left", "Strength of the section that is left.", "kN", "N_e"),
            Output("utilization", "Load over this strength.", "percent", "η"),
        ),
        formulas=(
            "c = v_c·(T_y − T_p)",
            "pipe: t_e = t − c, or t − 2·c when the inside is open",
            "H section: t_e = min(t_w, t_f) − 2·c",
            "600 < d < 900 mm: ρ_min = f_y/(0.388·E)",
            "d ≥ 900 mm: ρ_min = max(f_y/(0.388·E), √(f_y/(14.5·E)))",
            "d ≤ 600 mm: ρ_min = 1/80",
            "t_min = ρ_min·d, η_t = t_min/t",
            "N_e = A_e·f_y, η = N/N_e, g_A = 1 − A_e/A_0",
        ),
        assumptions=(
            "Corrosion of one face without measurements: 0.1 mm a year above the ground, 0.05 in the ground above the water, 0.03 below it and 0.3 where the water changes. Where the table has a range, this is its upper value.",
            "For pipes up to 600 mm the code needs no check when t/d is 1/50 to 1/80 and the driving stress stays below the strength. 1/80 is taken as the limit.",
        ),
        limitations=(
            SCOPE,
            "N_e is the strength of the steel section alone, without buckling of the whole pile. The strength of the soil often decides, see mechanical/C-6104.",
            "The corrosion rates hold where the air and the ground water are not aggressive.",
            "The code has no rule for local buckling of H piles. Check their plates by the steel code.",
        ),
        sources=(
            jgj94("5.8.6", "Local buckling of driven steel pipe piles."),
            jgj94("4.1.18, Table 4.1.18", "Corrosion rates and protection."),
        ),
        related=(
            "mechanical/C-6104",
            "mechanical/C-6801",
            "mechanical/C-6809",
        ),
        formula=_formula,
    )
)
