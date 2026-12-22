"""mechanical/L-4210 — wind load on a panel of a lattice tower or guyed mast, GB 50135-2019 4.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb51006 import gb50135

CALC_ID = "mechanical/L-4210"


def round_member_factor(m):
    """Ratio of the coefficient of tubes and round bars to that of angles, 4.2.7 item 3."""
    return min(0.8, max(0.6, 0.8 - 0.2 * (m - 0.002) / 0.013))


def _formula(v, ctx):
    w0 = v["basic_wind_pressure"]
    if w0 < 0.35:
        ctx.warn("minimum_pressure", "The basic wind pressure is raised to 0.35 kN/m² (4.2.1).")
        w0 = 0.35
    kind, beta = v["structure"], v["gust_factor"]
    if beta is None:
        if kind == "tower":
            raise CalcError("missing_input", f"{CALC_ID}: a tower needs gust_factor.", hint="From 4.2.9 or mechanical/L-4201.")  # fmt: skip
        if v["total_height"] is None or v["total_height"] > 150.0:
            raise CalcError("missing_input", f"{CALC_ID}: a mast above 150 m needs gust_factor.", hint="Up to 150 m give total_height, and 1.6 or 2.1 is used (4.2.10).")  # fmt: skip
        beta = 2.1 if kind == "mast_cantilever" else 1.6
    shape = v["angle_coefficient"]
    out = {}
    if v["member_diameter"] is not None:
        out["roughness_parameter"] = v["height_factor"] * w0 * (v["member_diameter"] / 1000.0) ** 2
        out["round_factor"] = round_member_factor(out["roughness_parameter"])
        shape *= out["round_factor"]
    pressure = beta * shape * v["height_factor"] * w0
    return {
        "wind_force": pressure * v["panel_area"],
        "wind_pressure": pressure,
        "shape_coefficient": shape,
        "gust_factor": beta,
        "design_pressure": w0,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on a lattice tower or guyed mast panel (GB 50135)",
        version="1.0.0",
        summary="Wind force on one panel of a lattice tower or guyed mast of angles, tubes or round bars to GB 50135-2019, with the least basic pressure and the vibration factors of low masts.",
        keywords=(
            "GB 50135",
            "lattice tower wind load",
            "guyed mast",
            "telecom tower",
            "tubular tower",
            "solidity ratio",
            "high-rising structure",
            "高耸结构风荷载",
            "塔架风荷载",
            "桅杆风振系数",
            "圆钢塔架",
            "通信塔",
        ),
        inputs=(
            Param(
                "basic_wind_pressure",
                "Basic wind pressure (mechanical/L-4001); at least 0.35 kN/m² counts.",
                unit="kN/m^2",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "height_factor",
                "Height factor at the panel (mechanical/L-4003).",
                symbol="μ_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "angle_coefficient",
                "Overall shape coefficient of the tower as if made of angles, from Table 4.2.7-4 for the solidity ratio, plan and wind direction.",
                symbol="μ_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=4.0,
            ),
            Param(
                "panel_area",
                "Projected area of the members of one face in the panel.",
                unit="m^2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "structure",
                "Self-supporting tower, guyed mast between guys, or free end of a mast above the last guys.",
                kind="choice",
                choices=("tower", "mast", "mast_cantilever"),
                default="tower",
                default_reason="Self-supporting.",
            ),
            Param(
                "gust_factor",
                "Vibration factor at the panel; for masts up to 150 m it may be left out.",
                symbol="β_z",
                required=False,
                hard_min=1.0,
                hard_max=6.0,
            ),
            Param(
                "total_height",
                "Height of the mast.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "member_diameter",
                "Diameter of the members when they are tubes or round bars.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("wind_force", "Wind force on the panel.", "kN", "F"),
            Output("wind_pressure", "Characteristic wind load per projected area.", "kN/m^2", "w_k"),
            Output("shape_coefficient", "Shape coefficient used.", "1", "μ_s"),
            Output("gust_factor", "Vibration factor used.", "1", "β_z"),
            Output("design_pressure", "Basic wind pressure used.", "kN/m^2", "w_d"),
            Output("round_factor", "Ratio of round to angle members.", "1", "k_r"),
            Output("roughness_parameter", "Value of μ_z w_0 d².", "kN", "m"),
        ),
        formulas=(
            "w_k = β_z μ_s μ_z w_d, w_d = max(w_0, 0.35 kN/m²), F = w_k A",
            "Angles: μ_s = μ_a; tubes and round bars: μ_s = k_r μ_a",
            "m = μ_z w_d d²: k_r = 0.8 for m ≤ 0.002, 0.6 for m ≥ 0.015, linear between",
            "Masts up to 150 m: β_z = 1.6, 2.1 above the last guys",
        ),
        assumptions=("The panel has members of one kind; for a mix, weight the coefficients with the areas.",),
        limitations=(
            "The coefficient table is not included.",
            "Antennas, ladders, cables and guys are added on their own.",
            "Round members and tubes also need a check for cross-wind vibration (mechanical/L-4205).",
        ),
        sources=(
            gb50135(
                "4.2.1, 4.2.7 item 3, 4.2.10, Eq. 4.2.1",
                "Wind load per area, least pressure of 0.35 kN/m², round members and vibration factors of masts.",
            ),
        ),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4003",
            "mechanical/L-4201",
            "mechanical/L-5303",
        ),
        formula=_formula,
    )
)
