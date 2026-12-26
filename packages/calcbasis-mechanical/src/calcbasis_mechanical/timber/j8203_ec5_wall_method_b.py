"""mechanical/J-8203 — racking strength of a timber frame wall, method B (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, FASTENER_CAPACITY, FASTENER_SPACING, RACKING_FORCE, RHO_K, WALL_HEIGHT, en1995

CALC_ID = "mechanical/J-8203"


def _formula(v, ctx):
    length, height = v["length"], v["height"]
    base = 9.7 * v["diameter"] / v["density"]
    shape = length / height if length <= height else max(min(length, 4.8) / height, 1.0) ** 0.4
    load = v["vertical_load"] + 2.0 * v["force_distance"] * v["vertical_force"] / length**2
    counted = min(load, 0.083 / 0.0016)  # beyond the top of the parabola more load must not weaken the wall
    pressed = 1.0 + (0.083 * counted - 0.0008 * counted**2) * (2.4 / length) ** 0.4
    close = 1.0 / (0.86 * v["spacing"] / 1000.0 / base + 0.57)
    if length < height / 4.0:
        ctx.warn("narrow_panel", "A panel narrower than a quarter of the height does not count.")
    capacity = v["fastener_capacity"] * length / base * shape * pressed * close
    sides = 1.0
    if v["second_strength"] is not None:
        strong, weak = max(capacity, v["second_strength"]), min(capacity, v["second_strength"])
        sides = (strong + 0.5 * weak) / strong
        capacity = sides * strong
    if v["force"] > capacity * (1.0 + 1e-9):
        ctx.warn("overloaded", "The wall is not strong enough.")
    return {
        "design_capacity": capacity,
        "utilization": v["force"] / capacity,
        "uplift": v["force"] * height / length,
        "base_spacing": 1000.0 * base,
        "shape_factor": shape,
        "load_factor": pressed,
        "spacing_factor": close,
        "side_factor": sides,
        "equivalent_load": load,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Racking strength of a timber frame wall, method B (Eurocode 5)",
        version="1.0.0",
        summary="Horizontal force that a sheathed timber frame wall carries when vertical loads or anchors hold it down, with the factors for shape, load and nail spacing.",
        keywords=(
            "racking",
            "shear wall",
            "timber frame wall",
            "wall diaphragm",
            "sheathing",
            "剪力墙",
            "木骨架墙",
            "抗侧",
            "覆面板",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "length",
                "Length of the wall, without openings.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            WALL_HEIGHT,
            FASTENER_CAPACITY,
            Param("diameter", "Diameter of the nails.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            FASTENER_SPACING,
            RHO_K,
            Param(
                "vertical_load",
                "Even vertical load on the wall from permanent actions and wind.",
                unit="kN/m",
                symbol="q",
                required=False,
                default=0.0,
                default_reason="no load",
                hard_min=0.0,
            ),
            Param(
                "vertical_force",
                "Single vertical force on the wall, also from an anchor.",
                unit="kN",
                symbol="F",
                required=False,
                default=0.0,
                default_reason="no force",
                hard_min=0.0,
            ),
            Param(
                "force_distance",
                "Distance of this force from the leeward corner.",
                unit="m",
                symbol="a",
                required=False,
                default=0.0,
                default_reason="at the corner, where it does not help",
                hard_min=0.0,
            ),
            Param(
                "second_strength",
                "Racking strength of the sheets on the other side by the same method, if there are any.",
                unit="kN",
                symbol="F_v2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            RACKING_FORCE,
        ),
        outputs=(
            Output("design_capacity", "Design racking strength of the wall.", "kN", "F_v,d"),
            Output("utilization", "Utilization, 0 without a force.", "1", "U"),
            Output("uplift", "Tension at the windward end from the force, before vertical loads.", "kN", "F_t"),
            Output("base_spacing", "Basic spacing of the nails.", "mm", "s_0"),
            Output("shape_factor", "Factor for the shape of the wall.", "1", "k_d"),
            Output("load_factor", "Factor for the vertical load.", "1", "k_iq"),
            Output("spacing_factor", "Factor for the spacing.", "1", "k_s"),
            Output("side_factor", "Factor for sheets on both sides.", "1", "k_n"),
            Output("equivalent_load", "Even vertical load that was used.", "kN/m", "q_d"),
        ),
        formulas=(
            "F_v,d = F_f·b/s_0·k_d·k_iq·k_s·k_n",
            "s_0 = 9.7·d/ρ_k (s_0 in m, d in mm, ρ_k in kg/m³)",
            "k_d = b/h for b ≤ h, else (min(b, 4.8 m)/h)^0.4",
            "k_iq = 1 + (0.083·q_d - 0.0008·q_d²)·(2.4/b)^0.4, q_d = q + 2·a·F/b²",
            "k_s = 1/(0.86·s/s_0 + 0.57)",
            "k_n = 1, two sides: (F_max + 0.5·F_min)/F_max",
        ),
        assumptions=(
            "The nails stand at even distances around the sheets, at inner studs at most twice as far apart.",
            "Vertical loads or anchors hold the wall down as a whole.",
            "The factor for the vertical load stops growing at 51.9 kN/m, the top of its parabola.",
        ),
        limitations=(
            EC5_SCOPE,
            "Use one method for a whole building: National Annexes allow method A, method B or a method of their own.",
            "Joints between panels need a design strength of at least 2.5 kN/m.",
            "A stretch beside an opening is a wall of its own. Add the walls of a line.",
        ),
        sources=(en1995("9.2.4.3", "Equations 9.24 to 9.33."),),
        related=(
            "mechanical/J-7201",
            "mechanical/J-8202",
            "mechanical/J-8201",
        ),
        formula=_formula,
    )
)
