"""mechanical/C-9404 — Cantilever retaining wall: external stability (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, not_negative, positive, zero

CALC_ID = "mechanical/C-9404"
SCOPE = "Method of FHWA NHI-06-089 (allowable stress design). Newer AASHTO rules use load and resistance factors."


def _formula(v, ctx):
    toe, heel, slab = v["toe"], v["heel"], v["base_thickness"]
    low, top, stem = v["stem_bottom"], v["stem_top"], v["stem_height"]
    if top > low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stem is thicker at the top than at the bottom.",
            hint="stem_bottom is the thickness where the stem meets the base.",
        )
    phi, beta = math.radians(v["friction_angle"]), math.radians(v["backfill_slope"])
    if beta >= phi:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the backfill is steeper than its friction angle.",
            hint="backfill_slope must be below friction_angle.",
        )
    b = toe + low + heel
    root = math.sqrt(math.sin(phi + beta) * math.sin(phi - beta)) / math.cos(beta)
    share = math.cos(phi) ** 2 / (math.cos(beta) * (1.0 + root) ** 2)
    rise = heel * math.tan(beta)
    tall = slab + stem + rise
    soil, stone = v["soil_unit_weight"], v["concrete_unit_weight"]
    earth = share * soil * tall**2 / 2.0
    extra = share * v["surcharge"] * tall
    pieces = (
        (stone * b * slab, b / 2.0),
        (stone * top * stem, toe + low - top / 2.0),
        (stone * (low - top) * stem / 2.0, toe + (low - top) * 2.0 / 3.0),
        (soil * heel * stem, b - heel / 2.0),
        (soil * heel * rise / 2.0, b - heel / 3.0),
    )
    weight = sum(w for w, _ in pieces)
    held = sum(w * x for w, x in pieces)
    ahead, down = (earth + extra) * math.cos(beta), (earth + extra) * math.sin(beta)
    turn = (earth * tall / 3.0 + extra * tall / 2.0) * math.cos(beta)
    normal = weight + down
    d = (held + down * b - turn) / normal
    if d <= 0.0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the wall tips over.", hint="Make the base wider, mostly at the heel."
        )
    e = b / 2.0 - d
    limit = b / (6.0 if v["ground"] == "soil" else 4.0)
    sliding = (normal * math.tan(math.radians(v["base_friction_angle"])) + v["base_adhesion"] * b) / ahead
    if abs(e) <= b / 6.0 * (1.0 + 1e-12):
        largest, least = normal / b * (1.0 + 6.0 * abs(e) / b), max(normal / b * (1.0 - 6.0 * abs(e) / b), 0.0)
    else:
        largest, least = 2.0 * normal / (3.0 * (b / 2.0 - abs(e))), 0.0
    result = {
        "base_width": b,
        "pressure_height": tall,
        "earth_coefficient": share,
        "earth_pressure": earth + extra,
        "horizontal_force": ahead,
        "vertical_force": normal,
        "wall_weight": weight,
        "sliding_safety": sliding,
        "resultant_from_toe": d,
        "eccentricity": e,
        "eccentricity_use": 100.0 * abs(e) / limit,
        "largest_pressure": largest,
        "smallest_pressure": least,
        "equivalent_pressure": normal / (b - 2.0 * abs(e)),
    }
    fails = []
    if sliding < 1.5 * (1.0 - 1e-9):
        fails.append(f"sliding {sliding:.3g} (1.5)")
    if abs(e) > limit * (1.0 + 1e-9):
        fails.append(f"eccentricity {abs(e):.3g} m ({limit:.3g} m)")
    if v["ultimate_capacity"] is not None:
        result["bearing_safety"] = v["ultimate_capacity"] / largest
        if result["bearing_safety"] < 3.0 * (1.0 - 1e-9):
            fails.append(f"bearing {result['bearing_safety']:.3g} (3)")
    if fails:
        ctx.warn("wall_fails", "The wall does not pass (limit in brackets): " + "; ".join(fails) + ".")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cantilever retaining wall: external stability (FHWA)",
        version="1.0.0",
        summary="Earth pressure, sliding, eccentricity and soil pressure of a cantilever retaining wall of reinforced concrete with a sloping backfill, by the method of FHWA NHI-06-089, chapter 10.",
        keywords=(
            "cantilever retaining wall",
            "retaining wall external stability",
            "CIP wall",
            "Coulomb earth pressure",
            "sliding",
            "bearing pressure",
            "wall heel",
            "wall toe",
            "悬臂式挡土墙",
            "挡墙外部稳定",
            "库仑土压力",
            "踵板",
            "趾板",
            "FHWA",
        ),
        inputs=(
            positive("stem_height", "Height of the stem above the base.", "m", "H_s"),
            positive("stem_top", "Thickness of the stem at the top.", "m", "t_1"),
            positive(
                "stem_bottom", "Thickness of the stem at the base. The back is vertical, the front leans.", "m", "t_2"
            ),
            positive("base_thickness", "Thickness of the base.", "m", "D_b"),
            not_negative("toe", "Length of the toe in front of the stem.", "m", "L_t"),
            positive("heel", "Length of the heel behind the stem.", "m", "L_h"),
            Param(
                "friction_angle",
                "Friction angle of the backfill, without cohesion.",
                unit="deg",
                symbol="φ",
                hard_min=15.0,
                hard_max=50.0,
            ),
            Param(
                "backfill_slope",
                "Slope of the ground behind the wall.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=45.0,
                default=0.0,
                default_reason="level ground",
            ),
            positive("soil_unit_weight", "Unit weight of the backfill.", "kN/m**3", "γ"),
            positive(
                "concrete_unit_weight",
                "Unit weight of the concrete.",
                "kN/m**3",
                "γ_c",
                default=23.5,
                default_reason="150 lb per cubic foot, as in the manual",
            ),
            zero(
                "surcharge",
                "Even load on the ground behind the wall. Its weight on the heel is not counted.",
                "kPa",
                "q_s",
                "no surcharge",
            ),
            Param(
                "base_friction_angle",
                "Friction angle between base and ground. The manual takes three quarters of the friction angle of the ground in its example.",
                unit="deg",
                symbol="δ_b",
                hard_min=1.0,
                hard_max=45.0,
            ),
            zero("base_adhesion", "Adhesion between base and ground.", "kPa", "c_a", "no adhesion"),
            Param(
                "ground",
                "Ground below the base. The resultant may be B/6 off the centre on soil and B/4 on rock.",
                kind="choice",
                choices=("soil", "rock"),
                default="soil",
                default_reason="the stricter limit",
            ),
            positive(
                "ultimate_capacity",
                "Ultimate bearing capacity of the ground for this load (C-2201).",
                "kPa",
                "q_ult",
                False,
            ),
        ),
        outputs=(
            Output("base_width", "Width of the base.", "m", "B"),
            Output(
                "pressure_height",
                "Height over which the soil pushes, up to the ground above the end of the heel.",
                "m",
                "H",
            ),
            Output("earth_coefficient", "Active earth pressure coefficient.", "1", "K_a"),
            Output("earth_pressure", "Resultant of the earth pressure, parallel to the ground.", "kN/m", "P_a"),
            Output("horizontal_force", "Its horizontal part.", "kN/m", "P_h"),
            Output("vertical_force", "All vertical load on the ground.", "kN/m", "V"),
            Output("wall_weight", "Weight of wall and soil on the heel.", "kN/m", "W"),
            Output("sliding_safety", "Safety against sliding, 1.5 is needed.", "1", "FS_s"),
            Output("resultant_from_toe", "Distance from the toe to the resultant.", "m", "d"),
            Output(
                "eccentricity",
                "Distance from the centre of the base to the resultant, positive towards the toe.",
                "m",
                "e",
            ),
            Output("eccentricity_use", "Eccentricity over its limit.", "percent", "η_e"),
            Output("largest_pressure", "Largest pressure on the ground.", "kPa", "q_max"),
            Output("smallest_pressure", "Smallest pressure on the ground.", "kPa", "q_min"),
            Output("equivalent_pressure", "Even pressure on the reduced width.", "kPa", "q_eq"),
            Output("bearing_safety", "Ultimate capacity over the largest pressure, 3 is needed.", "1", "FS_bc"),
        ),
        formulas=(
            "H = D_b + H_s + L_h·tanβ",
            "K_a = cos²φ/(cosβ·(1 + √(sin(φ + β)·sin(φ − β))/cosβ)²)",
            "P_a = K_a·(γ·H²/2 + q_s·H), P_h = P_a·cosβ, P_v = P_a·sinβ, V = W + P_v",
            "FS_s = (V·tanδ_b + c_a·B)/P_h ≥ 1.5",
            "d = (ΣW_i·x_i + P_v·B − M_h)/V, M_h = K_a·cosβ·(γ·H³/6 + q_s·H²/2)",
            "e = B/2 − d ≤ B/6 on soil, B/4 on rock",
            "q_max = V/B·(1 + 6·e/B), q_min = V/B·(1 − 6·e/B), q_eq = V/(B − 2·e)",
            "FS_bc = q_ult/q_max ≥ 3",
        ),
        assumptions=(
            "The soil pushes on a vertical plane through the end of the heel, with the soil on the heel as part of the wall.",
            "The earth pressure acts parallel to the ground behind the wall.",
            "Soil on the toe and its passive pressure are not counted.",
            "The backfill is drained and has no cohesion.",
        ),
        limitations=(
            SCOPE,
            "When the resultant leaves the middle third, the largest pressure follows from balance without tension.",
            "Check the slip of the whole slope and the settlement as well.",
            "The strength of stem, heel and toe is a separate design (C-1403, C-1405).",
            "Water pressure, compaction and earthquake are not included.",
        ),
        sources=(
            fhwa_soils(
                "10.5.5, 10.6, Example 10-3", "External stability of cast in place walls, with a worked example."
            ),
        ),
        related=(
            "mechanical/C-9401",
            "mechanical/C-2201",
            "mechanical/L-1301",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)
