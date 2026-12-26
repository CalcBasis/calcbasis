"""mechanical/J-1303 — wind moment of an outer wall between floors (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003, missing

CALC_ID = "mechanical/J-1303"


# basic pressure in kN/m2, storey height and total height in m, Table 4.2.6
_LIMITS = ((0.4, 4.0, 28.0), (0.5, 4.0, 24.0), (0.6, 4.0, 18.0), (0.7, 3.5, 18.0))


def _formula(v, ctx):
    load = v["wind_pressure"] * v["strip_width"]
    out = {"line_load": load, "moment": load * v["storey_height"] ** 2 / 12.0}
    names = ("basic_pressure", "total_height", "opening_share", "roof_weight")
    given = [n for n in names if v[n] is not None]
    if not given and v["block_thickness"] is None:
        return out
    if len(given) < len(names):
        lacking = ", ".join(n for n in names if v[n] is None)
        raise missing(
            CALC_ID, f"the exemption also needs {lacking}.", "Give all of them, or none for the moment alone."
        )
    if v["block_thickness"] is not None:
        storey, total = (2.8, 19.6) if v["block_thickness"] >= 190.0 and v["basic_pressure"] <= 0.7 else (0.0, 0.0)
    else:
        row = next((r for r in _LIMITS if v["basic_pressure"] <= r[0] + 1e-9), None)
        storey, total = row[1:] if row else (0.0, 0.0)
    out["storey_limit"], out["total_limit"] = storey, total
    out["may_leave_out"] = float(
        v["opening_share"] <= 2.0 / 3.0 + 1e-9
        and v["roof_weight"] >= 0.8 - 1e-9
        and v["storey_height"] <= storey + 1e-9
        and v["total_height"] <= total + 1e-9
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind moment of an outer wall between floors (GB 50003)",
        version="1.0.0",
        summary="Bending moment that wind causes in the outer wall of a rigid masonry building of several storeys, and whether the wind may be left out for its height, openings, roof weight and wind pressure.",
        keywords=(
            "wind moment",
            "outer wall",
            "masonry wall",
            "storey height",
            "wind load exemption",
            "风荷载弯矩",
            "外墙",
            "刚性方案",
            "可不考虑风荷载",
            "层高",
            "总高",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "wind_pressure",
                "Design wind pressure on the wall, with its load factor.",
                unit="kN/m**2",
                symbol="w_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strip_width",
                "Width of wall that carries the wind, for example the distance between window axes.",
                unit="m",
                symbol="B",
                required=False,
                default=1.0,
                default_reason="a strip of 1 m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "storey_height", "Height of the storey.", unit="m", symbol="H_i", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "basic_pressure",
                "Basic wind pressure of the place, for the exemption.",
                unit="kN/m**2",
                symbol="w_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "total_height",
                "Total height of the building, for the exemption.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_share",
                "Share of the openings in the horizontal section of the wall, for the exemption.",
                symbol="r_o",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "roof_weight",
                "Own weight of the roof, for the exemption.",
                unit="kN/m**2",
                symbol="g_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "block_thickness",
                "Thickness of the outer wall if it is of concrete blocks. A rule of its own then holds.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("moment", "Bending moment at the floor and at mid height of the storey.", "kN*m", "M"),
            Output("line_load", "Design wind load along the height of the strip.", "kN/m", "w"),
            Output("may_leave_out", "1: the wind may be left out. 0: it counts.", "1", "k_w"),
            Output("storey_limit", "Largest storey height for the exemption.", "m", "H_i1"),
            Output("total_limit", "Largest total height for the exemption.", "m", "H_1"),
        ),
        formulas=(
            "M = w·H_i²/12, w = w_d·B",
            "wind left out: r_o ≤ 2/3, g_r ≥ 0.8 kN/m², H_i ≤ H_i1 and H ≤ H_1",
            "H_i1, H_1 = 4.0, 28 m for w_0 ≤ 0.4; 4.0, 24 m for 0.5; 4.0, 18 m for 0.6; 3.5, 18 m for 0.7 kN/m²",
            "block walls of h ≥ 190 mm: H_i1, H_1 = 2.8, 19.6 m for w_0 ≤ 0.7 kN/m²",
        ),
        assumptions=(
            "Between two rows of Table 4.2.6 the limits of the higher wind pressure are taken, and below 0.4 kN/m² those of 0.4.",
            "For block walls the rules on openings and roof weight are kept as well.",
            "A limit of zero means that the wind always counts.",
        ),
        limitations=(
            SCOPE,
            "Holds for the rigid scheme only (mechanical/J-1301).",
            "Suction and pressure are checked separately with their own design pressures; they come from the load calculations.",
            "Gable walls and free standing walls are not covered.",
        ),
        sources=(gb50003("4.2.6", "Eq. 4.2.6, conditions for leaving out the wind, and Table 4.2.6 with its note."),),
        related=(
            "mechanical/J-1301",
            "mechanical/J-1304",
            "mechanical/J-2001",
            "mechanical/J-2202",
        ),
        formula=_formula,
    )
)
