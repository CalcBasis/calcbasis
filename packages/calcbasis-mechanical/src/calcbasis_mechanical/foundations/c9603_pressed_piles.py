"""mechanical/C-9603 — Pressed piles below an existing building: number and pressing force (JGJ 123)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj123, positive

CALC_ID = "mechanical/C-9603"
SCOPE = "Follows JGJ 123-2012. Confirm the capacity of the pile by load tests on site."
LEAST_BARS = {200.0: 10.0, 250.0: 12.0, 300.0: 14.0, 350.0: 16.0}  # mm, four bars in a square pile (11.4.2)


def _formula(v, ctx):
    capacity, size, anchored = v["pile_capacity"], v["pile_size"], v["method"] == "anchored"
    count = max(math.ceil(v["added_load"] / capacity - 1e-9), 1)
    used = v["pile_count"]
    if used is None:
        used = float(count)
    elif used < count:
        ctx.warn("too_few_piles", f"The load needs {count} piles.")
    press = v["press_factor"] * capacity
    if v["press_factor"] < 2.0 * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the press must reach at least twice the capacity of the pile.",
            hint="JGJ 123-2012, 11.4.3 and 11.6.3.",
        )
    result = {
        "piles_needed": float(count),
        "piles_used": used,
        "load_per_pile": v["added_load"] / used,
        "utilization": 100.0 * v["added_load"] / (used * capacity),
        "press_force": press,
    }
    if v["holding_weight"] is not None:
        at_once = math.floor(v["holding_weight"] / press + 1e-9)
        result["piles_at_once"] = float(at_once)
        result["weight_utilization"] = 100.0 * press / v["holding_weight"]
        if at_once < 1:
            ctx.warn(
                "too_light",
                f"The part of the building weighs less than the press force of {press:.4g} kN. The press would lift it.",
            )
    result["segment_count"] = float(math.ceil(v["pile_length"] / v["segment_length"] - 1e-9))
    square = v["pile_type"] == "square_concrete"
    low, high = {
        ("square_concrete", True): (200.0, 350.0),
        ("square_concrete", False): (150.0, 350.0),
        ("steel_pipe", True): (100.0, 600.0),
        ("steel_pipe", False): (100.0, 600.0),
        ("concrete_pipe", True): (400.0, 600.0),
    }.get((v["pile_type"], anchored), (0.0, 0.0))
    if high == 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the standard has no concrete pipe piles for the pit method.",
            hint="Use square_concrete or steel_pipe.",
        )
    if not low * (1.0 - 1e-9) <= size <= high * (1.0 + 1e-9):
        ctx.warn("pile_size", f"The standard recommends {low:g} to {high:g} mm for this pile.")
    if square and size >= 200.0:
        result["least_bar"] = next(LEAST_BARS[s] for s in sorted(LEAST_BARS, reverse=True) if size >= s * (1.0 - 1e-9))
    if anchored:
        if not 1.0 <= v["segment_length"] <= 3.0:
            ctx.warn("segment_length", "The standard recommends segments of 1.0 to 3.0 m.")
        result |= {"hole_least": size + 100.0, "hole_largest": size + 200.0}
        if v["anchor_count"] is not None:
            result["anchor_pull"] = press / v["anchor_count"]
        if press < 400.0 * (1.0 - 1e-9):
            bolt = 24.0
        elif press <= 500.0 * (1.0 + 1e-9):
            bolt = 27.0
        else:
            bolt = None
            ctx.warn(
                "large_press_force",
                "The standard names anchor sizes only up to 500 kN. Calculate the anchors (C-8701 to C-8706).",
            )
        if bolt is not None:
            result |= {"anchor_size": bolt, "anchor_depth": max(12.0 * bolt, 300.0)}
        if v["cap_thickness"] is not None and v["cap_thickness"] < 400.0 * (1.0 - 1e-9):
            ctx.warn(
                "thin_cap",
                "The old cap should be at least 400 mm thick."
                + (
                    " Below 350 mm the hole needs crossed bars of 16 mm and a cover of 150 mm."
                    if v["cap_thickness"] < 350.0
                    else ""
                ),
            )
    if capacity > 1500.0 and v["pile_type"] != "steel_pipe":
        ctx.warn("large_pile_load", "Above 1500 kN the standard recommends steel pipes of 400 mm or more.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pressed piles below an existing building: number and pressing force (JGJ 123)",
        version="1.0.0",
        summary="Number of piles that are pressed through or below an existing footing, the force of the press, the anchors that hold the press and the rules for the piles, to JGJ 123-2012, 5.2, 11.4 and 11.6.",
        keywords=(
            "压桩时房子会不会被顶起来",
            "压桩反力",
            "building holds down the press",
            "pushes in new piles",
            "pressed pile",
            "jacked pile",
            "anchor pile",
            "underpinning",
            "existing building",
            "press force",
            "pit pile",
            "strengthening",
            "锚杆静压桩",
            "坑式静压桩",
            "静压桩",
            "既有建筑",
            "基础托换",
            "压桩力",
            "桩数",
            "JGJ 123",
        ),
        inputs=(
            Param(
                "method",
                "anchored: a press on the footing, held down by anchors. pit: a jack below the footing in a pit.",
                kind="choice",
                choices=("anchored", "pit"),
            ),
            positive(
                "added_load",
                "Characteristic load that the new piles carry. In an old footing they carry the whole added load (5.2.7).",
                "kN",
                "F_k",
            ),
            positive("pile_capacity", "Characteristic capacity of one pile.", "kN", "R_a"),
            Param(
                "pile_count",
                "Number of piles that you plan.",
                unit="1",
                symbol="n_1",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            Param(
                "pile_type", "Kind of pile.", kind="choice", choices=("square_concrete", "steel_pipe", "concrete_pipe")
            ),
            positive("pile_size", "Side or outer diameter of the pile.", "mm", "d"),
            positive("pile_length", "Length of the pile.", "m", "L"),
            positive(
                "segment_length", "Length of one segment. It must fit under the ceiling or in the pit.", "m", "l_s"
            ),
            positive(
                "press_factor",
                "Final press force over the capacity, at least 2.0.",
                "1",
                "K_p",
                default=2.0,
                default_reason="JGJ 123-2012, 11.4.3 and 11.6.3, least value",
            ),
            positive(
                "holding_weight", "Dead weight of the part of the building that holds the press down.", "kN", "W", False
            ),
            Param(
                "anchor_count",
                "Number of anchors that hold the press.",
                unit="1",
                symbol="n_a",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            positive("cap_thickness", "Thickness of the old footing, for the anchored method.", "mm", "h", False),
        ),
        outputs=(
            Output("piles_needed", "Number of piles that the load needs.", "1", "n"),
            Output("piles_used", "Number of piles in the checks.", "1", "n_u"),
            Output("utilization", "Load over the capacity of the piles.", "percent", "η"),
            Output("load_per_pile", "Load on one pile.", "kN", "Q_k"),
            Output("press_force", "Final press force.", "kN", "P_p"),
            Output("weight_utilization", "Press force over the weight that holds it.", "percent", "η_w"),
            Output("piles_at_once", "Number of piles that can be pressed at the same time.", "1", "n_p"),
            Output("segment_count", "Segments for one pile.", "1", "n_s"),
            Output("least_bar", "Least diameter of the four bars in a square pile.", "mm", "d_b"),
            Output("hole_least", "Least width of the hole in the footing.", "mm", "d_h1"),
            Output("hole_largest", "Largest width of the hole.", "mm", "d_h2"),
            Output("anchor_pull", "Pull in one anchor.", "kN", "T_a"),
            Output("anchor_size", "Anchor thread.", "mm", "M"),
            Output("anchor_depth", "Least depth of the anchors in the footing.", "mm", "l_m"),
        ),
        formulas=(
            "n = F_k/R_a, rounded up",
            "Q_k = F_k/n_u, η = Q_k/R_a",
            "P_p = K_p·R_a, K_p ≥ 2.0",
            "η_w = P_p/W, n_p = W/P_p, rounded down",
            "n_s = L/l_s, rounded up",
            "T_a = P_p/n_a, l_m = max(12·M, 300 mm)",
        ),
        assumptions=(
            "The load acts in the middle of the piles. For a moment use C-6001 with the places of the piles.",
            "The hole is 50 to 100 mm wider than the pile on each side.",
        ),
        limitations=(
            SCOPE,
            "Load tests must confirm the capacity (5.2.6).",
            "The old footing must carry the press force and the new pile forces: check bending, shear and punching.",
            "Do not use several presses at the same time on one footing (11.4.3).",
            "The press must hold for at least five minutes at the final depth.",
            "The cap reaches 300 mm beyond the outer piles, and the pile heads reach 50 to 100 mm into it.",
        ),
        sources=(
            jgj123(
                "5.2.4 to 5.2.7, 11.4.2, 11.4.3, 11.6.2 and 11.6.3", "Number of piles, press force, anchors and sizes."
            ),
        ),
        related=(
            "mechanical/C-6001",
            "mechanical/C-6003",
            "mechanical/C-9601",
            "mechanical/C-8701",
        ),
        formula=_formula,
    )
)
