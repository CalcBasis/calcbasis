"""mechanical/K-3101 — wheel load on the web and the flange weld below the rail (IS 807)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import INDIAN, STATICS, is807, optional_zero, positive

CALC_ID = "mechanical/K-3101"


def _formula(v, ctx):
    length = 50.0 + 2.0 * (v["rail_height"] + v["flange_thickness"])
    if v["wheel_spacing"] is not None and v["wheel_spacing"] < length:
        ctx.warn("wheels_overlap", "The load areas of two wheels overlap. The page adds the second wheel.")
        length = v["wheel_spacing"]
    load = 1e3 * v["impact_factor"] * v["wheel_load"]
    basic = v["allowable_stress"]
    local = load / (length * v["web_thickness"])
    use = local / basic
    result = {"load_length": length, "web_stress": local, "web_utilization": 100.0 * use, "line_load": load / length}
    if v["weld_throat"] is not None:
        throat = 2.0 * v["weld_throat"]
        down = load / (length * throat)
        along = 0.0
        if v["shear_force"] > 0.0:
            if v["flange_first_moment"] is None or v["girder_inertia"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the shear force needs flange_first_moment and girder_inertia.",
                    hint="Take both from the section of the girder.",
                )
            along = 1e3 * v["shear_force"] * v["flange_first_moment"] * 1e3 / (v["girder_inertia"] * 1e4 * throat)
        together = math.hypot(down, along)
        weld = together / (basic / math.sqrt(2.0))
        result |= {
            "weld_vertical": down,
            "weld_shear": along,
            "weld_stress": together,
            "weld_utilization": 100.0 * weld,
        }
        use = max(use, weld)
    result["utilization"] = 100.0 * use
    if use > 1.0 + 1e-9:
        ctx.warn("overstressed", "The stress below the wheel is above the allowable stress.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wheel load below the rail: web and flange weld",
        version="1.0.0",
        summary="Local compression in the web and stress in the weld between flange and web below a crane wheel, with the load spread at 45 degrees through rail and flange, by IS 807.",
        keywords=(
            "crane wheel load web local stress",
            "45 degree load spread rail",
            "web compression under trolley wheel",
            "flange to web weld wheel load",
            "rail over web girder",
            "IS 807 18.2",
            "轮压 局部压应力",
            "轨道 45度 扩散",
            "腹板 上边缘 角焊缝",
        ),
        inputs=(
            positive("wheel_load", "Load of one wheel.", "kN", "P"),
            positive(
                "impact_factor",
                "Factor for impact and duty.",
                None,
                "φ",
                required=False,
                default=1.0,
                default_reason="factor already in the wheel load",
                hard_max=5.0,
            ),
            positive("rail_height", "Height of the rail, worn if it may wear.", "mm", "h_r"),
            positive("flange_thickness", "Thickness of the flange below the rail, with a wear plate.", "mm", "t_f"),
            positive("web_thickness", "Thickness of the web below the rail.", "mm", "t_w"),
            positive("wheel_spacing", "Distance to the next wheel with the same load.", "mm", "a_w", required=False),
            positive(
                "weld_throat", "Throat of each of the two fillet welds, for the weld check.", "mm", "a", required=False
            ),
            optional_zero(
                "shear_force", "Shear force of the girder at the wheel, for the weld check.", "kN", "V", "not counted"
            ),
            positive(
                "flange_first_moment",
                "First moment of area of flange and rail about the axis of the girder.",
                "cm**3",
                "S",
                required=False,
            ),
            positive("girder_inertia", "Moment of inertia of the girder.", "cm**4", "I", required=False),
            positive("allowable_stress", "Basic allowable stress of the load case.", "MPa", "σ_a"),
        ),
        outputs=(
            Output("utilization", "Worse one of web and weld.", "percent", "η"),
            Output("load_length", "Length of the web that carries the wheel.", "mm", "c"),
            Output("web_stress", "Compression at the top edge of the web.", "MPa", "σ_z"),
            Output("web_utilization", "Web stress over allowable stress.", "percent", "η_w"),
            Output("line_load", "Wheel load per length of web.", "kN/m", "q"),
            Output("weld_vertical", "Weld stress from the wheel load.", "MPa", "τ_v"),
            Output("weld_shear", "Weld stress from the shear force of the girder.", "MPa", "τ_h"),
            Output("weld_stress", "Both together.", "MPa", "τ_w"),
            Output("weld_utilization", "Weld stress over allowable shear stress of the weld.", "percent", "η_a"),
        ),
        formulas=(
            "c = 50 mm + 2·(h_r + t_f), at most a_w",
            "q = φ·P/c, σ_z = φ·P/(c·t_w), η_w = σ_z/σ_a",
            "τ_v = φ·P/(2·a·c), τ_h = V·S/(I·2·a), τ_w = √(τ_v² + τ_h²)",
            "η_a = τ_w·√2/σ_a, η = max(η_w, η_a)",
        ),
        assumptions=(
            "The rail stands right above the web.",
            "The wheel load goes through the fillet welds, also if the web touches the flange.",
        ),
        limitations=(
            INDIAN,
            "The wheel load also bends the flange if the rail stands beside the web. That is not included.",
            "Combine the web stress with bending and shear of the girder, and check buckling and fatigue of the web below the rail.",
            "Other codes use a wider or narrower load area for clamped rails and for rails on elastic pads.",
        ),
        sources=(
            is807(
                "18.2, figure 22, table 16",
                "Load spread at 45 degrees from a contact length of 50 mm, and allowable stresses.",
            ),
            STATICS,
        ),
        related=(
            "mechanical/K-3102",
            "mechanical/K-2101",
            "mechanical/K-3007",
            "mechanical/G-8208",
        ),
        formula=_formula,
    )
)
