"""mechanical/G-7197 — tension members of steel bridges, AASHTO LRFD 6.8.2 in the FHWA handbook."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7197"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_LIMITS = {"main_reversal": 140.0, "main": 200.0, "bracing": 240.0}


def _formula(v, ctx):
    gross = v["gross_area"]
    lost = v["holes_in_path"] * v["hole_diameter"] * v["thickness"]
    gain = v["diagonals"] * v["thickness"]
    if gain:
        if v["pitch"] is None or v["gage"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a zigzag path needs pitch and gage. No result is returned.",
                hint="Enter the pitch s and the gage g of the staggered holes, or set diagonals to 0.",
            )
        gain *= v["pitch"] ** 2 / (4.0 * v["gage"])
    net = min(gross - lost + gain, gross)
    if net <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the holes take the whole section. No result is returned.",
            hint="Check the number of holes in the path, their diameter and the thickness.",
        )
    lag = v["shear_lag_factor"]
    if v["eccentricity"] is not None or v["connection_length"] is not None:
        if v["eccentricity"] is None or v["connection_length"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the shear lag rule needs eccentricity and connection_length. No result is returned.",
                hint="Enter both, or leave both out and enter shear_lag_factor.",
            )
        lag = 1.0 - v["eccentricity"] / v["connection_length"]
    if v["connected_area"] is not None:
        lag = max(lag, min(v["connected_area"] / gross, 1.0))
    if lag <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the connection is shorter than the eccentricity. No result is returned.",
            hint="Use a longer connection.",
        )
    punched = 0.9 if v["hole_making"] == "punched" else 1.0
    yielding = v["yield_factor"] * v["yield_strength"] * gross / 1000.0
    fracture = v["fracture_factor"] * v["tensile_strength"] * net * punched * lag / 1000.0
    out = {
        "design_resistance": min(yielding, fracture),
        "yield_resistance": yielding,
        "fracture_resistance": fracture,
        "net_area": net,
        "shear_lag": lag,
        "hole_factor": punched,
    }
    if v["tension"] is not None:
        out["utilisation"] = v["tension"] / out["design_resistance"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The tension is above the design resistance.")
    if v["length"] is not None and v["radius_of_gyration"] is not None:
        out["slenderness"] = v["length"] * 1000.0 / v["radius_of_gyration"]
        if out["slenderness"] > _LIMITS[v["member_type"]]:
            ctx.warn("slender", f"L/r is above the limit of {_LIMITS[v['member_type']]:.0f} for this member.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tension member of a steel bridge (AASHTO LRFD)",
        version="1.0.0",
        summary="Design tension resistance of a bridge member from yielding of the gross section and fracture of the net section, with staggered holes, shear lag and punched holes.",
        keywords=(
            "AASHTO tension member resistance 6.8.2",
            "bridge truss diagonal tension net section fracture",
            "shear lag factor cross-frame angle",
            "punched hole reduction factor R_p",
            "钢桥 受拉构件 承载力",
            "净截面 断裂 剪力滞系数 桥梁桁架",
            "横联 角钢 受拉 AASHTO",
        ),
        inputs=(
            Param("gross_area", "Gross area of the member.", unit="mm^2", symbol="A_g", **_POS),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="F_y", **_POS),
            Param("tensile_strength", "Tensile strength.", unit="MPa", symbol="F_u", **_POS),
            Param(
                "holes_in_path",
                "Number of holes in the fracture path.",
                unit="1",
                symbol="n_h",
                default=0.0,
                default_reason="Welded member.",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "hole_diameter",
                "Diameter of the holes.",
                unit="mm",
                symbol="d_e",
                default=0.0,
                default_reason="No holes.",
                hard_min=0.0,
            ),
            Param(
                "thickness",
                "Thickness of the part with the holes.",
                unit="mm",
                symbol="t",
                default=0.0,
                default_reason="No holes.",
                hard_min=0.0,
            ),
            Param(
                "diagonals",
                "Number of diagonals in a zigzag path.",
                unit="1",
                symbol="n_z",
                default=0.0,
                default_reason="Straight path.",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "pitch", "Pitch of the staggered holes along the member.", unit="mm", symbol="s", required=False, **_POS
            ),
            Param(
                "gage", "Gage of the staggered holes across the member.", unit="mm", symbol="g", required=False, **_POS
            ),
            Param(
                "shear_lag_factor",
                "Shear lag factor.",
                unit="1",
                symbol="U",
                default=1.0,
                default_reason="All parts of the section are connected.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "eccentricity",
                "Distance from the connected face to the centroid of the member. Replaces the shear lag factor.",
                unit="mm",
                symbol="x_e",
                required=False,
                hard_min=0.0,
            ),
            Param("connection_length", "Length of the connection.", unit="mm", symbol="l_c", required=False, **_POS),
            Param(
                "connected_area",
                "Gross area of the connected parts. Gives the lower limit of U for open sections.",
                unit="mm^2",
                symbol="A_con",
                required=False,
                **_POS,
            ),
            Param(
                "hole_making",
                "How the holes are made: drilled (also subpunched and reamed) or punched to full size.",
                kind="choice",
                choices=("drilled", "punched"),
                default="drilled",
                default_reason="Usual in bridge work.",
            ),
            Param("tension", "Factored tension.", unit="kN", symbol="P_u", required=False, hard_min=0.0),
            Param("length", "Unbraced length.", unit="m", symbol="L", required=False, **_POS),
            Param("radius_of_gyration", "Smallest radius of gyration.", unit="mm", symbol="r", required=False, **_POS),
            Param(
                "member_type",
                "Member for the slenderness limit: main_reversal (main member with stress reversal, 140), main (200) or bracing (240).",
                kind="choice",
                choices=("main_reversal", "main", "bracing"),
                default="main",
                default_reason="Main member in tension only.",
            ),
            Param(
                "yield_factor",
                "Resistance factor for yielding.",
                unit="1",
                symbol="φ_y",
                default=0.95,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "fracture_factor",
                "Resistance factor for fracture.",
                unit="1",
                symbol="φ_u",
                default=0.8,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("design_resistance", "Design tension resistance.", "kN", "P_r"),
            Output("utilisation", "Tension over the design resistance.", "1", "U_P"),
            Output("yield_resistance", "Design resistance to yielding of the gross section.", "kN", "φ_y·P_ny"),
            Output("fracture_resistance", "Design resistance to fracture of the net section.", "kN", "φ_u·P_nu"),
            Output("net_area", "Net area.", "mm^2", "A_n", intermediate=True),
            Output("shear_lag", "Shear lag factor used.", "1", "U_e", intermediate=True),
            Output("hole_factor", "Reduction factor for punched holes.", "1", "R_p", intermediate=True),
            Output("slenderness", "Slenderness of the member.", "1", "L/r", intermediate=True),
        ),
        formulas=(
            "φ_y·P_ny = 0.95·F_y·A_g",
            "φ_u·P_nu = 0.80·F_u·A_n·R_p·U_e",
            "A_n = A_g − n_h·d_e·t + n_z·t·s²/(4·g) ≤ A_g",
            "U_e = U, or 1 − x_e/l_c, and at least A_con/A_g",
            "R_p = 0.90 for holes punched to full size, otherwise 1.0",
            "L/r ≤ 140 (stress reversal), 200 (main) or 240 (bracing)",
        ),
        assumptions=(
            "The hole diameter is the nominal one. AASHTO adds nothing for damage at the edge.",
            "All holes in the path have the same size, thickness and stagger.",
        ),
        limitations=(
            "Block shear and the connection itself must be checked separately.",
            "Fatigue often governs tension members in bridges. See mechanical/G-7195.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("behavior", "5.1.1 (equations 5.1.1-1 to 5.1.1-5 and Table 1)"),),
        related=(
            "mechanical/G-7198",
            "mechanical/G-7199",
            "mechanical/G-2001",
        ),
        formula=_formula,
    )
)
