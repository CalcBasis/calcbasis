"""mechanical/C-9102 — Pier (chimney) below a tower leg with compression, uplift and shear (IS 456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import YIELD_STRENGTH, block, check_range, is456, slab_shear_strength, steel_stress, strength_param
from ._gb import is4091, positive, statics
from .c1412_anchorage_by_code import _is456 as anchorage

CALC_ID = "mechanical/C-9102"
SCOPE = "Follows IS 456:2000 (limit state) as IS 4091 refers to it. Loads carry their load factors."
_MOST = ((15.0, 2.5), (20.0, 2.8), (25.0, 3.1), (30.0, 3.5), (35.0, 3.7), (40.0, 4.0))  # Table 20
_POINTS = (0.5 - math.sqrt(1.0 / 12.0), 0.5 + math.sqrt(1.0 / 12.0))


def _press(strain: float, concrete: float) -> float:
    """Stress of the concrete, parabola up to 0.002 and then even (Figure 21)."""
    if strain <= 0.0:
        return 0.0
    part = min(strain / 0.002, 1.0)
    return 0.67 / 1.5 * concrete * (2.0 * part - part * part)


def _forces(x, height, width, rows, concrete, steel, rules):
    """Force and moment about the middle for the neutral axis at x from the pressed edge."""
    # above the full height the strain turns about the point 3/7 of the height away from the edge (38.1 f, 39.1)
    top = 0.0035 if x <= height else 0.002 * x / (x - 3.0 / 7.0 * height)
    force = moment = 0.0
    flat = max(x * (1.0 - 0.002 / top), 0.0)
    edges = sorted({0.0, min(flat, height), min(x, height)})
    for a, b in zip(edges, edges[1:], strict=False):
        for point in _POINTS:
            y = a + (b - a) * point
            part = _press(top * (1.0 - y / x), concrete) * width * (b - a) / 2.0
            force += part
            moment += part * (height / 2.0 - y)
    for y, area in rows:
        strain = top * (1.0 - y / x)
        stress = math.copysign(steel_stress("is456", steel, rules, abs(strain)), strain) - _press(strain, concrete)
        force += area * stress
        moment += area * stress * (height / 2.0 - y)
    return force, moment


def _capacity(load, height, width, rows, concrete, steel, rules):
    low, high = 1e-6 * height, 1e4 * height
    for _ in range(200):
        x = math.sqrt(low * high)
        if _forces(x, height, width, rows, concrete, steel, rules)[0] < load:
            low = x
        else:
            high = x
    return max(_forces(math.sqrt(low * high), height, width, rows, concrete, steel, rules)[1], 0.0)


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("is456", f, fy, CALC_ID)
    rules = block("is456", f, fy)
    sizes, off, count = (v["side_x"], v["side_y"]), v["bar_edge"], int(v["bar_count"])
    if count % 4:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_count must be 4, 8, 12 and so on.",
            hint="One bar stands in each corner and the same number on each side.",
        )
    if off >= min(sizes) / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_edge puts the bars beyond the middle of the pier.",
            hint="It counts from the face to the middle of the bars, in mm.",
        )
    each = math.pi * v["bar_diameter"] ** 2 / 4.0
    area, gross = count * each, sizes[0] * sizes[1]
    per_side = count // 4

    def rows(height):
        step = (height - 2.0 * off) / per_side
        inner = [(off + i * step, 2.0 * each) for i in range(1, per_side)]
        return [(off, (per_side + 1) * each), *inner, (height - off, (per_side + 1) * each)]

    most = 0.45 * f * gross + (0.75 * fy - 0.45 * f) * area
    pull_most = area * rules.steel
    grade = [s for c, s in _MOST if f >= c * (1.0 - 1e-9)][-1]
    worst = None
    links = 0.0
    shear_top = 0.0
    for number, case in enumerate(v["cases"], 1):
        load = 1000.0 * case["load"]
        pushes = (1000.0 * case["horizontal_x"], 1000.0 * case["horizontal_y"])
        axial = load / most if load >= 0.0 else -load / pull_most
        if axial >= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: load case {number} is above the strength of the pier without any moment.",
                hint="Use more bars or a larger pier.",
            )
        power = min(max(1.0 + (load / most - 0.2) / 0.6, 1.0), 2.0)
        use, limits = 0.0, []
        for i in (0, 1):
            height, width = sizes[i], sizes[1 - i]
            limit = _capacity(load, height, width, rows(height), f, fy, rules)
            limits.append(limit)
            bend = abs(pushes[i]) * v["pier_height"]
            use += (bend / limit) ** power if limit > 0.0 else math.inf if bend > 0.0 else 0.0
            deep = height - off
            strength = 0.0
            if load >= 0.0:
                strength = slab_shear_strength("is456", f, 50.0 * area / (width * deep), deep)[0] * min(
                    1.0 + 3.0 * load / (gross * f), 1.5
                )
            stress = abs(pushes[i]) / (width * deep)
            shear_top = max(shear_top, 100.0 * stress / grade)
            links = max(
                links, max(stress - strength, 0.4 if stress > 0.5 * strength else 0.0) * width / (0.87 * min(fy, 415.0))
            )
        use = max(use ** (1.0 / power), axial)
        if worst is None or use > worst[0]:
            worst = (use, number, limits, power)
    use = 100.0 * worst[0]
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"Load case {worst[1]} uses the section to {use:.4g} %. Use more bars or a larger pier.")
    if shear_top > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "shear_too_high",
            f"The shear stress is {shear_top:.4g} % of the most that Table 20 allows. Make the pier larger.",
        )
    ratio = 100.0 * area / gross
    if ratio < 0.8 * (1.0 - 1e-9) and any(c["load"] > 0.0 for c in v["cases"]):
        ctx.warn(
            "little_steel",
            f"The bars are {ratio:.3g} % of the section. IS 456, 26.5.3.1, asks for at least 0.8 % of the area that the load needs.",
        )
    if ratio > 6.0:
        ctx.warn("much_steel", "The bars are above 6 % of the section (26.5.3.1).")
    if 2.0 * v["pier_height"] > 12.0 * min(sizes):
        ctx.warn(
            "slender",
            "As a cantilever the pier is slender (2·h above 12 times its side). Add the moments of IS 456, 39.7.",
        )
    data = {"position": "bottom", "cover": None, "spacing": None, "lap_share": 100.0}
    return {
        "utilization": use,
        "governing_case": float(worst[1]),
        "moment_capacity_x": worst[2][0] / 1e6,
        "moment_capacity_y": worst[2][1] / 1e6,
        "exponent": worst[3],
        "shear_utilization": shear_top,
        "stirrup_area": 1000.0 * links,
        "bar_area": area,
        "steel_ratio": ratio,
        "anchorage_length": anchorage(data, v["bar_diameter"], f, fy, 1.0)["basic_length"],
        "axial_capacity": most / 1e3,
        "pull_capacity": pull_most / 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pier (chimney) below a tower leg with compression, uplift and shear (IS 456)",
        version="1.0.0",
        summary="Reinforcement check of the square or rectangular pier of a transmission tower footing under load cases of compression or uplift with horizontal loads in two directions, with stirrups and bar anchorage, to IS 4091 and IS 456.",
        keywords=(
            "铁塔腿下短柱 要配多少钢筋",
            "铁塔腿下短柱 配筋",
            "bars in the short column below a tower leg",
            "tower footing",
            "chimney of tower footing",
            "pier",
            "transmission tower",
            "stub",
            "uplift and shear",
            "biaxial bending",
            "column",
            "stirrups",
            "输电塔基础",
            "铁塔基础主柱",
            "基础立柱",
            "柱墩配筋",
            "上拔",
            "下压",
            "双向偏心",
            "主柱配筋",
            "IS 4091",
            "IS 456",
        ),
        inputs=(
            positive("side_x", "Side of the pier along x.", "mm", "b_x"),
            positive("side_y", "Side of the pier along y.", "mm", "b_y"),
            positive("pier_height", "Height from the pad to the level where the horizontal loads act.", "mm", "h"),
            Param(
                "cases",
                "Load cases at the top of the pier, with load factors.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param("load", "Load on the pier, down positive, uplift negative.", unit="kN", symbol="P_u"),
                    Param("horizontal_x", "Horizontal load along x.", unit="kN", symbol="H_x"),
                    Param("horizontal_y", "Horizontal load along y.", unit="kN", symbol="H_y"),
                ),
            ),
            Param(
                "bar_count",
                "Number of bars, 4 in the corners and the rest evenly on the four sides.",
                symbol="n",
                whole=True,
                hard_min=4.0,
                hard_max=80.0,
            ),
            positive("bar_diameter", "Diameter of the bars.", "mm", "d_b"),
            positive("bar_edge", "Distance from the face of the pier to the middle of the bars.", "mm", "d_c"),
            strength_param("of cubes for IS 456, 20 MPa or more."),
            YIELD_STRENGTH,
        ),
        outputs=(
            Output("utilization", "Use of the section in the worst load case.", "percent", "η"),
            Output("governing_case", "Number of the worst load case.", "1", "n_c"),
            Output("moment_capacity_x", "Moment strength for loads along x in that case.", "kN*m", "M_ux1"),
            Output("moment_capacity_y", "Moment strength for loads along y in that case.", "kN*m", "M_uy1"),
            Output("exponent", "Exponent of the check with moments about two axes.", "1", "α_n"),
            Output("shear_utilization", "Shear stress over the most that is allowed.", "percent", "η_v"),
            Output("stirrup_area", "Stirrups per metre of height, all legs across the shear.", "mm**2/m", "a_sv"),
            Output("bar_area", "Area of all bars.", "mm**2", "A_sc"),
            Output("steel_ratio", "Bars over the section.", "percent", "p"),
            Output("anchorage_length", "Length to anchor the bars in the pad at full stress.", "mm", "L_d"),
            Output("axial_capacity", "Load strength without a moment.", "kN", "P_uz"),
            Output("pull_capacity", "Pull strength without a moment.", "kN", "P_ut"),
        ),
        formulas=(
            "(M_ux/M_ux1)^α_n + (M_uy/M_uy1)^α_n ≤ 1, M_ux = H_x·h, M_uy = H_y·h",
            "α_n = 1 for P_u ≤ 0.2·P_uz, 2 from 0.8·P_uz, linear between",
            "P_uz = 0.45·f_ck·A_c + 0.75·f_y·A_sc, P_ut = 0.87·f_y·A_sc",
            "a_sv = (τ_v − δ·τ_c)·b/(0.87·f_y), δ = 1 + 3·P_u/(A_g·f_ck) ≤ 1.5",
            "τ_v = H/(b·d)",
        ),
        assumptions=(
            "M_ux1 and M_uy1 come from plane sections with the stress curves of IS 456 for concrete and bars.",
            "With uplift the concrete takes no shear and α_n is 1.",
            "The soil beside the pier gives no help.",
            "Half of the bars count for τ_c.",
        ),
        limitations=(
            SCOPE,
            "IS 4091 leaves the design of the section to IS 456; the edition of 2000 is used here.",
            "The use is the root of the sum with the exponent α_n, so it grows in step with the moments.",
            "The stub or the anchor bolts of the leg need their own check (C-8704).",
            "The least eccentricity of IS 456, 25.4, is not added.",
            "At least the stirrups of 0.4 MPa are given when the shear is above half of the strength.",
        ),
        sources=(
            is4091("5.1.2 and 5.3", "Vertical and horizontal loads at the top of the footing; stresses to IS 456."),
            is456("38.1, 39.1, 39.6, 40.2, 40.4 and 26.2.1", "Section, two axes, shear and anchorage."),
            statics,
        ),
        related=(
            "mechanical/C-9101",
            "mechanical/C-2211",
            "mechanical/C-1412",
        ),
        formula=_formula,
    )
)
