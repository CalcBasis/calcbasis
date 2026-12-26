"""mechanical/L-5305 — ice and wind together on conductors and guys, RUS Bulletin 1724E-200."""

from __future__ import annotations

from math import atan2, hypot, pi

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-5305"
G = 9.80665
INCH, PSF, LB_FT = 25.4, 47.88025898, 14.59390294  # mm, Pa, N/m
DISTRICTS = {"heavy": (0.50, 4.0, 0.30), "medium": (0.25, 4.0, 0.20), "light": (0.0, 9.0, 0.05)}


def _formula(v, ctx):
    ice, pressure, constant = v["ice_thickness"], v["wind_pressure"], v["tension_constant"]
    if v["loading"] == "custom":
        if ice is None or pressure is None:
            raise CalcError("missing_input", f"{CALC_ID}: a custom loading needs ice_thickness and wind_pressure.", hint="Give both, or choose a loading district.")  # fmt: skip
        constant = 0.0 if constant is None else constant
    else:
        if ice is not None or pressure is not None or constant is not None:
            raise CalcError("conflicting_inputs", f"{CALC_ID}: a loading district sets ice, wind and constant itself.", hint="Leave them out, or set loading to custom.")  # fmt: skip
        inches, psf, pounds = DISTRICTS[v["loading"]]
        ice, pressure, constant = inches * INCH, psf * PSF, pounds * LB_FT
    d = v["diameter"]
    ice_weight = v["ice_density"] * G * pi / 4.0 * ((d + 2.0 * ice) ** 2 - d**2) * 1.0e-6
    vertical = v["conductor_weight"] + ice_weight
    transverse = pressure * (d + 2.0 * ice) / 1000.0
    out = {
        "iced_diameter": d + 2.0 * ice,
        "ice_weight": ice_weight,
        "vertical_load": vertical,
        "transverse_load": transverse,
        "resultant_load": hypot(vertical, transverse) + constant,
        "swing_angle": atan2(transverse, vertical) * 180.0 / pi,
    }
    if v["wind_span"] is not None:
        out["transverse_force"] = transverse * v["wind_span"] / 1000.0
    if v["weight_span"] is not None:
        out["vertical_force"] = vertical * v["weight_span"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ice and wind together on conductors and cables",
        version="1.0.0",
        summary="Vertical, transverse and resultant load per length of a conductor, ground wire or guy with radial ice and wind at the same time, with the loading districts of the 2007 National Electrical Safety Code, and the forces on the support.",
        keywords=(
            "ice and wind on conductor",
            "transmission line ice load",
            "NESC heavy medium light loading district",
            "iced conductor resultant load",
            "overhead line wind on ice",
            "RUS 1724E-200",
            "输电线覆冰",
            "导线覆冰风荷载",
            "覆冰加风",
            "拉索 覆冰 风",
        ),
        inputs=(
            Param(
                "diameter",
                "Outside diameter of the bare conductor.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "conductor_weight",
                "Weight of the bare conductor per length.",
                unit="N/m",
                symbol="w_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loading",
                "Custom ice and wind, or the heavy, medium or light loading district of the United States.",
                kind="choice",
                choices=("custom", *DISTRICTS),
                default="custom",
                default_reason="Values of the site.",
            ),
            Param(
                "ice_thickness",
                "Radial thickness of the ice, for a custom loading.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_max=150.0,
            ),
            Param(
                "wind_pressure",
                "Wind pressure on the projected area of the iced conductor, for a custom loading.",
                unit="Pa",
                symbol="p",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "tension_constant",
                "Constant added to the resultant for tensions, for a custom loading.",
                unit="N/m",
                symbol="K",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "ice_density",
                "Density of the ice.",
                unit="kg/m^3",
                symbol="ρ",
                default=913.0,
                default_reason="Glaze ice, 57 lb/ft³ in the bulletin.",
                hard_min=100.0,
                hard_max=920.0,
            ),
            Param(
                "wind_span",
                "Half the sum of the two spans beside the support.",
                unit="m",
                symbol="L_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "weight_span",
                "Distance between the low points of the two spans beside the support.",
                unit="m",
                symbol="L_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("resultant_load", "Resultant load per length with the constant, for the tension.", "N/m", "w_r"),
            Output("vertical_load", "Weight of conductor and ice per length.", "N/m", "w_v"),
            Output("transverse_load", "Wind load per length.", "N/m", "w_t"),
            Output("ice_weight", "Weight of the ice per length.", "N/m", "w_i"),
            Output("iced_diameter", "Diameter with ice.", "mm", "d_i", True),
            Output("swing_angle", "Angle of the resultant from the vertical.", "deg", "φ"),
            Output("transverse_force", "Wind force of one conductor on the support.", "kN", "F_t"),
            Output("vertical_force", "Vertical force of one conductor on the support.", "kN", "F_v"),
        ),
        formulas=(
            "w_i = ρ g (π/4) [(d + 2 t)² − d²]",
            "w_v = w_c + w_i, w_t = p (d + 2 t)",
            "w_r = √(w_v² + w_t²) + K, tan φ = w_t/w_v",
            "F_t = w_t L_w, F_v = w_v L_v",
        ),
        assumptions=("The ice is a uniform ring.", "The wind blows at a right angle to the conductor."),
        limitations=(
            "Overload and strength factors, line angles, galloping, unbalanced ice and broken wires are not included.",
            "The constant is only for tensions, not for the forces on the support.",
            "The districts are those of the 2007 National Electrical Safety Code; check the edition in force.",
        ),
        sources=(
            Source(
                title="RUS Bulletin 1724E-200 Design Manual for High Voltage Transmission Lines (2009)",
                publisher="United States Department of Agriculture, Rural Utilities Service",
                license_status="public_domain",
                year=2009,
                section="9.6.2, Table 9-2, 11.2.1, Table 11-1, 11.2.7",
                note="Loading districts, resultant with constant, and the worked example with 0.75 in of ice and 30 psf.",
            ),
        ),
        related=("mechanical/L-5301", "mechanical/L-5302", "mechanical/L-5303"),
        formula=_formula,
    )
)
