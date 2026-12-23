"""mechanical/G-7629 — pot bearing of a bridge, AASHTO LRFD 14.7.4 after the FHWA superstructure manual."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7629"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KSI = 6.894757293168361


def _formula(v, ctx):
    d, fy, turn = v["pot_diameter"], v["yield_strength"], v["rotation"]
    lateral = v["horizontal_load"] * 1000.0
    stress = v["service_load"] * 1000.0 / (pi * d**2 / 4.0)
    limit = 3.5 * _KSI
    bending = sqrt(25.0 * lateral * turn / fy)
    share, least = (0.06, 19.05) if v["support"] == "concrete" else (0.04, 12.7)
    rim = max(1.5 * lateral / (d * fy), 3.175, 0.03 * d)
    out = {
        "stress_ratio": stress / limit,
        "disc_stress": stress,
        "minimum_diameter": sqrt(4.0 * v["service_load"] * 1000.0 / (pi * limit)),
        "disc_thickness": 3.33 * d * turn,
        "wall_thickness": max(d * stress / (1.25 * fy), 19.05, bending),
        "base_thickness": max(bending, share * d, least),
        "piston_thickness": 0.06 * d,
        "rim_height": rim,
        "clearance": max(turn * (rim - 0.5 * d * turn), 0.508),
        "ring_width": max(0.02 * d, 6.35),
        "round_ring_diameter": max(0.0175 * d, 3.96875),
    }
    if stress > limit:
        ctx.warn("disc_stress", "The pressure on the rubber disc is above 24.1 MPa (3.5 ksi): use a larger pot.")
    if out["ring_width"] > 19.05:
        ctx.warn(
            "ring_width", "The flat ring would be wider than 19 mm (0.75 in), which is not allowed: use a round ring."
        )
    if v["minimum_load"] is not None and v["minimum_load"] < 0.2 * v["service_load"]:
        ctx.warn("small_load", "The smallest vertical load is below 20 % of the service load.")
    if v["plate_area"] is not None:
        if v["strength_load"] is None or v["concrete_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the concrete check needs strength_load and concrete_strength. No result is returned.",
                hint="Enter both, or leave out plate_area.",
            )
        resistance = 0.7 * 0.85 * v["concrete_strength"] * v["plate_area"] * v["confinement_factor"] / 1000.0
        out["concrete_resistance"] = resistance
        out["concrete_ratio"] = v["strength_load"] / resistance
        if out["concrete_ratio"] > 1.0:
            ctx.warn("concrete", "The concrete under the masonry plate is overstressed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pot bearing of a bridge: rubber disc, pot wall and base, piston, sealing rings (AASHTO LRFD)",
        version="1.0.0",
        summary="Pressure on the rubber disc of a pot bearing and the smallest dimensions of disc, pot wall, pot base, piston, rim, clearance and sealing rings, with the check of the concrete below.",
        keywords=(
            "pot bearing design AASHTO 14.7.4",
            "high load multi-rotational bearing",
            "pot wall thickness lateral load",
            "elastomeric disc pot bearing 3.5 ksi",
            "sealing ring piston clearance pot bearing",
            "盆式橡胶支座 设计 AASHTO",
            "盆式支座 盆环 壁厚 底板",
            "桥梁 盆式支座 橡胶板 压应力",
        ),
        inputs=(
            Param("pot_diameter", "Inner diameter of the pot.", unit="mm", symbol="D_p", **_POS),
            Param("service_load", "Largest vertical service load.", unit="kN", symbol="P_s", **_POS),
            Param(
                "horizontal_load",
                "Largest horizontal load, strength or extreme event.",
                unit="kN",
                symbol="H_u",
                hard_min=0.0,
            ),
            Param("rotation", "Largest design rotation for strength.", unit="rad", symbol="θ_u", hard_max=0.1, **_POS),
            Param("yield_strength", "Yield strength of the steel.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "support",
                "What lies under the pot base: concrete or grout, or a steel plate or girder.",
                kind="choice",
                choices=("concrete", "steel"),
            ),
            Param(
                "minimum_load",
                "Smallest vertical service load.",
                unit="kN",
                symbol="P_min",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "strength_load", "Largest vertical load for strength.", unit="kN", symbol="P_u", required=False, **_POS
            ),
            Param(
                "plate_area",
                "Area of the masonry plate on the concrete.",
                unit="mm^2",
                symbol="A_1",
                required=False,
                **_POS,
            ),
            Param(
                "concrete_strength",
                "Compressive strength of the concrete.",
                unit="MPa",
                symbol="f'_c",
                required=False,
                **_POS,
            ),
            Param(
                "confinement_factor",
                "Factor m for concrete around the loaded area.",
                unit="1",
                symbol="m",
                default=1.0,
                default_reason="Safe side, as in the example.",
                hard_max=2.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("stress_ratio", "Pressure on the disc over 24.1 MPa.", "1", "σ_s/σ_lim"),
            Output("disc_thickness", "Smallest thickness of the rubber disc.", "mm", "h_r"),
            Output("wall_thickness", "Smallest pot wall.", "mm", "t_w"),
            Output("base_thickness", "Smallest pot base.", "mm", "t_b"),
            Output("piston_thickness", "Smallest piston thickness.", "mm", "t_p"),
            Output("rim_height", "Smallest height from the pot rim to the underside of the piston.", "mm", "h_w"),
            Output("clearance", "Smallest gap between pot and piston.", "mm", "c"),
            Output("ring_width", "Smallest width of three flat rings. Depth: 0.2 times the width.", "mm", "b_r"),
            Output("round_ring_diameter", "Smallest diameter of one round ring instead.", "mm", "d_r"),
            Output("concrete_ratio", "Load over the concrete resistance.", "1", "η_c"),
            Output("disc_stress", "Pressure on the disc.", "MPa", "σ_s", intermediate=True),
            Output("minimum_diameter", "Pot diameter at the pressure limit.", "mm", "D_min", intermediate=True),
            Output("concrete_resistance", "Resistance of the concrete.", "kN", "P_r", intermediate=True),
        ),
        formulas=(
            "σ_s = 4·P_s/(π·D_p²) ≤ 24.1 MPa (3.5 ksi)",
            "h_r = 3.33·D_p·θ_u",
            "t_w = max[D_p·σ_s/(1.25·F_y), 19.05 mm, √(25·H_u·θ_u/F_y)]",
            "Concrete: t_b = max[√(25·H_u·θ_u/F_y), 0.06·D_p, 19.05 mm]",
            "Steel: t_b = max[√(25·H_u·θ_u/F_y), 0.04·D_p, 12.7 mm]",
            "t_p = 0.06·D_p",
            "h_w = max[1.5·H_u/(D_p·F_y), 3.175 mm, 0.03·D_p]",
            "c = max[θ_u·(h_w − D_p·θ_u/2), 0.508 mm]",
            "b_r = max(0.02·D_p, 6.35 mm), d_r = max(0.0175·D_p, 3.97 mm)",
            "P_r = 0.7·0.85·f'_c·A_1·m",
        ),
        assumptions=(
            "The surfaces of the disc are lubricated.",
            "The clearance is found with the smallest rim height.",
        ),
        limitations=(
            "Sliding surface, guide bars, top plate and anchorage are not covered.",
            "The masonry plate itself needs a bending check.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "8.2.4.2.1 (pages 8.33 to 8.40)",
                "The example gives 3.26 ksi, 0.84 in, 0.94 in, 0.72 in, 1.08 in, 0.54 in, 0.02 in and 1,866 kip.",
            ),
        ),
        related=(
            "mechanical/G-7628",
            "mechanical/G-7630",
        ),
        formula=_formula,
    )
)
