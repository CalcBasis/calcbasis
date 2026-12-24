"""mechanical/C-5407 — Empty concrete tank against floating (GB 50069)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50069, positive, zero

CALC_ID = "mechanical/C-5407"
SCOPE = "Follows GB 50069-2002, 4.3.3 and 5.2.3."


def _formula(v, ctx):
    a, b, over = v["length"], v["width"], v["base_overhang"]
    t, base, high, roof = v["wall_thickness"], v["base_thickness"], v["wall_height"], v["roof_thickness"]
    if v["shape"] == "round":
        if b is not None:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: a round tank has no width.", hint="length is its outer diameter."
            )
        b = a
        factor = math.pi / 4.0
    elif b is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a rectangular tank needs its width.",
            hint="Give the outer width of the walls.",
        )
    else:
        factor = 1.0
    if 2.0 * t >= min(a, b):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the walls fill the whole tank.",
            hint="wall_thickness is in mm? Give its unit.",
        )
    outer, inner = factor * a * b, factor * (a - 2.0 * t) * (b - 2.0 * t)
    foot = factor * (a + 2.0 * over) * (b + 2.0 * over)
    ring = foot - outer
    head, full = v["water_head"], v["soil_height"]
    if v["roof_soil"] > 0.0 and roof <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: roof_soil needs a roof.", hint="Give roof_thickness.")
    gamma, wet = v["soil_unit_weight"], v["saturated_unit_weight"]
    if wet < gamma:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: saturated soil cannot be lighter than moist soil.",
            hint="saturated_unit_weight contains the water in the voids.",
        )
    unit = v["concrete_unit_weight"]
    concrete = unit * (foot * base + (outer - inner) * high + outer * roof) + v["extra_weight"]

    def column(low: float, up: float) -> float:
        """Weight of soil and water per area between two heights above the underside of the base."""
        under = min(max(head - low, 0.0), up - low)
        return wet * under + gamma * (up - low - under)

    top = base + high + roof
    on_base = ring * column(base, base + full) if ring > 0.0 else 0.0
    on_roof = outer * column(top, top + v["roof_soil"])
    if head > top + v["roof_soil"] and roof > 0.0:
        ctx.warn("water_above_tank", "The water stands above the tank. Its weight on top is left out, which is safe.")
    if head > base + full and ring > 0.0:
        ctx.warn(
            "water_above_soil",
            "The water stands above the soil on the base overhang. Its weight there is left out, which is safe.",
        )
    lift = 10.0 * head * foot
    hold = concrete + on_base + on_roof
    safety, wanted = hold / lift, v["required_safety"]
    missing = max(wanted * lift - hold, 0.0)
    if safety < wanted * (1.0 - 1e-9):
        ctx.warn(
            "floats",
            f"The safety is {safety:.3g}, below {wanted:g}. {missing:.4g} kN are missing. A thicker or wider base, more soil or anchors help.",
        )
    most = hold / (10.0 * wanted * foot)
    return {
        "safety": safety,
        "utilization": 100.0 * wanted / safety,
        "uplift": lift,
        "holding_weight": hold,
        "concrete_weight": concrete,
        "soil_on_overhang": on_base,
        "soil_on_roof": on_roof,
        "missing_weight": missing,
        "safe_water_head": most,
        "base_uplift": 10.0 * head - unit * base,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Empty concrete tank against floating (GB 50069)",
        version="1.0.0",
        summary="Safety of an empty rectangular or round concrete tank against floating from its sizes, the soil on its roof and on its base overhang and the ground water, and the concrete that is missing, to GB 50069-2002, 5.2.3.",
        keywords=(
            "tank flotation",
            "buoyancy",
            "empty tank",
            "underground tank",
            "base overhang",
            "ground water",
            "水池抗浮",
            "抗浮稳定",
            "地下水",
            "贮水池",
            "底板外挑",
            "覆土",
            "GB 50069",
        ),
        inputs=(
            Param(
                "shape",
                "Plan of the tank.",
                kind="choice",
                choices=("rectangular", "round"),
                default="rectangular",
                default_reason="a tank with straight walls",
            ),
            positive("length", "Outer length of the walls, or the outer diameter of a round tank.", "m", "L"),
            positive("width", "Outer width of the walls of a rectangular tank.", "m", "B", False),
            positive("wall_height", "Height of the walls between base slab and roof.", "m", "H"),
            positive("wall_thickness", "Thickness of the walls.", "m", "t_w"),
            positive("base_thickness", "Thickness of the base slab.", "m", "t_b"),
            zero("roof_thickness", "Thickness of the roof slab.", "m", "t_r", "an open tank"),
            zero("base_overhang", "Overhang of the base slab beyond the walls.", "m", "a", "no overhang"),
            positive(
                "water_head", "Height of the highest ground water above the underside of the base slab.", "m", "h_w"
            ),
            zero(
                "soil_height",
                "Height of the soil on the base overhang, above the top of the base slab.",
                "m",
                "h_s",
                "no soil on the overhang is counted",
            ),
            zero("roof_soil", "Height of the soil on the roof.", "m", "h_r", "no soil on the roof"),
            Param(
                "soil_unit_weight",
                "Unit weight of the soil above the water.",
                unit="kN/m**3",
                symbol="γ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=16.0,
                default_reason="a low value, on the safe side",
            ),
            Param(
                "saturated_unit_weight",
                "Unit weight of the soil below the water, with the water in it.",
                unit="kN/m**3",
                symbol="γ_sat",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=18.0,
                default_reason="a low value, on the safe side",
            ),
            Param(
                "concrete_unit_weight",
                "Unit weight of the reinforced concrete.",
                unit="kN/m**3",
                symbol="γ_c",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=24.0,
                default_reason="a low value, on the safe side",
            ),
            zero(
                "extra_weight",
                "Other lasting weight: inner walls, columns, fill inside.",
                "kN",
                "G_e",
                "only base, walls and roof are counted",
            ),
            Param(
                "required_safety",
                "Safety that is asked for.",
                unit="1",
                symbol="K_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=1.05,
                default_reason="GB 50069-2002, Table 5.2.3, floating",
            ),
        ),
        outputs=(
            Output("safety", "Lasting weight over the uplift.", "1", "K"),
            Output("utilization", "Safety that is asked for over the safety that is there.", "percent", "η"),
            Output("uplift", "Water pressure on the whole underside.", "kN", "F_w"),
            Output("holding_weight", "All weight that holds the tank down.", "kN", "G"),
            Output("concrete_weight", "Concrete with the extra weight.", "kN", "G_c"),
            Output("soil_on_overhang", "Soil and the water in it on the base overhang.", "kN", "G_s"),
            Output("soil_on_roof", "Soil on the roof.", "kN", "G_r"),
            Output("missing_weight", "Weight that is missing.", "kN", "ΔG"),
            Output("safe_water_head", "Water head that this weight can hold with the safety asked for.", "m", "h_max"),
            Output(
                "base_uplift",
                "Water pressure less the weight of the base slab, which bends the slab upwards.",
                "kPa",
                "q_b",
            ),
        ),
        formulas=(
            "F_w = γ_w·h_w·A_b, γ_w = 10 kN/m³",
            "A_b = k·(L + 2·a)·(B + 2·a), A_o = k·L·B, A_i = k·(L − 2·t_w)·(B − 2·t_w)",
            "k = 1, or π/4 with B = L for a round tank",
            "G_c = γ_c·(A_b·t_b + (A_o − A_i)·H + A_o·t_r) + G_e",
            "G_s = (A_b − A_o)·(γ_sat·h_1 + γ_s·(h_s − h_1)), h_1 the part below the water",
            "G_r = A_o·(γ_sat·h_2 + γ_s·(h_r − h_2)), h_2 the part below the water",
            "K = (G_c + G_s + G_r)/F_w ≥ K_s",
            "ΔG = max(K_s·F_w − G, 0)",
            "h_max = G/(K_s·γ_w·A_b), q_b = γ_w·h_w − γ_c·t_b",
        ),
        assumptions=(
            "The tank is empty, and the water presses on the whole underside of the base slab.",
            "The soil on the overhang stands upright above it. Friction on the walls and live loads do not count (5.2.3).",
        ),
        limitations=(
            SCOPE,
            "5.2.3 lost its force on 1 October 2022 to GB 55026-2022, whose text was not read here. Check the safety that it asks for and give it as required_safety.",
            "A tank that is heavy enough as a whole can still bend or lift between its walls and columns. Check each bay with q_b.",
            "A factor for tight rock below the tank (4.3.3) is not used. h_max keeps the weight of the soil as it is, so it is close but not exact when soil becomes wet or dry.",
        ),
        sources=(
            gb50069("4.3.3, 5.2.3", "Uplift from the highest water level; safety of 1.05 with lasting weight only."),
        ),
        related=(
            "mechanical/C-2412",
            "mechanical/C-2407",
            "mechanical/C-5404",
            "mechanical/C-5401",
        ),
        formula=_formula,
    )
)
