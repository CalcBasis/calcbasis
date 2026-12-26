"""mechanical/J-8001 — shear wall length of small timber frame buildings by the prescriptive rules (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, missing, scope_error, wrong

CALC_ID = "mechanical/J-8001"


# Storeys at most, distance of the walls in m, then the factor by the number of storeys above
_QUAKE = {  # Table 9.1.7-1, m of wall per m² of floor
    "6": (3, 10.6, (0.02, 0.03, 0.04)),
    "7_010g": (3, 10.6, (0.05, 0.09, 0.14)),
    "7_015g": (3, 7.6, (0.08, 0.15, 0.23)),
    "8_020g": (2, 7.6, (0.10, 0.20)),
}
_WIND = (  # Table 9.1.7-2: wind pressure for roughness A to D, then m of wall per m of the face
    ((None, 0.30, 0.40, 0.50), 3, 10.6, (0.34, 0.68, 1.03)),
    ((None, 0.35, 0.50, 0.60), 3, 10.6, (0.40, 0.80, 1.20)),
    ((0.35, 0.45, 0.60, 0.70), 3, 7.6, (0.51, 1.03, 1.54)),
    ((0.40, 0.55, 0.75, 0.80), 2, 7.6, (0.62, 1.25)),
)


def _formula(v, ctx):
    above = v["storeys"] - v["storey"]
    if above < 0.0:
        raise wrong(CALC_ID, "the storey lies above the building.", "Count the storeys from 1 at the ground.")
    column = "ABCD".index(v["terrain"])
    row = next((r for r in _WIND if (r[0][column] or 0.0) >= v["wind_pressure"] * (1.0 - 1e-9)), None)
    if row is None:
        raise scope_error(CALC_ID, "the wind pressure is above Table 9.1.7-2.", "Design the walls by calculation.")
    quake = _QUAKE[v["intensity"]]
    if v["storeys"] > min(quake[0], row[1]):
        raise scope_error(
            CALC_ID,
            f"the prescriptive rules allow at most {min(quake[0], row[1])} storeys here.",
            "Design the walls by calculation (mechanical/J-8004).",
        )
    over = [
        text
        for text, bad in (
            ("floor area above 600 m²", v["floor_area"] > 600.0),
            ("storey higher than 3.6 m", v["storey_height"] > 3.6),
            ("live load above 2.5 kN/m²", v["floor_load"] > 2.5),
            ("span above 12 m", v["clear_span"] > 12.0),
            ("roof slope outside 1:12 to 1:1", not 1.0 / 12.0 - 1e-9 <= v["roof_slope"] <= 1.0 + 1e-9),
        )
        if bad
    ]
    if over:
        raise scope_error(
            CALC_ID, "9.1.6 rules out the prescriptive design: " + ", ".join(over) + ".", "Design by calculation."
        )
    factor = {"one_side": 1.0, "both_sides": 0.5, "gypsum": 2.0}.get(v["sheathing"])
    if factor is None:
        if v["panel_strength"] is None:
            raise missing(CALC_ID, "another kind of wall needs panel_strength.", "Give its design shear strength.")
        factor = 3.5 / v["panel_strength"]
    topping = 1.2 if v["concrete_topping"] == "yes" else 1.0
    seismic = factor * topping * quake[2][int(above)] * v["floor_area"]
    wind = factor * row[3][int(above)] * v["facing_length"]
    need, distance = max(seismic, wind), min(quake[1], row[2])
    out = {
        "required_length": need,
        "seismic_length": seismic,
        "wind_length": wind,
        "largest_distance": distance,
        "sheathing_factor": factor,
    }
    if v["wall_length"] is not None:
        out["utilization"] = need / v["wall_length"]
        if need > v["wall_length"] * (1.0 + 1e-9):
            ctx.warn("short_walls", "The shear walls are too short for the prescriptive rules.")
    if v["wall_distance"] is not None and v["wall_distance"] > distance * (1.0 + 1e-9):
        ctx.warn("walls_far_apart", "The shear walls stand too far apart.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear wall length of small timber frame buildings by the prescriptive rules (GB 50005)",
        version="1.0.0",
        summary="Checks whether a light timber frame building of up to three storeys may follow the prescriptive rules, and gives the least length and the largest distance of its shear walls for earthquakes and wind.",
        keywords=(
            "prescriptive design",
            "light timber frame",
            "shear wall length",
            "conventional construction",
            "构造设计",
            "剪力墙最小长度",
            "轻型木结构",
            "剪力墙间距",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param("storeys", "Number of storeys, up to 3.", symbol="n", hard_min=1.0, whole=True),
            Param(
                "storey",
                "Storey of the walls, 1 at the ground.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="ground floor",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "floor_area",
                "Largest floor area of a storey.",
                unit="m**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "facing_length",
                "Length of the building at right angles to these walls: the face that the wind meets.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "intensity",
                "Earthquake intensity and design ground acceleration.",
                kind="choice",
                choices=("6", "7_010g", "7_015g", "8_020g"),
            ),
            Param(
                "wind_pressure", "Basic wind pressure.", unit="kPa", symbol="w_0", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "terrain",
                "Ground roughness of GB 50009. A: coast. B: open country. C: town. D: city with tall buildings.",
                kind="choice",
                choices=("A", "B", "C", "D"),
                required=False,
                default="B",
                default_reason="open country and suburbs",
            ),
            Param(
                "sheathing",
                "one_side: wood panels of 9.5 mm on one face, nails at 150 mm. both_sides: on both faces. gypsum: gypsum board on both faces. other: give panel_strength.",
                kind="choice",
                choices=("one_side", "both_sides", "gypsum", "other"),
                required=False,
                default="one_side",
                default_reason="the reference wall of the tables",
            ),
            Param(
                "panel_strength",
                "Design shear strength of another wall, from mechanical/J-8004.",
                unit="kN/m",
                symbol="f_vt",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "concrete_topping",
                "Floors with a concrete topping.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="bare timber floors",
            ),
            Param(
                "wall_length",
                "Length of the shear walls of this storey in this direction.",
                unit="m",
                symbol="l_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_distance",
                "Largest distance between these walls.",
                unit="m",
                symbol="a_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "storey_height",
                "Height of a storey.",
                unit="m",
                symbol="h_s",
                required=False,
                default=3.0,
                default_reason="a usual house",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_load",
                "Characteristic live load of the floors.",
                unit="kPa",
                symbol="q_k",
                required=False,
                default=2.0,
                default_reason="homes",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clear_span",
                "Largest clear span of a load-bearing member.",
                unit="m",
                symbol="l_n",
                required=False,
                default=6.0,
                default_reason="a usual house",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roof_slope",
                "Slope of the roof, rise over run.",
                symbol="i_r",
                required=False,
                default=0.5,
                default_reason="a usual pitched roof",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "required_length", "Least length of the shear walls of this storey in this direction.", "m", "l_min"
            ),
            Output("seismic_length", "Least length for earthquakes.", "m", "l_E"),
            Output("wind_length", "Least length for wind.", "m", "l_W"),
            Output("largest_distance", "Largest distance between shear walls.", "m", "a_max"),
            Output("sheathing_factor", "Factor for the kind of wall.", "1", "k_s"),
            Output("utilization", "Least length over the length that is there.", "1", "u"),
        ),
        formulas=(
            "l_E = k_s·k_c·c_E·A",
            "l_W = k_s·c_W·L",
            "l_min = max(l_E, l_W)",
            "k_s = 1, 0.5 (both sides), 2 (gypsum) or 3.5/f_vt; k_c = 1.2 with a concrete topping",
        ),
        assumptions=(
            "Wall lengths are measured along the walls of one direction in one storey. Repeat the check for the other direction.",
            "Between the printed wind pressures the next higher row applies.",
        ),
        limitations=(
            GB_SCOPE,
            "9.1.8 also asks for wall pieces of at least 0.6 m with a height of at most 4 times their length, at most 6.4 m between pieces on one line and 2.4 m from a corner to the first piece, and at most 1.2 m of shift along one wall.",
            "9.1.9 limits shifts between storeys, open fronts, steps in floors and holes in floors (30 % of the area, half of the distance between walls).",
            "Snow or live load on the roof above 0.5 kN/m² and eaves above 1.2 m (0.4 m at gables) also rule the method out.",
            "For a crawl space below the ground floor take the length of the ground floor.",
        ),
        sources=(gb50005("9.1.6 to 9.1.9", "Tables 9.1.7-1 and 9.1.7-2 with their notes."),),
        related=(
            "mechanical/J-8004",
            "mechanical/J-8007",
            "mechanical/J-9101",
        ),
        formula=_formula,
    )
)
