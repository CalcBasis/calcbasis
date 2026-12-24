"""mechanical/C-6807 — Pipe pile to pile cap: filled core and anchor bars (JGJ/T 406)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj406, positive
from ._pile_body import PIPE_SCOPE as SCOPE
from ._pile_body import ring_area

CALC_ID = "mechanical/C-6807"


def _formula(v, ctx):
    outer, inner = v["pile_diameter"], v["inner_diameter"]
    gross = math.pi * outer**2 / 4.0
    ring_area(outer, inner, CALC_ID)
    use, pull = v["load_type"], v.get("uplift")
    if (use == "uplift") != (pull is not None):
        raise CalcError(
            "missing_input" if pull is None else "invalid_value",
            f"{CALC_ID}: uplift belongs to load_type uplift, which needs it.",
            hint="Give the design uplift of one pile for load_type uplift only.",
        )
    grip = 0.8 * math.pi * inner * v["core_bond"] / 1000.0  # kN per mm
    least = {"compression": max(3.0 * outer, 1500.0), "uplift": 3000.0, "lateral": max(6.0 * outer, 3000.0)}[use]
    needed, area_needed = least, 0.006 * gross
    if pull is not None:
        needed = max(least, pull / grip)
        area_needed = pull * 1000.0 / v["bar_strength"]
    result = {"core_length_needed": needed / 1000.0, "bar_area_needed": area_needed}
    limits = {}
    count, bar = v.get("bar_count"), v.get("bar_diameter")
    if (count is None) != (bar is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the bars need bar_count and bar_diameter.", hint="Give both or neither."
        )
    if count is not None:
        area = count * math.pi * bar**2 / 4.0
        result["bar_area"] = area
        limits["bars"] = area * v["bar_strength"] / 1000.0
        if area < area_needed * (1.0 - 1e-9):
            ctx.warn("too_little_steel", f"The bars have {area:.4g} mm², but {area_needed:.4g} mm² are needed.")
        if count < 4:
            ctx.warn("too_few_bars", "Use at least four bars (5.3.11).")
        if use != "uplift":
            result["anchorage"] = 35.0 * bar
    if v.get("core_length") is not None:
        limits["core"] = grip * v["core_length"] * 1000.0
        if v["core_length"] * 1000.0 < needed * (1.0 - 1e-9):
            ctx.warn("core_too_short", f"The core must be {needed / 1000.0:.4g} m deep.")
    for names, title in (
        (("weld_outer", "weld_inner", "weld_strength"), "weld"),
        (("wire_count", "hole_top", "hole_bottom", "hole_step", "hole_taper", "plate_thickness"), "end plate"),
    ):
        given = [v.get(n) for n in names]
        if all(g is None for g in given):
            continue
        if any(g is None for g in given):
            raise CalcError(
                "missing_input", f"{CALC_ID}: the {title} needs {', '.join(names)}.", hint="Give all of them or none."
            )
        if title == "weld":
            limits["weld"] = ring_area(given[0], given[1], CALC_ID) * given[2] / 1000.0
        else:
            wires, top, bottom, step, taper, plate = given
            depth = plate - (step + taper) / 2.0
            if depth <= 0.0 or taper < step:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the holes do not fit in the end plate.",
                    hint="hole_step and hole_taper are depths from the top of the plate, hole_taper the larger one.",
                )
            limits["plate"] = wires * math.pi * (top + bottom) * depth * v["plate_shear_strength"] / 2.0 / 1000.0
    result |= {f"{k}_capacity": x for k, x in limits.items()}
    if use == "uplift" and limits:
        result["uplift_capacity"] = weakest = min(limits.values())
        result["utilization"] = share = 100.0 * pull / weakest
        if share > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The uplift is {share:.4g} % of the weakest part of the head.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pipe pile to pile cap: filled core and anchor bars (JGJ/T 406)",
        version="1.0.0",
        summary="Depth of the concrete core in the head of a pipe pile and the bars that tie it to the cap, for compression, uplift and lateral load, with a check of end plates and welds, to JGJ/T 406-2017, 5.2.10, 5.3.10 and 5.3.11.",
        keywords=(
            "pipe pile",
            "pile head",
            "filled core",
            "anchor bars",
            "pile cap connection",
            "uplift",
            "end plate",
            "weld between pile pieces",
            "管桩与承台连接",
            "填芯混凝土",
            "填芯深度",
            "锚固钢筋",
            "桩顶插筋",
            "抗拔管桩",
            "端板",
            "接桩焊缝",
            "JGJ/T 406",
        ),
        inputs=(
            Param(
                "load_type",
                "What the head must carry: compression, uplift, or a large lateral load.",
                kind="choice",
                choices=("compression", "uplift", "lateral"),
                default="compression",
                default_reason="most piles are pressed",
            ),
            positive("pile_diameter", "Outer diameter of the pile.", "mm", "d"),
            positive("inner_diameter", "Inner diameter of the pile.", "mm", "d_1"),
            positive("uplift", "Design uplift of one pile.", "kN", "N_t", False),
            positive(
                "core_bond",
                "Design bond between the core and the wall of the pile.",
                "MPa",
                "f_n",
                default=0.35,
                default_reason="JGJ/T 406, 5.2.10, for C30 concrete that swells slightly",
            ),
            positive(
                "bar_strength",
                "Design strength of the anchor bars.",
                "MPa",
                "f_y",
                default=360.0,
                default_reason="HRB400",
            ),
            positive("core_length", "Depth of the core, for a check.", "m", "L_a", False),
            Param(
                "bar_count", "Number of anchor bars.", unit="1", symbol="n", whole=True, hard_min=1.0, required=False
            ),
            positive("bar_diameter", "Diameter of the anchor bars.", "mm", "d_b", False),
            positive("weld_outer", "Outer diameter of the weld between two pieces of the pile.", "mm", "d_5", False),
            positive("weld_inner", "Inner diameter of that weld.", "mm", "d_6", False),
            positive("weld_strength", "Design strength of the weld in tension.", "MPa", "f_w", False),
            Param(
                "wire_count",
                "Number of prestressing bars in the end plate.",
                unit="1",
                symbol="n_1",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            positive("hole_top", "Diameter of the hole in the end plate at its top.", "mm", "d_3", False),
            positive("hole_bottom", "Diameter of the hole at its bottom.", "mm", "d_4", False),
            positive("hole_step", "Depth where the hole starts to narrow.", "mm", "h_1", False),
            positive("hole_taper", "Depth where the hole ends to narrow.", "mm", "h_2", False),
            positive("plate_thickness", "Thickness of the end plate.", "mm", "t_s", False),
            positive(
                "plate_shear_strength",
                "Design strength of the end plate in shear.",
                "MPa",
                "f_v",
                default=120.0,
                default_reason="JGJ/T 406, 5.2.10",
            ),
        ),
        outputs=(
            Output("core_length_needed", "Least depth of the core.", "m", "L_min"),
            Output("bar_area_needed", "Least area of the anchor bars.", "mm**2", "A_min"),
            Output("uplift_capacity", "Uplift that the weakest part can take.", "kN", "N_R"),
            Output("utilization", "Uplift over that value.", "percent", "η"),
            Output("core_capacity", "Uplift that the core can pass to the wall.", "kN", "N_1"),
            Output("bars_capacity", "Uplift that the anchor bars can take.", "kN", "N_2"),
            Output("weld_capacity", "Uplift that the weld can take.", "kN", "N_3"),
            Output("plate_capacity", "Uplift that the end plate can take.", "kN", "N_4"),
            Output("bar_area", "Area of the anchor bars.", "mm**2", "A_sd"),
            Output("anchorage", "Length of the bars in the pile cap, for compression and lateral load.", "mm", "l_a"),
        ),
        formulas=(
            "N_1 = 0.8·π·d_1·L_a·f_n",
            "N_2 = A_sd·f_y, A_sd = n·π·d_b²/4",
            "N_3 = π/4·(d_5² − d_6²)·f_w",
            "N_4 = n_1·π·(d_3 + d_4)·(t_s − (h_1 + h_2)/2)·f_v/2",
            "N_R = min(N_1, N_2, N_3, N_4) of the parts that are given",
            "compression: L_min = max(3·d, 1.5 m)",
            "uplift: L_min = max(3 m, N_t/(0.8·π·d_1·f_n)), A_min = N_t/f_y",
            "lateral: L_min = max(6·d, 3 m)",
            "compression and lateral: A_min = 0.006·π·d²/4, l_a = 35·d_b",
            "η = N_t/N_R",
        ),
        assumptions=(
            "The code sets the steel ratio of 0.6 % for piles in compression. It is used for piles with a large lateral load too.",
            "The code takes the design uplift as about 1.35 times the characteristic uplift.",
            "The bars reach as deep into the pile as the core.",
        ),
        limitations=(
            SCOPE,
            "The prestressing bars themselves must hold the uplift too (C-6806), and so must the soil.",
            "For uplift the length of the bars in the cap follows GB/T 50010 (C-1411).",
            "Tests on site are the best source for the bond of the core.",
            "The head of the pile stands 50 to 100 mm deep in the cap.",
        ),
        sources=(
            jgj406("5.2.10", "Uplift strength of the bars, end plate, weld and core."),
            jgj406("5.3.10, 5.3.11", "Depth of the core, steel ratio and anchorage."),
        ),
        related=(
            "mechanical/C-6806",
            "mechanical/C-6503",
            "mechanical/C-1411",
            "mechanical/C-6801",
        ),
        formula=_formula,
    )
)
