"""mechanical/C-1408 — Local pressure on concrete, with or without a steel mesh (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, SCOPE_CONCRETE, STEEL, above_c50, gb50010
from ._gb import positive, zero

CALC_ID = "mechanical/C-1408"


def _formula(v, ctx):
    fc = CONCRETE[v["concrete"]][0]
    round_plate = v["shape"] == "circle"
    a, b = v["length"], v["width"]
    if round_plate != (b is None):
        raise CalcError(
            "invalid_value" if round_plate else "missing_input",
            f"{CALC_ID}: a rectangle needs length and width, a circle only length as its diameter.",
            hint="Set shape to match the loaded area.",
        )
    if round_plate:
        reach = min(a, v["edge_length"], v["edge_width"])
        loaded = math.pi * a**2 / 4.0
        base = math.pi * (a + 2.0 * reach) ** 2 / 4.0
    else:
        short = min(a, b)
        loaded = a * b
        base = (a + 2.0 * min(short, v["edge_length"])) * (b + 2.0 * min(short, v["edge_width"]))
    gain = math.sqrt(base / loaded)
    crush = above_c50(v["concrete"], 1.0, 0.8)
    result = {"loaded_area": loaded, "base_area": base, "gain": gain}
    spread = 1.0 if v["pressure"] == "even" else 0.75
    plain = spread * gain * 0.85 * fc * loaded / 1e3
    kind = v["steel_type"]
    given = {k: v[k] for k in ("bar_diameter", "spacing", "core_length", "core_width", "bars_length", "bars_width")}
    if kind == "none":
        if any(x is not None for x in given.values()):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: values for a mesh or spiral need steel_type mesh or spiral.",
                hint="Choose steel_type or leave these values out.",
            )
        capacity = plain
    else:
        need = ("bar_diameter", "spacing", "core_length") + (
            ("core_width", "bars_length", "bars_width") if kind == "mesh" else ()
        )
        missing = [k for k in need if given[k] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a {kind} also needs {', '.join(missing)}.",
                hint="Core sizes are measured inside the outer bars.",
            )
        bar = math.pi * v["bar_diameter"] ** 2 / 4.0
        l1, s = v["core_length"], v["spacing"]
        if kind == "mesh":
            l2, n1, n2 = v["core_width"], v["bars_length"], v["bars_width"]
            core = l1 * l2
            ratio = (n1 * l1 + n2 * l2) * bar / (core * s)
            per_1, per_2 = n1 / l2, n2 / l1
            if max(per_1, per_2) > 1.5 * min(per_1, per_2) * (1.0 + 1e-9):
                ctx.warn(
                    "uneven_mesh",
                    "The steel per metre in the two directions should not differ by more than a factor of 1.5.",
                )
        else:
            core = math.pi * l1**2 / 4.0
            ratio = 4.0 * bar / (l1 * s)
        if core <= loaded:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the core inside the steel must be larger than the loaded area.",
                hint="Make the mesh or the spiral wider.",
            )
        core_gain = 1.0 if core <= 1.25 * loaded else math.sqrt(min(core, base) / loaded)
        strength = STEEL[v["steel"]][1]
        hoop = 2.0 * above_c50(v["concrete"], 1.0, 0.85) * ratio * core_gain * strength
        steel_load = 0.9 * (crush * gain * fc + hoop) * loaded / 1e3
        cap = 1.35 * crush * gain * fc * loaded / 1e3
        capacity = min(steel_load, cap)
        if cap < steel_load:
            ctx.warn(
                "section_limit", "The limit for the size of the section decides (6.6.1). More steel does not help."
            )
        if not 30.0 <= s <= 80.0:
            ctx.warn("spacing", "The spacing of the mesh or spiral should be 30 to 80 mm.")
        result.update(steel_ratio=100.0 * ratio, core_gain=core_gain, section_limit=cap)
    use = 100.0 * v["load"] / capacity
    result.update(capacity=capacity, utilization=use)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The concrete carries {capacity:.4g} kN, less than the load.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Local pressure on concrete, with or without a steel mesh (GB/T 50010)",
        version="1.0.0",
        summary="Load that concrete carries under a plate, a column or an anchor, with the gain from the concrete around it and from a steel mesh or spiral below.",
        keywords=(
            "local bearing",
            "bearing strength of concrete",
            "concentrated load",
            "steel mesh",
            "spiral",
            "column on footing",
            "局部受压",
            "间接钢筋",
            "方格网",
            "螺旋筋",
            "柱下局部受压",
            "GB 50010",
        ),
        inputs=(
            positive("load", "Design load on the area, with the load factors.", "kN", "F_l"),
            Param(
                "shape",
                "Shape of the loaded area.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="columns and base plates are mostly rectangular",
            ),
            positive("length", "First side of the loaded area, or its diameter.", "mm", "a"),
            positive("width", "Second side of the loaded area.", "mm", "b", False),
            zero(
                "edge_length",
                "Distance from the loaded area to the nearer edge of the concrete, along the first side.",
                "mm",
                "c_a",
                "0 means the load reaches the edge, the safe side",
            ),
            zero(
                "edge_width",
                "Distance to the nearer edge along the second side.",
                "mm",
                "c_b",
                "0 means the load reaches the edge, the safe side",
            ),
            Param("concrete", "Strength grade of the concrete.", kind="choice", choices=tuple(CONCRETE)),
            Param(
                "pressure",
                "Pressure on the loaded area: even, or uneven as below the end of a beam. For concrete without mesh or spiral.",
                kind="choice",
                choices=("even", "uneven"),
                default="even",
                default_reason="columns and stiff plates press evenly",
            ),
            Param(
                "steel_type",
                "Steel below the load: none, layers of mesh, or a spiral.",
                kind="choice",
                choices=("none", "mesh", "spiral"),
                default="none",
                default_reason="most footings have no such steel",
            ),
            Param(
                "steel",
                "Grade of the mesh or spiral.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the common grade",
            ),
            positive("bar_diameter", "Diameter of the bars of the mesh or spiral.", "mm", "d", False),
            positive("spacing", "Distance between the layers, or pitch of the spiral.", "mm", "s", False),
            positive(
                "core_length",
                "Length of the core inside the mesh, or diameter of the core inside the spiral.",
                "mm",
                "l_1",
                False,
            ),
            positive("core_width", "Width of the core inside the mesh.", "mm", "l_2", False),
            positive("bars_length", "Number of bars of one mesh that run along l_1.", "1", "n_1", False),
            positive("bars_width", "Number of bars of one mesh that run along l_2.", "1", "n_2", False),
        ),
        outputs=(
            Output("capacity", "Load that the concrete carries.", "kN", "F_u"),
            Output("utilization", "Load over the capacity.", "percent", "η"),
            Output("gain", "Gain from the concrete around the loaded area.", "1", "β_l"),
            Output("loaded_area", "Loaded area.", "mm**2", "A_l"),
            Output("base_area", "Area to which the load spreads, with the same centre.", "mm**2", "A_b"),
            Output("steel_ratio", "Volume of the mesh or spiral over the volume of the core.", "percent", "ρ_v"),
            Output("core_gain", "Gain of the core inside the steel.", "1", "β_cor"),
            Output("section_limit", "Most that the section may carry with any amount of steel.", "kN", "F_max"),
        ),
        formulas=(
            "rectangle: A_b = (a + 2·min(a, b, c_a))·(b + 2·min(a, b, c_b))",
            "circle: A_b = π/4·(a + 2·min(a, c_a, c_b))², β_l = √(A_b/A_l)",
            "without steel: F_u = ω·β_l·0.85·f_c·A_l, ω = 1 even, 0.75 uneven",
            "with steel: F_u = 0.9·(β_c·β_l·f_c + 2·α·ρ_v·β_cor·f_y)·A_l ≤ F_max",
            "F_max = 1.35·β_c·β_l·f_c·A_l",
            "mesh: ρ_v = (n_1·l_1 + n_2·l_2)·π·d²/4/(l_1·l_2·s); spiral: ρ_v = π·d²/(l_1·s)",
        ),
        assumptions=(
            "The area A_b has the same centre as the loaded area and reaches out by the shorter side at most, as in Figure 6.6.2.",
            "No other pressure acts on the concrete around the load.",
        ),
        limitations=(
            SCOPE_CONCRETE,
            "The mesh needs at least 4 layers and the spiral at least 4 turns, within the depth of Figure 6.6.3.",
            "Bars that pass from the column into the footing are not counted.",
            "No holes in the loaded area. Not for the ends of prestressing tendons.",
        ),
        sources=(
            gb50010("6.6.1 to 6.6.3", "Local pressure with mesh or spiral."),
            gb50010("D.2.1 and D.5.1", "Local pressure on plain concrete."),
        ),
        related=(
            "mechanical/C-1401",
            "mechanical/C-4101",
            "mechanical/C-4106",
        ),
        formula=_formula,
    )
)
