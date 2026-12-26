"""mechanical/J-4202 — simple masonry buildings in earthquakes: storeys and wall area (EN 1998-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import en1998_1
from ._common import missing, scope_error, wrong

CALC_ID = "mechanical/J-4202"


_LEVELS = (0.07, 0.10, 0.15, 0.20)
_SHARES = {  # percent, Table 9.3; a short row ends where the code accepts no such building
    "plain": {1: (2.0, 2.0, 3.5), 2: (2.0, 2.5, 5.0), 3: (3.0, 5.0), 4: (5.0,)},
    "confined": {2: (2.0, 2.5, 3.0, 3.5), 3: (2.0, 3.0, 4.0), 4: (4.0, 5.0), 5: (6.0,)},
    "reinforced": {2: (2.0, 2.0, 2.0, 3.5), 3: (2.0, 2.0, 3.0, 5.0), 4: (3.0, 4.0, 5.0), 5: (4.0, 5.0)},
}


def _formula(v, ctx):
    kind, storeys, level = v["masonry"], int(v["storeys"]), v["ground_acceleration"]
    if v["plan_width"] > v["plan_length"]:
        raise wrong(CALC_ID, "plan_width is above plan_length.", "Give the longer side as plan_length.")
    if kind == "plain" and level > 0.20 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "plain masonry ends at a_g·S = 0.20 g.", "Use confined or reinforced masonry.")
    factor = 1.0
    if v["long_walls"] == "yes":
        if v["average_length"] is None:
            raise missing(CALC_ID, "long_walls needs average_length.", "Give the average length of the shear walls.")
        factor = min(max(1.0 + (v["average_length"] - 2.0) / 4.0, 1.0), 2.0)
    rows = _SHARES[kind]
    row = rows.get(max(storeys, min(rows)), ())
    column = next((i for i, top in enumerate(_LEVELS) if level <= top * factor * (1.0 + 1e-9)), 4)
    if column >= len(row):
        raise scope_error(
            CALC_ID,
            "Table 9.3 accepts no simple building with this many storeys at this acceleration.",
            "Verify the building by calculation (9.6), or use fewer storeys or a stronger type of masonry.",
        )
    share = row[column] / 100.0
    area = share * v["floor_area"]
    ratio, recess = v["plan_width"] / v["plan_length"], v["recess_area"] / v["floor_area"]
    use = max(area / v["walls_x"], area / v["walls_y"], 0.25 / ratio, recess / 0.15)
    if use > 1.0 + 1e-9:
        ctx.warn("not_simple", "A rule fails, so the building needs a seismic verification (9.6).")
    return {
        "utilization": use,
        "least_share": share,
        "least_area": area,
        "share_x": v["walls_x"] / v["floor_area"],
        "share_y": v["walls_y"] / v["floor_area"],
        "length_factor": factor,
        "plan_ratio": ratio,
        "recess_share": recess,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Simple masonry buildings in earthquakes: storeys and wall area (EN 1998-1)",
        version="1.0.0",
        summary="Whether a masonry building may do without a seismic calculation: allowed storeys, least area of shear walls in both directions and the shape of the plan.",
        keywords=(
            "simple masonry building",
            "shear wall area",
            "number of storeys",
            "simple rules",
            "简单砌体房屋",
            "剪力墙面积",
            "允许层数",
            "欧标抗震",
            "EN 1998-1",
            "Eurocode 8",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "masonry",
                "Type of masonry. plain: to EN 1998-1.",
                kind="choice",
                choices=("plain", "confined", "reinforced"),
            ),
            Param(
                "storeys",
                "Storeys above ground, without a roof space.",
                symbol="n",
                hard_min=1.0,
                whole=True,
                hard_max=5.0,
            ),
            Param(
                "ground_acceleration",
                "Design ground acceleration with the soil factor, a_g·S, as a multiple of g.",
                symbol="a_gS",
                hard_min=0.0,
            ),
            Param(
                "floor_area",
                "Floor area of a storey.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "walls_x",
                "Area of the shear walls along x.",
                unit="m**2",
                symbol="A_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "walls_y",
                "Area of the shear walls along y.",
                unit="m**2",
                symbol="A_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "long_walls",
                "yes: at least 70 percent of the shear walls are longer than 2 m.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="no bonus for long walls",
            ),
            Param(
                "average_length",
                "Average length of the shear walls, for long_walls.",
                unit="m",
                symbol="l_av",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plan_length", "Longer side of the plan.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "plan_width", "Shorter side of the plan.", unit="m", symbol="B", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "recess_area",
                "Area of recesses or projections from the rectangle.",
                unit="m**2",
                symbol="A_r",
                required=False,
                default=0.0,
                default_reason="rectangular plan",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("least_share", "Least area of the walls in each direction over the floor area.", "1", "p_min"),
            Output("least_area", "Least area of the walls in each direction.", "m**2", "A_min"),
            Output("share_x", "Share of the walls along x.", "1", "p_x"),
            Output("share_y", "Share of the walls along y.", "1", "p_y"),
            Output("length_factor", "Factor k for long walls.", "1", "k"),
            Output("plan_ratio", "Short side over long side; at least 0.25.", "1", "r_p"),
            Output("recess_share", "Area of the recesses over the floor area; at most 0.15.", "1", "r_r"),
        ),
        formulas=(
            "A_min = p_min·A_f, p_min from Table 9.3 for n and a_gS/k",
            "k = 1 + (l_av − 2)/4 ≤ 2",
            "u = max(A_min/A_x, A_min/A_y, 0.25/r_p, r_r/0.15)",
        ),
        assumptions=(
            "Recommended values of the code. Units of at least 12 MPa in plain masonry and 5 MPa in confined and reinforced masonry.",
            "One storey of confined or reinforced masonry uses the row for two storeys.",
        ),
        limitations=(
            "EN 1998-1:2004, the first generation, with its recommended values. Read your National Annex.",
            "Importance classes I and II only, and walls that meet 9.2 and 9.5 (mechanical/J-4201).",
            "The code also asks for two long parallel walls in each direction, walls from top to bottom that carry 75 percent of the load, and no more than 20 percent change of mass and wall area between storeys. Check these by hand.",
        ),
        sources=(en1998_1("9.7.1, 9.7.2", "Table 9.3 with the factor k, and the rules for the plan."),),
        related=(
            "mechanical/J-4201",
            "mechanical/J-2408",
            "mechanical/J-3507",
        ),
        formula=_formula,
    )
)
