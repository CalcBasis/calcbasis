"""mechanical/L-8202 — seismic braces of building services: force and spacing, GB 50981-2014 3.4.5 and 8.2.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-8202"


def _angle_factor(ratio: float) -> float:
    if ratio <= 1.0:
        return 1.0
    return 1.67 if ratio <= 1.5 else 2.33


def _formula(v, ctx):
    z2 = v["position_factor"]
    if z2 is None:
        if v["elevation"] is None or v["building_height"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give position_factor, or elevation and building_height.",
                hint="ζ2 runs linearly from 1.0 at the base to 2.0 at the top of the building.",
            )
        if v["elevation"] > v["building_height"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the elevation is above the building height.",
                hint="For services on the roof use the roof level.",
            )
        z2 = 1.0 + v["elevation"] / v["building_height"]
    z1 = 2.0 if v["state"] == "flexible" else 1.0
    alpha = v["function_factor"] * v["category_factor"] * z1 * z2 * v["alpha_max"]
    ratio = v["brace_ratio"]
    factor = _angle_factor(ratio)
    if ratio < 1.0:
        ctx.warn("flat_brace", "The code gives no factor below a ratio of 1.00; the factor for 45° is used.")
    if ratio > 3.0**0.5:
        ctx.warn("steep_brace", "The brace stands less than 30° from the vertical, which 8.3.11 does not allow.")
    limit = v["largest_spacing"] * (0.5 if v["work"] == "retrofit" else 1.0)
    used = max(alpha, 1.0)
    spacing = limit / (used * factor)
    out = {
        "brace_spacing": spacing,
        "seismic_coefficient": alpha,
        "spacing_coefficient": used,
        "angle_factor": factor,
        "largest_spacing_used": limit,
        "position_factor": z2,
    }
    if alpha < 1.0:
        ctx.warn("coefficient_floor", "α_Ek is below 1.0: the spacing uses 1.0 (8.2.3).")
    actual = v["actual_spacing"]
    if actual is not None and actual > spacing * (1.0 + 1e-9):
        ctx.warn("spacing_too_large", f"The actual spacing of {actual:g} m is above the {spacing:.3g} m allowed.")
    if v["weight_per_length"] is not None:
        length = spacing if actual is None else actual
        force = max(alpha, 0.5) * v["weight_per_length"] * length
        out["characteristic_force"] = force
        out["design_force"] = 1.3 * force
        if alpha < 0.5:
            ctx.warn("force_floor", "α_Ek is below 0.5: the force on the brace uses 0.5 (note to 8.2.5).")
    if v["longitudinal_spacing"] is not None:
        out["spacing_after_bend"] = (v["longitudinal_spacing"] + spacing) / 2.0 + 0.6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic braces of pipes, ducts and cable trays (GB 50981)",
        version="1.0.0",
        summary="Horizontal earthquake coefficient of building services, the spacing of their seismic braces and the force on one brace, to GB 50981-2014.",
        keywords=(
            "GB 50981",
            "seismic brace spacing",
            "seismic support of pipes ducts cable trays",
            "sway brace China",
            "建筑机电抗震",
            "抗震支吊架",
            "抗震支吊架间距",
            "水平地震力综合系数",
            "侧向支撑",
            "纵向支撑",
        ),
        inputs=(
            Param(
                "largest_spacing",
                "Largest brace spacing l_0 of Table 8.2.3 for this service, lateral or longitudinal, new building.",
                unit="m",
                symbol="l_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
            Param(
                "function_factor",
                "Function factor γ of 3.4.1: 1.4 or more for high demands, 1.0 medium, 0.6 general.",
                symbol="γ",
                hard_min=0.6,
                hard_max=3.0,
            ),
            Param(
                "category_factor",
                "Category factor η of the service from Table 3.4.1.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param(
                "alpha_max",
                "Largest earthquake influence coefficient of the frequent earthquake.",
                symbol="α_max",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "state",
                "Flexible: supported below the centre of mass, or a flexible system (ζ1 = 2.0). Rigid: all others (1.0).",
                kind="choice",
                choices=("flexible", "rigid"),
                default="flexible",
                default_reason="Hanging services are flexible systems.",
            ),
            Param(
                "position_factor",
                "Position factor ζ2, when known: 1.0 at the base, 2.0 at the top.",
                symbol="ζ_2",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "elevation",
                "Height of the service above the base of the building.",
                unit="m",
                symbol="z",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "building_height",
                "Height of the building.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "brace_ratio",
                "Vertical length of the brace divided by its horizontal length.",
                symbol="r",
                default=1.0,
                default_reason="A brace at 45°.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
                range_reason="8.2.3 gives factors up to a ratio of 2.00.",
            ),
            Param(
                "work",
                "New building, or retrofit of an existing one, which halves the largest spacing.",
                kind="choice",
                choices=("new", "retrofit"),
                default="new",
                default_reason="New work.",
            ),
            Param(
                "weight_per_length",
                "Weight of the service with its contents per length, for the force on a brace.",
                unit="kN/m",
                symbol="g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "actual_spacing",
                "Spacing chosen for the braces; without it the largest one allowed is used.",
                unit="m",
                symbol="l_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "longitudinal_spacing",
                "Spacing of the longitudinal braces, to place the next brace after a bend; the result is then for lateral braces.",
                unit="m",
                symbol="L_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("brace_spacing", "Largest spacing of the braces.", "m", "l"),
            Output("seismic_coefficient", "Horizontal earthquake coefficient.", "1", "α_Ek"),
            Output("spacing_coefficient", "Coefficient used for the spacing, at least 1.0.", "1", "α_1"),
            Output("angle_factor", "Factor for the angle of the brace.", "1", "k"),
            Output("largest_spacing_used", "Largest spacing after the reduction for a retrofit.", "m", "l_1", True),
            Output("position_factor", "Position factor.", "1", "ζ_2", True),
            Output("characteristic_force", "Characteristic horizontal force on one brace.", "kN", "F"),
            Output("design_force", "Design horizontal force on one brace, 1.3 F.", "kN", "F_d"),
            Output(
                "spacing_after_bend",
                "Largest distance from a lateral brace beside a bend to the next longitudinal brace.",
                "m",
                "L",
            ),
        ),
        formulas=(
            "α_Ek = γ η ζ_1 ζ_2 α_max",
            "l = l_0 / (α_1 k), α_1 = max(α_Ek, 1.0)",
            "k = 1.00 (r = 1.00), 1.67 (r ≤ 1.50), 2.33 (r ≤ 2.00)",
            "F = max(α_Ek, 0.5) g l_a, F_d = 1.3 F",
            "L = (L_1 + l) / 2 + 0.6 m",
        ),
        assumptions=("The braces are of one kind, lateral or longitudinal, with equal spacing.",),
        limitations=(
            "The tables of category factors and largest spacings are not included; give both values yourself.",
            "The strength and slenderness of brace, rod and anchor, and the displacement between supports, are separate checks.",
            "Services on several floors or across a movement joint also need the displacement of the supports.",
        ),
        sources=(
            Source(
                title="GB 50981-2014 Code for seismic design of mechanical and electrical equipment",
                publisher="Ministry of Housing and Urban-Rural Development of China",
                license_status="method_cited",
                section="3.4.1, 3.4.5, 3.5.1, 8.2.3 to 8.2.5, 8.3.6, 8.3.11",
                note="Coefficient, spacing, factor for the brace angle, partial factor 1.3 and the distance after a bend. Read from the text at www.yuanlin8.com.",
            ),
        ),
        related=("mechanical/L-8201", "mechanical/L-8204", "mechanical/L-8101"),
        formula=_formula,
    )
)
