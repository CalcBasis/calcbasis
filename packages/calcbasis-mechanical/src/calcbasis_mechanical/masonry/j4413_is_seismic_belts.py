"""mechanical/J-4413 — seismic belts and corner bars for existing masonry (IS 13935)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import IS_CATEGORY, IS_IMPORTANCE, IS_ZONE, is13935, scope_error

CALC_ID = "mechanical/J-4413"


_WIRE = {10: 3.25, 12: 2.64, 13: 2.34, 14: 2.03}  # gauge and diameter in mm, notes of Table 6
_BELTS = {  # Table 6: gauge, wires and height in mm, for walls up to 5, 6, 7 and 8 m
    "B": ((14, 9, 250), (13, 9, 250), (12, 9, 250), (10, 9, 250)),
    "C": ((13, 9, 250), (12, 9, 250), (10, 10, 280), (10, 14, 380)),
    "D": ((12, 9, 250), (10, 10, 280), (10, 14, 380), (10, 18, 460)),
    "E": ((10, 10, 280), (10, 14, 380), (10, 18, 460), (10, 23, 580)),
}
_NONE = (0, 0, 0)
_CORNERS = {  # Table 7: bar in mm, wires of gauge 10 and width in mm; by storeys, from the ground floor up
    1: {"D": ((10, 10, 300),), "E": ((12, 14, 400),)},
    2: {"D": ((12, 14, 400), (10, 10, 300)), "E": ((16, 0, 0), (12, 14, 400))},
    3: {
        "C": ((12, 14, 400), (10, 10, 300), (10, 10, 300)),
        "D": ((12, 14, 400), (12, 14, 400), (10, 10, 300)),
        "E": ((16, 25, 650), (16, 25, 650), (12, 14, 400)),
    },
}


def _formula(v, ctx):
    kind, storeys, storey, length = (
        IS_CATEGORY[v["importance"]][v["zone"]],
        int(v["storeys"]),
        int(v["storey"]),
        v["wall_length"],
    )
    if storey > storeys:
        raise scope_error(CALC_ID, "the wall lies above the top storey.", "Check storey and storeys.")
    if length > 8.0 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "Table 6 ends at walls of 8 m.", "Add a cross wall or a buttress first.")
    column = next(i for i, limit in enumerate((5.0, 6.0, 7.0, 8.0)) if length <= limit * (1.0 + 1e-9))
    gauge, wires, height = _BELTS[kind][column]
    rows = _CORNERS[storeys].get(kind)
    bar, corner_wires, width = rows[storey - 1] if rows else _NONE
    return {
        "wires": float(wires),
        "wire_diameter": _WIRE[gauge],
        "belt_height": float(height),
        "belt_steel": wires * math.pi * _WIRE[gauge] ** 2 / 4.0,
        "faces": 1.0 if length < 5.0 * (1.0 - 1e-9) else 2.0,
        "corner_bar": float(bar),
        "corner_wires": float(corner_wires),
        "corner_width": float(width),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic belts and corner bars for existing masonry (IS 13935)",
        version="1.0.0",
        summary="Weld mesh of the horizontal belts and the vertical bars or mesh at the corners that strengthen an existing masonry building against earthquakes.",
        keywords=(
            "seismic belt",
            "retrofit",
            "weld mesh",
            "ferrocement splint",
            "vertical bars at corners",
            "抗震加固",
            "钢丝网圈带",
            "焊接网",
            "转角竖筋",
            "既有砌体",
            "IS 13935",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            IS_ZONE,
            IS_IMPORTANCE,
            Param(
                "wall_length",
                "Length of the wall between cross walls.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("storeys", "Number of storeys.", symbol="n", hard_min=1.0, whole=True, hard_max=3.0),
            Param(
                "storey",
                "Storey of the wall, 1 for the ground floor.",
                symbol="k",
                hard_min=1.0,
                whole=True,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("wires", "Number of long wires in the mesh of the belt.", "1", "n_w"),
            Output("wire_diameter", "Diameter of the wires.", "mm", "d_w"),
            Output("belt_height", "Height of the belt.", "mm", "h_b"),
            Output("belt_steel", "Area of the long wires.", "mm**2", "A_b"),
            Output(
                "faces",
                "2: belts on both faces of the wall. 1: the outer face will do, with ties across the rooms.",
                "1",
                "n_f",
            ),
            Output(
                "corner_bar", "Diameter of the single vertical bar at each corner, 0 when none is needed.", "mm", "d_v"
            ),
            Output(
                "corner_wires",
                "Wires of a vertical mesh that can stand in for the bar, 0 when there is none.",
                "1",
                "n_v",
            ),
            Output("corner_width", "Width of that mesh on each side of the corner, 0 when there is none.", "mm", "b_v"),
        ),
        formulas=("A_b = n_w·π·d_w²/4",),
        assumptions=(
            "The category follows from the zone and the importance factor as in IS 4326 and Amendment 3 of IS 13828.",
            "The wires stand 25 mm apart.",
        ),
        limitations=(
            "Follows IS 13935:2009. Look for later amendments before you build.",
            "Bars of 415 MPa. Another mesh with the same area of long wires may be used.",
            "The belts run above the lintels, below the floors and at the eaves. A concrete slab makes the belt under it needless, and a plinth belt is needed only for plinths above 900 mm.",
            "The walls themselves, their connection and the footing need their own survey.",
        ),
        sources=(
            is13935("11.3, Table 6", "Places of the belts and their mesh."),
            is13935("11.4, 11.5, Table 7", "Vertical belts and bars at the corners."),
        ),
        related=(
            "mechanical/J-4203",
            "mechanical/J-4204",
            "mechanical/J-4411",
        ),
        formula=_formula,
    )
)
