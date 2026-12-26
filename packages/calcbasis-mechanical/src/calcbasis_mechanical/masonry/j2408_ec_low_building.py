"""mechanical/J-2408 — masonry building of up to three storeys by the simplified method (Eurocode 6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, en1996_3, missing, scope_error

CALC_ID = "mechanical/J-2408"


_STRENGTHS = (2.0, 4.0, 6.0, 8.0)
_CONSTANT = {  # Table A.1, m²/kN: a row for each load ratio, a column for each strength above
    0.2: (0.0192, 0.0095, 0.0064, 0.0048),
    0.3: (0.0128, 0.0064, 0.0042, 0.0032),
    0.4: (0.0095, 0.0048, 0.0032, 0.0024),
    0.5: (0.0075, 0.0038, 0.0025, 0.0019),
    0.6: (0.0095, 0.0048, 0.0032, 0.0024),
    0.7: (0.0128, 0.0064, 0.0042, 0.0032),
}


def _between(points, values, x: float) -> float:
    k = next(i for i in range(1, len(points)) if x <= points[i])
    share = (x - points[k - 1]) / (points[k] - points[k - 1])
    return values[k - 1] + share * (values[k] - values[k - 1])


def _shear_walls(v, ctx) -> dict:
    wind, width, ratio, height = v["wind_load"], v["wind_width"], v["load_ratio"], v["building_height"]
    if wind is None or width is None or ratio is None:
        raise missing(
            CALC_ID, "the shear walls need more input.", "Give wind_load, wind_width and load_ratio, or leave out webs."
        )
    strength = min(v["strength"], 8.0)
    if strength < 2.0 or not 0.2 - 1e-9 <= ratio <= 0.7 + 1e-9 or wind > 1.3 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            "the rule for shear walls needs f_d from 2 MPa, a load ratio of 0.2 to 0.7 and wind up to 1.3 kN/m².",
            "Check the shear walls with mechanical/J-2403 or J-2409.",
        )
    ratio = min(max(ratio, 0.2), 0.7)
    constant = _between(tuple(_CONSTANT), [_between(_STRENGTHS, row, strength) for row in _CONSTANT.values()], ratio)
    present = sum(
        w["thickness"] / 1000.0 * w["length"] ** 2 for w in v["webs"] if w["length"] > 0.2 * height * (1.0 + 1e-9)
    )
    if present == 0.0:
        raise scope_error(CALC_ID, "no web is longer than a fifth of the building height.", "Use longer shear walls.")
    needed = constant * (1.0 if v["profile"] == "rectangular" else 0.67) * wind * width * height**2
    if needed > present * (1.0 + 1e-9):
        ctx.warn("few_shear_walls", "The shear walls are too short to leave out the check for wind.")
    return {
        "shear_ratio": needed / present,
        "webs_present": present,
        "webs_needed": needed,
        "table_value": constant,
    }


def _formula(v, ctx):
    thickness, height = v["wall_thickness"], v["building_height"]
    slenderness = 1000.0 * v["effective_height"] / (v["effective_thickness"] or thickness)
    limits = (
        ("more than three storeys", v["storeys"], 3.0),
        ("a storey higher than 3.0 m", v["storey_height"], 3.0),
        ("a building higher than three times its width", height, 3.0 * v["smallest_width"]),
        ("a floor span above 6.0 m", v["floor_span"], 6.0),
        ("a roof span above 6.0 m, or 12.0 m for a light roof", v["roof_span"], 12.0 if v["roof"] == "light" else 6.0),
        ("a variable load above 5.0 kN/m²", v["live_load"], 5.0),
        ("a slenderness above 21", slenderness, 21.0),
        ("a bearing below two thirds of the wall or 85 mm", max(thickness / 1.5, 85.0), v["bearing"]),
    )
    broken = [text for text, value, most in limits if value > most * (1.0 + 1e-9)]
    if broken:
        raise scope_error(
            CALC_ID, f"the method does not allow {'; '.join(broken)}.", "Use mechanical/J-2407 or mechanical/J-2401."
        )
    factor = 0.50 if slenderness <= 18.0 * (1.0 + 1e-9) else 0.36
    capacity = factor * v["strength"] * thickness
    if v["vertical_force"] > capacity:
        ctx.warn("overloaded", "The vertical load is above what the wall carries.")
    out = {
        "utilization": v["vertical_force"] / capacity,
        "capacity": capacity,
        "factor": factor,
        "slenderness": slenderness,
    }
    return out | _shear_walls(v, ctx) if v["webs"] else out


register(
    Calculation(
        id=CALC_ID,
        name="Masonry building of up to three storeys by the simplified method (Eurocode 6)",
        version="1.0.0",
        summary="Vertical load that a wall carries in a low building, with the conditions of the method, and the length of shear walls that makes a check for wind unnecessary.",
        keywords=(
            "simplified method",
            "three storeys",
            "low-rise masonry",
            "shear walls without wind check",
            "EN 1996-3",
            "简化计算",
            "三层以下",
            "低层砌体房屋",
            "剪力墙布置",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "vertical_force",
                "Design load per metre of the wall.",
                unit="kN/m",
                symbol="N_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            EC_DESIGN_STRENGTH,
            Param(
                "effective_height",
                "Effective height (mechanical/J-2407).",
                unit="m",
                symbol="h_ef",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_thickness",
                "Effective thickness. Without it the thickness of the wall.",
                unit="mm",
                symbol="t_ef",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("storeys", "Storeys above the ground.", symbol="n_st", hard_min=1.0, whole=True),
            Param(
                "storey_height",
                "Clear height of the storey.",
                unit="m",
                symbol="h_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "building_height",
                "Height of the building.",
                unit="m",
                symbol="h_tot",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "smallest_width",
                "Smaller plan dimension of the building.",
                unit="m",
                symbol="b_min",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_span",
                "Largest clear span of the floors.",
                unit="m",
                symbol="l_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roof_span", "Clear span of the roof.", unit="m", symbol="l_r", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "roof",
                "light: a light roof such as timber trusses. heavy: any other roof.",
                kind="choice",
                choices=("light", "heavy"),
            ),
            Param(
                "live_load",
                "Largest characteristic variable load on floors and roof.",
                unit="kPa",
                symbol="q_k",
                hard_min=0.0,
            ),
            Param(
                "bearing",
                "Depth of the bearing of the floors on the wall.",
                unit="mm",
                symbol="a_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "webs",
                "Webs of the shear walls in one direction, without flanges. Give them for the check of the shear walls.",
                kind="table",
                fields=(
                    Param(
                        "thickness",
                        "Thickness of the web.",
                        unit="mm",
                        symbol="t_w",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "length", "Length of the web.", unit="m", symbol="l_w", hard_min=0.0, hard_min_exclusive=True
                    ),
                ),
                min_rows=1,
                max_rows=50,
                required=False,
            ),
            Param(
                "wind_load",
                "Characteristic wind load, for the shear walls.",
                unit="kPa",
                symbol="w_Ek",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wind_width",
                "Width of the building across the wind.",
                unit="m",
                symbol="l_by",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_ratio",
                "Mean of N_Ed/(A·f_d) of the shear walls.",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "profile",
                "Shape of the shear walls. i_shaped: with flanges larger than 0.4·t·l.",
                kind="choice",
                choices=("rectangular", "i_shaped"),
                required=False,
                default="rectangular",
                default_reason="safe choice",
            ),
        ),
        outputs=(
            Output("utilization", "Vertical load over what the wall carries. Safe up to 1.", "1", "u"),
            Output("capacity", "Load per metre that the wall carries.", "kN/m", "N_Rd"),
            Output("factor", "Factor for slenderness.", "1", "c_A"),
            Output("slenderness", "Slenderness ratio.", "1", "λ"),
            Output("shear_ratio", "Shear walls needed over shear walls present. Safe up to 1.", "1", "u_s"),
            Output("webs_present", "Sum of t·l² of the webs that count.", "m**3", "S_w"),
            Output("webs_needed", "Sum that makes a check for wind unnecessary.", "m**3", "S_req"),
            Output("table_value", "Constant from Table A.1.", "m**2/kN", "c_t"),
        ),
        formulas=(
            "N_Rd = c_A·f_d·t",
            "c_A = 0.50 for λ ≤ 18, 0.36 for 18 < λ ≤ 21, λ = h_ef/t_ef",
            "S_w = Σ t_w·l_w², webs with l_w > 0.2·h_tot",
            "S_req = c_t·c_i·w_Ek·l_by·h_tot²",
            "c_i = 1.0 rectangular, 0.67 with flanges",
            "u_s = S_req/S_w",
        ),
        assumptions=(
            "Floors and roof hold the walls sideways, on their own or with ring beams.",
            "At least two shear walls stand in each direction, about symmetrical in plan, and their centre lines do not meet in one point.",
        ),
        limitations=(
            EC_SCOPE,
            "For the shear wall rule the walls must carry load, and their vertical check is done with 0.8 of the characteristic strength: enter 0.8·f_d for that run.",
            "Check both directions of the building.",
            "Annex A is informative; your National Annex may replace it.",
        ),
        sources=(
            en1996_3(
                "Annex A", "Conditions of A.1, equation A.1, and equation A.2 with Table A.1 for the shear walls."
            ),
        ),
        related=(
            "mechanical/J-2407",
            "mechanical/J-2401",
            "mechanical/J-2403",
            "mechanical/J-2409",
        ),
        formula=_formula,
    )
)
