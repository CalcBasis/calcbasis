"""mechanical/J-4204 — low strength masonry buildings in earthquake zones (IS 13828)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IS_CATEGORY, IS_IMPORTANCE, IS_ZONE, is13828, scope_error

CALC_ID = "mechanical/J-4204"


_STOREYS = {  # 8.2.4 and 8.3.8: flat roof, then pitched roof with an attic
    ("brick", "cement"): {"B": (3, 2), "C": (3, 2), "D": (2, 1)},
    ("brick", "weak"): {"B": (3, 2), "C": (3, 2), "D": (2, 1)},
    ("stone", "cement"): {"B": (3, 2), "C": (2, 2), "D": (2, 2)},
    ("stone", "weak"): {"B": (2, 1), "C": (1, 1), "D": (1, 1)},
}
_BARS = {  # Table 4: by number of storeys, from the ground floor up, for categories B, C and D, in mm
    1: ((0, 0, 10),),
    2: ((0, 10, 12), (0, 10, 10)),
    3: ((12, 12, 12), (10, 10, 12), (10, 10, 10)),
}


def _formula(v, ctx):
    kind, storeys, storey = IS_CATEGORY[v["importance"]][v["zone"]], int(v["storeys"]), int(v["storey"])
    if kind == "E":
        raise scope_error(
            CALC_ID, "category E does not allow masonry of low strength.", "Use mechanical/J-4203 with better mortar."
        )
    if storey > storeys:
        raise scope_error(CALC_ID, "the wall lies above the top storey.", "Check storey and storeys.")
    brick, length, thick = v["masonry"] == "brick", v["wall_length"], v["wall_thickness"]
    most = _STOREYS[v["masonry"], v["mortar"]][kind][0 if v["roof"] == "flat" else 1]
    severe = kind == "D"
    limit = ((0.46, 0.42) if storeys == 1 else (0.37, 0.33))[severe]
    ratio = v["opening_width"] / length
    openings = [ratio / limit]
    if v["corner_distance"] is not None:
        openings.append((600.0 if severe else 230.0) / max(v["corner_distance"], 1.0))
    if v["pier_width"] is not None:
        openings.append((560.0 if severe else 450.0) / v["pier_width"])
    shape = [storeys / most, v["storey_height"] / 3.0]
    if brick:
        least = max(v["brick_length"] * (1.0 if storey == storeys else 1.5), 1000.0 * length / 16.0)
        shape.append(least / thick)
    else:
        shape += [thick / 450.0, length / 5.0]
    if max(openings) > 1.0 + 1e-9:
        ctx.warn("strengthen_openings", "The openings break Table 2. Line them with reinforced concrete (8.4.3).")
    if max(shape) > 1.0 + 1e-9:
        ctx.warn("breaks_rule", "The storeys, the height, the thickness or the length of the wall break the rules.")
    if not brick and kind == "B" and storeys == 2 and v["mortar"] == "weak":
        ctx.warn("add_bars", "The code advises vertical bars of 10 mm in both storeys of this stone building.")
    bar = float(_BARS[storeys][storey - 1]["BCD".index(kind)])
    out = {
        "utilization": max(openings + shape),
        "most_storeys": float(most),
        "opening_ratio": ratio,
        "opening_limit": limit,
        "bar_diameter": bar,
        "bar_area": math.pi * bar**2 / 4.0 * max(1.0, thick / 350.0),
    }
    out["least_thickness" if brick else "largest_thickness"] = least if brick else 450.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Low strength masonry buildings in earthquake zones (IS 13828)",
        version="1.0.0",
        summary="Checks a wall of a brick or stone building with weak mortar against the earthquake rules on storeys, thickness and openings, and gives the vertical bars at the corners.",
        keywords=(
            "low strength masonry",
            "random rubble",
            "mud mortar",
            "earthquake resistant features",
            "openings in walls",
            "低强度砌体",
            "毛石墙",
            "泥浆砌筑",
            "抗震构造",
            "门窗洞口",
            "IS 13828",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            IS_ZONE,
            IS_IMPORTANCE,
            Param(
                "masonry",
                "brick, or stone: random rubble and half-dressed stone.",
                kind="choice",
                choices=("brick", "stone"),
            ),
            Param(
                "mortar",
                "cement: cement and sand 1:6. weak: lime and sand 1:3, or mud.",
                kind="choice",
                choices=("cement", "weak"),
                required=False,
                default="weak",
                default_reason="on the safe side",
            ),
            Param(
                "storeys",
                "Full storeys of the building, without an attic.",
                symbol="n",
                hard_min=1.0,
                whole=True,
                hard_max=3.0,
            ),
            Param(
                "storey",
                "Storey of the wall, 1 for the ground floor.",
                symbol="k",
                hard_min=1.0,
                whole=True,
                hard_max=3.0,
            ),
            Param(
                "roof",
                "flat, or pitched: a pitched roof with an attic.",
                kind="choice",
                choices=("flat", "pitched"),
                required=False,
                default="flat",
                default_reason="flat roof",
            ),
            Param(
                "storey_height", "Height of the storey.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "wall_length",
                "Length of the wall between cross walls.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "brick_length",
                "Length of a brick.",
                unit="mm",
                symbol="l_u",
                required=False,
                default=230.0,
                default_reason="traditional brick",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_width", "Sum of the widths of the openings in this wall.", unit="m", symbol="b_o", hard_min=0.0
            ),
            Param(
                "corner_distance",
                "Distance of the first opening from the inside corner.",
                unit="mm",
                symbol="b_5",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "pier_width",
                "Least width of the masonry between two openings.",
                unit="mm",
                symbol="b_4",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest ratio of a rule. In order up to 1.", "1", "u"),
            Output("most_storeys", "Largest number of full storeys.", "1", "n_max"),
            Output("opening_ratio", "Openings over the length of the wall.", "1", "r_o"),
            Output("opening_limit", "Largest share of openings.", "1", "r_max"),
            Output("least_thickness", "Least thickness of a brick wall.", "mm", "t_min"),
            Output("largest_thickness", "Largest thickness of a stone wall.", "mm", "t_max"),
            Output("bar_diameter", "Vertical bar at each corner and junction, 0 when none is needed.", "mm", "d_v"),
            Output(
                "bar_area", "Area of bars at each corner, with the increase for walls above 350 mm.", "mm**2", "A_v"
            ),
        ),
        formulas=(
            "b_o/l ≤ r_max",
            "brick: t ≥ max(l/16, 1 brick in the top storey, 1.5 bricks below)",
            "stone: t ≤ 450 mm, l ≤ 5 m",
            "A_v = π·d_v²/4·max(1, t/350 mm)",
        ),
        assumptions=(
            "The category comes from Amendment 3 of 2005: by zone and importance factor, no longer by a seismic coefficient.",
            "A half brick is half the length of a brick.",
        ),
        limitations=(
            "Follows IS 13828:1993 with Amendments 1 to 3. Look for later amendments before you build.",
            "Every building needs a lintel band, a roof band, and a plinth band on soft or uneven ground, besides these checks.",
            "Bricks of at least 3.5 MPa. Stone walls need through stones at every 600 mm of height and 1.2 m of length.",
            "The distance between openings above each other is at least 600 mm, and a ventilator is at most 750 mm wide.",
        ),
        sources=(
            is13828("7.1, Table 1 (Amendment 3)", "Categories of buildings."),
            is13828("8.1 to 8.5, Tables 2 to 4 with Amendment 1", "Storeys, walls, openings, bands and vertical bars."),
        ),
        related=(
            "mechanical/J-4203",
            "mechanical/J-4205",
            "mechanical/J-4413",
        ),
        formula=_formula,
    )
)
