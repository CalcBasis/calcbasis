"""mechanical/C-6812 — Least reinforcement of a bored pile (JGJ 94 and GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, jgj94, positive
from ._pile_body import SCOPE

CALC_ID = "mechanical/C-6812"
_EMBED = {"soft": 3.0, "downdrag": 3.0, "liquefiable_dense": 3.0, "liquefiable_other": 5.0}


def _formula(v, ctx):
    size, length = v["diameter"], v["pile_length"]
    if not 300.0 * (1.0 - 1e-9) <= size:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the code gives steel ratios for diameters from 300 mm.",
            hint="diameter is in mm.",
        )
    gross = math.pi * size**2 / 4.0
    ratio = 0.0065 - 0.0045 * min(max(size - 300.0, 0.0) / 1700.0, 1.0)
    lateral, role = v["lateral_load"] == "yes", v["pile_role"]
    count_least = 8 if lateral else 6
    smallest = 16.0 if v["aggressive"] == "yes" else 12.0
    area = max(ratio * gross, count_least * math.pi * smallest**2 / 4.0)
    full = role != "friction" or v["strong_earthquake"] == "yes"
    cage = length if full else 2.0 * length / 3.0
    if lateral and not full:
        if v.get("deformation_factor") is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: with a lateral load the cage depends on deformation_factor.",
                hint="C-6602 gives it.",
            )
        cage = max(cage, 4.0 / v["deformation_factor"])
    if v.get("soft_depth") is not None:
        cage = max(cage, v["soft_depth"] + _EMBED[v["soft_layer"]] * size / 1000.0)
    if v.get("pit_depth") is not None:
        cage = max(cage, 1.5 * v["pit_depth"])
    if cage > length * (1.0 + 1e-9):
        ctx.warn("pile_too_short", f"The cage should reach {cage:.4g} m deep, but the pile ends at {length:g} m.")
        cage = length
    result = {}
    count, bar = v.get("bar_count"), v.get("bar_diameter")
    if (count is None) != (bar is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the bars need bar_count and bar_diameter.", hint="Give both or neither."
        )
    if count is not None:
        chosen = count * math.pi * bar**2 / 4.0
        circle = size - 2.0 * v["cover"] - bar
        if circle <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bars do not fit in the pile.",
                hint="Check cover and bar_diameter, in mm.",
            )
        gap = circle * math.sin(math.pi / count) - bar if count > 1 else circle
        result = {
            "bar_area": chosen,
            "bar_ratio": 100.0 * chosen / gross,
            "clear_spacing": gap,
            "utilization": 100.0 * area / chosen,
        }
        if chosen < area * (1.0 - 1e-9):
            ctx.warn("too_little_steel", f"The bars have {chosen:.4g} mm², but {area:.4g} mm² are needed.")
        if count < count_least:
            ctx.warn("too_few_bars", f"Use at least {count_least} bars (4.1.1).")
        if bar < smallest * (1.0 - 1e-9):
            ctx.warn("thin_bars", f"GB 50007, 8.5.3, asks for bars of at least {smallest:g} mm.")
        if gap < 60.0 * (1.0 - 1e-9):
            ctx.warn("bars_too_close", f"The bars leave {gap:.3g} mm between them, but 60 mm are needed (4.1.1).")
    if cage > 4.0:
        ctx.warn(
            "stiffening_rings",
            "The cage is longer than 4 m. It needs a welded ring of at least 12 mm every 2 m (4.1.1).",
        )
    dense = lateral or v["steel_in_compression"] == "yes" or v["strong_earthquake"] == "yes"
    return {
        "least_ratio": 100.0 * ratio,
        "least_area": area,
        "least_bars": float(count_least),
        "least_bar_diameter": smallest,
        "cage_length": cage,
        **result,
        "dense_tie_length": 5.0 * size / 1000.0,
        "head_tie_spacing": 100.0 if dense else 300.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Least reinforcement of a bored pile (JGJ 94 and GB 50007)",
        version="1.0.0",
        summary="Least steel ratio, number of bars, length of the cage and ties of a bored concrete pile, with a check of the bars you chose, to JGJ 94-2008, 4.1.1, and GB 50007-2011, 8.5.3.",
        keywords=(
            "minimum reinforcement",
            "bored pile",
            "reinforcement cage",
            "cage length",
            "ties",
            "spiral",
            "pile detailing",
            "灌注桩配筋",
            "最小配筋率",
            "配筋长度",
            "钢筋笼长度",
            "箍筋加密",
            "加劲箍",
            "构造配筋",
            "桩身构造",
            "JGJ 94",
            "GB 50007",
        ),
        inputs=(
            positive("diameter", "Diameter of the pile.", "mm", "d"),
            positive("pile_length", "Length of the pile.", "m", "L"),
            Param(
                "pile_role",
                "How the pile works: friction, end_bearing, uplift, or on a slope or bank.",
                kind="choice",
                choices=("friction", "end_bearing", "uplift", "slope"),
                default="friction",
                default_reason="most bored piles",
            ),
            Param(
                "lateral_load",
                "Whether a lateral load or a moment acts on the pile.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="only a load along the pile",
            ),
            positive(
                "deformation_factor",
                "Lateral deformation factor of the pile (C-6602), for a lateral load.",
                "1/m",
                "α",
                False,
            ),
            Param(
                "strong_earthquake",
                "Whether the site has a design intensity of 8 or more.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="weak or no earthquakes",
            ),
            Param(
                "steel_in_compression",
                "Whether the bars count in the compression strength (C-6801).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the bars do not count",
            ),
            positive(
                "soft_depth",
                "Depth of the underside of the soft or liquefiable soil, below the head of the pile.",
                "m",
                "z_s",
                False,
            ),
            Param(
                "soft_layer",
                "Kind of that layer: soft, downdrag for soil that pulls the pile down, or liquefiable above dense or above other soil.",
                kind="choice",
                choices=("soft", "downdrag", "liquefiable_dense", "liquefiable_other"),
                default="soft",
                default_reason="soft soil below the cap",
            ),
            positive("pit_depth", "Depth of the pit, when the piles are made before it is dug.", "m", "H_p", False),
            Param(
                "aggressive",
                "Whether soil or water attacks the concrete.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no attack",
            ),
            Param(
                "bar_count",
                "Number of bars that you chose.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            positive("bar_diameter", "Diameter of these bars.", "mm", "d_b", False),
            positive(
                "cover",
                "Concrete from the surface of the pile to the bars.",
                "mm",
                "c",
                default=50.0,
                default_reason="GB 50007, 8.5.3",
            ),
        ),
        outputs=(
            Output("least_ratio", "Least steel ratio.", "percent", "ρ_min"),
            Output("least_area", "Least area of the bars.", "mm**2", "A_min"),
            Output("least_bars", "Least number of bars.", "1", "n_min"),
            Output("least_bar_diameter", "Least diameter of the bars.", "mm", "d_min"),
            Output("cage_length", "Least length of the cage.", "m", "L_s"),
            Output("bar_area", "Area of the bars that you chose.", "mm**2", "A_s"),
            Output("bar_ratio", "Their steel ratio.", "percent", "ρ"),
            Output("utilization", "Least area over the area of the bars.", "percent", "η"),
            Output("clear_spacing", "Clear distance between the bars.", "mm", "s_n"),
            Output("dense_tie_length", "Length below the head where the ties stand closer.", "m", "L_d"),
            Output("head_tie_spacing", "Largest spacing of the ties there.", "mm", "s_1"),
        ),
        formulas=(
            "ρ_min = 0.65 % at 300 mm, 0.2 % at 2000 mm, linear between",
            "A_min = max(ρ_min·π·d²/4, n_min·π·d_min²/4)",
            "n_min = 6, with a lateral load 8",
            "d_min = 12 mm, 16 mm where the ground attacks concrete",
            "friction: L_s = 2/3·L, with a lateral load at least 4/α",
            "end_bearing, uplift, slope or strong earthquake: L_s = L",
            "soft layer: L_s ≥ z_s + k·d, k = 3; liquefiable_other: k = 5",
            "pit: L_s ≥ 1.5·H_p",
            "s_n = (d − 2·c − d_b)·sin(π/n) − d_b ≥ 60 mm",
            "L_d = 5·d, s_1 = 100 mm for dense ties, else 300 mm",
        ),
        assumptions=(
            "The codes give 0.65 % for small and 0.2 % for large piles. The straight line between them is a common reading, not a rule of the code.",
            "For soft soil the code asks for 2 to 3 diameters below the layer. The larger value is used. Below liquefiable soil it is 2 to 3 diameters in dense soil and 4 to 5 in other soil (3.4.6).",
            "JGJ 94 allows six bars of 10 mm for piles without lateral load. The newer GB 50007 asks for at least 12 mm, which is used.",
        ),
        limitations=(
            SCOPE,
            "These are least values. Uplift piles, socketed piles and piles with very large loads need a calculation (C-6803, C-6805).",
            "Ties are spirals of at least 6 mm. Inside liquefiable soil they also stand closer.",
            "For precast piles GB 50007 asks for 0.8 % (driven) or 0.6 % (jacked).",
        ),
        sources=(
            jgj94("4.1.1, 3.4.6", "Steel ratio, length of the cage, bars and ties."),
            gb50007("8.5.3", "Steel ratio, bar diameter, length of the cage and cover."),
        ),
        related=(
            "mechanical/C-6803",
            "mechanical/C-6805",
            "mechanical/C-6801",
            "mechanical/C-6602",
        ),
        formula=_formula,
    )
)
