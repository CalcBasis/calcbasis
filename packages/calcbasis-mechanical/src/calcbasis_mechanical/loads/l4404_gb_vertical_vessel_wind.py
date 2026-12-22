"""mechanical/L-4404 — wind load on a vertical vessel with platforms and ladders, GB 51006-2014 7.4.7 to 7.4.11."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb51006 import CONDITIONS, design_pressure, gb51006

CALC_ID = "mechanical/L-4404"


def _formula(v, ctx):
    pressure = design_pressure(v, ctx) * v["height_factor"] * v["gust_factor"]
    kind, factor = v["vessel"], 1.0
    diameter = v["outside_diameter"] + 2.0 * v["insulation"] / 1000.0
    slenderness = v["total_height"] / v["outside_diameter"]
    if kind == "reactor":
        inner = v["inside_diameter"]
        if inner is None:
            raise CalcError("missing_input", f"{CALC_ID}: a reactor needs inside_diameter.", hint="The factor for platforms and pipes depends on it (7.4.10).")  # fmt: skip
        if inner >= v["outside_diameter"]:
            raise CalcError("invalid_value", f"{CALC_ID}: inside_diameter must be below outside_diameter.", hint="Check both diameters.")  # fmt: skip
        shape = 0.5 if slenderness <= 7.0 else 0.6
        factor = 1.2 if inner >= 8.5 else 1.3 if inner <= 5.0 else 1.25
    else:
        shape = 0.7 if kind == "small" else 0.6
        if v["platform_factor"] is not None:
            if kind == "small":
                raise CalcError("conflicting_inputs", f"{CALC_ID}: platform_factor is only for towers.", hint="A small vessel adds 0.45 m to its diameter instead.")  # fmt: skip
            factor = v["platform_factor"]
            if v["platform_spacing"] is not None:
                if v["platform_spacing"] < 3.5:
                    ctx.warn("close_platforms", "The table factor holds for platforms at least 3.5 m apart.")
                factor = max(1.0, factor * min(1.0, 3.5 / v["platform_spacing"]))
        else:
            diameter += 0.45
    area = diameter * v["section_height"]
    return {
        "wind_force": factor * shape * pressure * area,
        "wind_area": area,
        "shape_coefficient": shape,
        "attachment_factor": factor,
        "effective_diameter": diameter,
        "design_pressure": pressure / (v["height_factor"] * v["gust_factor"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on a vertical vessel with platforms and ladders (GB 51006)",
        version="1.0.0",
        summary="Wind force on one height section of a tower, reactor or small vertical vessel to GB 51006-2014, with platforms, ladders and small pipes by a factor or by a wider diameter.",
        keywords=(
            "GB 51006",
            "vertical vessel wind load",
            "column",
            "distillation tower",
            "platform and ladder allowance",
            "reactor regenerator",
            "diameter plus 0.45 m",
            "塔器风荷载",
            "立式容器风荷载",
            "塔型设备",
            "平台梯子放大系数",
            "反应器",
        ),
        inputs=(
            Param(
                "basic_wind_pressure",
                "Basic wind pressure of the site (mechanical/L-4001).",
                unit="kN/m^2",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "height_factor",
                "Height factor of the wind pressure at the level (mechanical/L-4003).",
                symbol="μ_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "condition",
                "Load condition; the water test uses 0.15 and work with an outdoor crane 0.30 kN/m² instead of the site pressure.",
                kind="choice",
                choices=CONDITIONS,
                default="operation",
                default_reason="Normal operation.",
            ),
            Param(
                "gust_factor",
                "Along-wind vibration factor at the level (mechanical/L-4201).",
                symbol="β_z",
                default=1.0,
                default_reason="Stiff structure, no vibration factor.",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "vessel",
                "Tower, reactor or regenerator of a catalytic unit, or small vertical vessel.",
                kind="choice",
                choices=("tower", "reactor", "small"),
            ),
            Param(
                "outside_diameter",
                "Outside diameter of the shell in the section.",
                unit="m",
                symbol="D_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "insulation",
                "Thickness of the insulation.",
                unit="mm",
                symbol="t_i",
                default=0.0,
                default_reason="Not insulated.",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "total_height",
                "Total height of the vessel.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "section_height",
                "Height of the section.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "inside_diameter",
                "Inside diameter, needed for a reactor; the mean over the height when it changes.",
                unit="m",
                symbol="D_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "platform_factor",
                "Factor of Table 7.4.11 for a tower with platforms, for its inside diameter and kind of platform.",
                symbol="k_t",
                required=False,
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param(
                "platform_spacing",
                "Mean vertical spacing of the platforms.",
                unit="m",
                symbol="h_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("wind_force", "Wind force on the section.", "kN", "F"),
            Output("wind_area", "Wind area of the section.", "m^2", "A"),
            Output("shape_coefficient", "Shape coefficient.", "1", "μ_s"),
            Output("attachment_factor", "Factor for platforms, ladders and small pipes.", "1", "k"),
            Output("effective_diameter", "Diameter in the wind area.", "m", "D_e"),
            Output("design_pressure", "Basic wind pressure used.", "kN/m^2", "w_d"),
        ),
        formulas=(
            "F = k μ_s β_z μ_z w_d D_e h",
            "μ_s: tower 0.6; reactor 0.5 for H/D_o ≤ 7, otherwise 0.6; small vessel 0.7",
            "Tower with platforms: k = k_t min(1, 3.5 m/h_s) ≥ 1, D_e = D_o + 2 t_i",
            "Reactor: k = 1.2 for D_i ≥ 8.5 m, 1.3 for D_i ≤ 5.0 m, otherwise 1.25, D_e = D_o + 2 t_i",
            "No platforms: k = 1, D_e = D_o + 2 t_i + 0.45 m",
            "w_d = max(w_0, 0.35) in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane (kN/m²)",
        ),
        assumptions=(
            "Pipes up to 200 mm, ladders and valves are covered by the factor or by the added 0.45 m.",
            "The limit k ≥ 1 is a choice of this calculation; the code only gives the ratio 3.5/h_s.",
        ),
        limitations=(
            "Pipes above 200 mm are added on their own.",
            "Table 7.4.11 is not included.",
            "Neighbouring vessels in a row change the coefficient (7.4.5).",
            "Vessels on their own foundation with a period above 0.25 s need the vibration factor (7.4.2), and slender ones a check for cross-wind vibration.",
        ),
        sources=(
            gb51006(
                "7.4.7, 7.4.9, 7.4.10, 7.4.11", "Shape coefficients and the allowance for platforms, ladders and pipes."
            ),
            gb51006(
                "7.4.1",
                "Basic wind pressure at least 0.35 kN/m² in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane.",
            ),
        ),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4003",
            "mechanical/L-4201",
            "mechanical/L-4205",
            "mechanical/L-4405",
        ),
        formula=_formula,
    )
)
