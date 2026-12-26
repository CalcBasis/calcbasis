"""mechanical/J-6409 — apex of double tapered, curved and pitched cambered beams (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, F_MD, WIDTH, en1995, missing, wrong

CALC_ID = "mechanical/J-6409"


def _zone(shape: str, depth: float, tangent: float, radius: float | None, turn: float) -> float:
    """Side area of the apex zone in mm², Figure 6.9."""
    if shape == "double_tapered":
        return depth**2 * (1.0 - tangent / 4.0)
    outer = radius + depth
    if shape == "curved":
        return turn * (outer**2 - radius**2)
    edge = outer / (math.cos(turn) + math.sin(turn) * tangent)  # along the end of the zone from the centre
    return outer * edge * math.sin(turn) - turn * radius**2


def _formula(v, ctx):
    shape, width, depth = v["shape"], v["width"], v["apex_depth"]
    straight = shape == "double_tapered"
    tangent = math.tan(math.radians(v["apex_slope"]))
    if (shape == "curved") != (tangent == 0.0):
        raise wrong(CALC_ID, "apex_slope is 0 for a curved beam and above 0 for the others.", "Check the shape.")
    radius, curl, ratio = v["inner_radius"], 1.0, 0.0
    if not straight:
        if radius is None or v["lamination"] is None:
            raise missing(CALC_ID, "a curved lower edge needs inner_radius and lamination.", "Give both.")
        ratio = depth / (radius + 0.5 * depth)
        curl = min(1.0, 0.76 + 0.001 * radius / v["lamination"])
    if v["volume"] is not None:
        volume = v["volume"]
    elif straight or v["curve_slope"] is not None:
        volume = width * _zone(shape, depth, tangent, radius, math.radians(v["curve_slope"] or 0.0)) / 1e9
    else:
        raise missing(CALC_ID, "the volume of the apex zone is open.", "Give curve_slope or volume.")
    if v["beam_volume"] is not None:
        volume = min(volume, 2.0 * v["beam_volume"] / 3.0)
    along = 1.0 + 1.4 * tangent + 5.4 * tangent**2 + (0.35 - 8.0 * tangent) * ratio
    along += (0.6 + 8.3 * tangent - 7.8 * tangent**2) * ratio**2 + 6.0 * tangent**2 * ratio**3
    across = 0.2 * tangent + (0.25 - 1.5 * tangent + 2.6 * tangent**2) * ratio
    across += (2.1 * tangent - 4.0 * tangent**2) * ratio**2
    nominal = 6e6 * v["moment"] / (width * depth**2)
    bending = along * nominal
    tension = max(across * nominal - 0.6 * v["top_load"] / width, 0.0)
    size, spread = (0.01 / volume) ** 0.2, 1.7 if shape == "pitched_cambered" else 1.4
    strength = size * spread * v["tension_strength_90"]
    bending_use, tension_use = bending / (curl * v["bending_strength"]), tension / strength
    if v["shear_stress"] > 0.0:
        if v["shear_strength"] is None:
            raise missing(CALC_ID, "a shear stress needs shear_strength.", "Give the design shear strength.")
        tension_use += v["shear_stress"] / v["shear_strength"]
    if v["top_load"] > 0.0:
        ctx.warn("national_choice", "Equation 6.55 with the load on top holds only where the National Annex allows it.")
    if max(bending_use, tension_use) > 1.0 + 1e-9:
        ctx.warn(
            "overloaded",
            "The apex is not strong enough. Tension across the grain can be taken by glued-in rods or screws.",
        )
    return {
        "bending_stress": bending,
        "bending_factor": along,
        "radius_factor": curl,
        "tension_stress": tension,
        "tension_factor": across,
        "zone_volume": volume,
        "volume_factor": size,
        "spread_factor": spread,
        "reduced_strength": strength,
        "bending_use": bending_use,
        "tension_use": tension_use,
        "utilization": max(bending_use, tension_use),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Apex of double tapered, curved and pitched cambered beams (Eurocode 5)",
        version="1.0.0",
        summary="Bending stress and tension across the grain at the top of a glulam beam with two slopes, a curve or both.",
        keywords=(
            "apex",
            "tension perpendicular to grain",
            "curved beam",
            "pitched cambered beam",
            "double tapered beam",
            "kvol",
            "kdis",
            "横纹拉应力",
            "顶点",
            "曲线梁",
            "驼峰梁",
            "双坡梁",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "shape",
                "double_tapered: straight below, two slopes on top. curved: even depth. pitched_cambered: curved below, two slopes on top.",
                kind="choice",
                choices=("double_tapered", "curved", "pitched_cambered"),
            ),
            WIDTH,
            Param("apex_depth", "Depth at the apex.", unit="mm", symbol="h_ap", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "apex_slope",
                "Slope of the top edge at the apex, 0 for a curved beam.",
                unit="deg",
                symbol="α_ap",
                required=False,
                default=0.0,
                default_reason="curved beam",
                hard_min=0.0,
                hard_max=30.0,
            ),
            Param(
                "inner_radius",
                "Radius of the lower edge. Not for a double tapered beam.",
                unit="mm",
                symbol="r_in",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lamination",
                "Thickness of the laminations. Not for a double tapered beam.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "curve_slope",
                "Slope of the lower edge beside the curve. Brings the volume of the apex zone.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
            ),
            Param(
                "volume",
                "Volume of the apex zone, if it is known.",
                unit="m**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_volume",
                "Volume of the whole beam. Two thirds of it limit the volume that counts.",
                unit="m**3",
                symbol="V_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Design moment at the apex that opens the curve.",
                unit="kN*m",
                symbol="M_ap",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            F_MD,
            Param(
                "tension_strength_90",
                "Design tensile strength across the grain.",
                unit="MPa",
                symbol="f_t,90,d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_stress",
                "Design shear stress in the apex zone.",
                unit="MPa",
                symbol="τ_d",
                required=False,
                default=0.0,
                default_reason="no shear at the apex",
                hard_min=0.0,
            ),
            Param(
                "shear_strength",
                "Design shear strength.",
                unit="MPa",
                symbol="f_v,d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "top_load",
                "Load on top of the beam at the apex. Counted only where the National Annex allows equation 6.55.",
                unit="kN/m",
                symbol="p_d",
                required=False,
                default=0.0,
                default_reason="recommended equation 6.54",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("bending_stress", "Bending stress at the apex.", "MPa", "σ_m,d"),
            Output("bending_factor", "Factor for the bending stress.", "1", "k_l"),
            Output("radius_factor", "Factor for laminations bent to the curve.", "1", "k_r"),
            Output("tension_stress", "Tension across the grain.", "MPa", "σ_t,90,d"),
            Output("tension_factor", "Factor for the tension across the grain.", "1", "k_p"),
            Output("zone_volume", "Volume that counts.", "m**3", "V_c"),
            Output("volume_factor", "Factor for the volume.", "1", "k_vol"),
            Output("spread_factor", "Factor for the spread of the stress.", "1", "k_dis"),
            Output("reduced_strength", "Strength across the grain with both factors.", "MPa", "f_90"),
            Output("bending_use", "Utilization in bending.", "1", "U_m"),
            Output("tension_use", "Utilization across the grain, with shear.", "1", "U_90"),
            Output("utilization", "Largest utilization.", "1", "U"),
        ),
        formulas=(
            "σ_m,d = k_l·6·M_ap/(b·h_ap²) ≤ k_r·f_m,d",
            "k_l = k_1 + k_2·(h_ap/r) + k_3·(h_ap/r)² + k_4·(h_ap/r)³, r = r_in + 0.5·h_ap",
            "k_1 = 1 + 1.4·tan α + 5.4·tan²α, k_2 = 0.35 - 8·tan α",
            "k_3 = 0.6 + 8.3·tan α - 7.8·tan²α, k_4 = 6·tan²α",
            "σ_t,90,d = k_p·6·M_ap/(b·h_ap²) - 0.6·p_d/b",
            "k_p = 0.2·tan α + (0.25 - 1.5·tan α + 2.6·tan²α)·(h_ap/r) + (2.1·tan α - 4·tan²α)·(h_ap/r)²",
            "τ_d/f_v,d + σ_t,90,d/(k_dis·k_vol·f_t,90,d) ≤ 1, k_vol = (0.01 m³/V)^0.2",
        ),
        assumptions=(
            "Glulam, or LVL with all veneers along the beam. The laminations follow the lower edge.",
            "The curve is symmetric about the apex.",
        ),
        limitations=(
            EC5_SCOPE,
            "The parts beside the apex need the check of a tapered beam, mechanical/J-6408.",
            "Drying of the wood adds tension across the grain that is not in the stress. Many beams with a high utilization here are reinforced for that reason.",
            "A moment that closes the curve gives compression across the grain and is not covered.",
        ),
        sources=(en1995("6.4.3", "Equations 6.41 to 6.59 and Figure 6.9."),),
        related=(
            "mechanical/J-6408",
            "mechanical/J-6706",
            "mechanical/J-6404",
        ),
        formula=_formula,
    )
)
