"""mechanical/C-6611 — Passive resistance of a pile cap (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import gec3
from ._gb import not_negative, positive, statics, zero

CALC_ID = "mechanical/C-6611"

# Movement for the full resistance over the height, Table 12-1.
_MOVEMENT = {"dense_sand": 0.01, "medium_sand": 0.02, "loose_sand": 0.04, "silt": 0.05, "clay": 0.05}
SCOPE = "Follows a manual of the FHWA. The AASHTO specifications decide for a bridge in the United States."


def _formula(v, ctx):
    top, height = v["top_depth"], v["cap_height"]
    bottom = top + height
    start = max(top, v["lost_depth"])
    if start >= bottom:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the whole face lies in the soil that does not count.",
            hint="lost_depth is measured from the ground surface.",
        )
    pressure = (
        v["passive_factor"]
        if v["passive_factor"] is not None
        else math.tan(math.radians(45.0 + v["friction_angle"] / 2.0)) ** 2
    )
    joined = 2.0 * v["cohesion"] * math.sqrt(pressure)
    weight = v["unit_weight"]
    if pressure > 3.0 * math.tan(math.radians(45.0 + v["friction_angle"] / 2.0)) ** 2:
        ctx.warn("large_factor", "The passive factor is more than three times the one without wall friction.")
    # With lost_depth the soil above it is gone.
    low, high = (weight * (z - v["lost_depth"]) * pressure + joined for z in (start, bottom))
    full = v["cap_width"] * (low + high) / 2.0 * (bottom - start)
    if full <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the soil has no strength.", hint="Give friction_angle, cohesion or both."
        )
    fast = _MOVEMENT[v["fill"]] * bottom
    result = {"full_resistance": full, "passive_factor_used": pressure}
    if v["curve"] == "straight":
        end = fast
        stiffness = full / fast
        share = min(v["movement"] / 1000.0 / fast, 1.0)
    else:
        half = v["half_movement"]
        if half is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the hyperbolic curve needs half_movement.",
                hint="Movement at half of the full resistance, from tests.",
            )
        half /= 1000.0
        end = (0.10 if v["fill"] in ("silt", "clay") else 0.05) * bottom
        if half >= end / 2.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: half of the resistance would come later than on a straight line.",
                hint=f"half_movement must be less than {500.0 * end:.4g} mm.",
            )
        stiffness = full / 2.0 / half
        y = v["movement"] / 1000.0
        rise, bend = 2.0 * stiffness - full / end, 2.0 * (stiffness / full - 1.0 / end)
        share = 1.0 if y >= end else rise * y / (1.0 + bend * y) / full
    now = share * full
    usable = now / v["safety_factor"]
    result = {
        "mobilized_resistance": now,
        "usable_resistance": usable,
        **result,
        "mobilized": 100.0 * share,
        "full_movement": 1000.0 * end,
        "stiffness": stiffness,
        "force_depth": start + (bottom - start) * (low + 2.0 * high) / (3.0 * (low + high)),
    }
    if v["load"] is not None:
        result["utilization"] = use = 100.0 * v["load"] / usable
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Passive resistance of a pile cap (FHWA)",
        version="1.0.0",
        summary="Earth resistance on the front face of a pile cap, and the part of it that a given lateral movement mobilizes, by the straight or the hyperbolic curve of the FHWA seismic manual.",
        keywords=(
            "承台前面的土抵抗水平力",
            "承台前面的土能抵抗多少",
            "soil in front of a pile cap helps",
            "pile cap",
            "passive resistance",
            "passive earth pressure",
            "lateral resistance",
            "cap stiffness",
            "mobilized pressure",
            "hyperbolic curve",
            "承台侧面土抗力",
            "被动土压力",
            "承台水平抗力",
            "承台刚度",
            "水平位移",
            "双曲线模型",
        ),
        inputs=(
            positive("cap_width", "Width of the front face, across the load.", "m", "B"),
            positive("cap_height", "Height of the cap.", "m", "h"),
            not_negative("top_depth", "Depth of the top of the cap below the ground surface.", "m", "z_t"),
            not_negative(
                "lost_depth",
                "Depth of soil that may be gone: scour, digging, frost, drying. Zero when all of it stays.",
                "m",
                "z_0",
            ),
            positive("unit_weight", "Effective unit weight of the soil.", "kN/m**3", "γ"),
            Param(
                "friction_angle",
                "Friction angle of the soil in front of the cap.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=45.0,
            ),
            zero("cohesion", "Cohesion of the soil in front of the cap.", "kPa", "c", "no cohesion, on the safe side"),
            positive(
                "passive_factor", "Passive earth pressure factor. Without it, the Rankine factor.", "1", "K_p", False
            ),
            positive("movement", "Lateral movement of the cap.", "mm", "y"),
            Param(
                "fill",
                "Soil in front of the cap: it sets the movement for the full resistance.",
                kind="choice",
                choices=("dense_sand", "medium_sand", "loose_sand", "silt", "clay"),
            ),
            Param(
                "curve",
                "straight line up to the full resistance, or hyperbolic curve.",
                kind="choice",
                choices=("straight", "hyperbolic"),
                default="straight",
                default_reason="it needs no test data",
            ),
            positive("half_movement", "Hyperbolic: movement at half of the full resistance.", "mm", "y_50", False),
            positive(
                "safety_factor",
                "Safety factor on the mobilized resistance.",
                "1",
                "F_S",
                default=1.5,
                default_reason="a usual value; set 1 for a stiffness only",
            ),
            positive("load", "Part of the lateral load that the cap shall take.", "kN", "H", False),
        ),
        outputs=(
            Output("mobilized_resistance", "Resistance at this movement.", "kN", "P"),
            Output("usable_resistance", "The same over the safety factor.", "kN", "P_a"),
            Output("utilization", "Load over the usable resistance.", "percent", "η"),
            Output("full_resistance", "Full passive resistance.", "kN", "P_p"),
            Output("mobilized", "Mobilized part of the full resistance.", "percent", "m_p"),
            Output("full_movement", "Movement for the full resistance.", "mm", "y_max"),
            Output("stiffness", "Stiffness: straight line, or secant at half of the resistance.", "kN/m", "K"),
            Output("passive_factor_used", "Passive earth pressure factor that was used.", "1", "K_1"),
            Output("force_depth", "Depth of the force below the ground surface.", "m", "z_P"),
        ),
        formulas=(
            "p(z) = K_1·γ·(z − z_0) + 2·c·√K_1",
            "P_p = B·∫ p(z) dz over the face below z_0",
            "K_1 = K_p, or tan²(45° + φ/2)",
            "straight: P = K·y ≤ P_p, K = P_p/y_max, y_max = F_w·H_b",
            "hyperbolic: P = A·y/(1 + C·y), K = P_p/(2·y_50)",
            "A = 2·K − P_p/y_max, C = 2·(K/P_p − 1/y_max)",
            "y_max = 0.05·H_b, in silt and clay 0.10·H_b",
            "P_a = P/F_S, η = H/P_a",
        ),
        assumptions=(
            "H_b is the depth of the bottom of the cap. F_w is 0.01, 0.02 and 0.04 for dense, medium and loose sand, 0.05 for silt and clay.",
            "Friction on the sides and below the cap is left out, as the manual advises.",
            "The cap moves without tilting. The force counts for the width of the face only.",
        ),
        limitations=(
            SCOPE,
            "Count on this resistance only where the soil stays in place and is well compacted against the cap.",
            "Passive factors with wall friction, above all from the log spiral, can be much larger than Rankine's. Large ones need care.",
            "For group effects by JGJ 94 see mechanical/C-6603.",
        ),
        sources=(
            gec3(
                "10.6.3, 12.2.1, 12.2.2, Table 12-1, equations 12-2 to 12-7",
                "Cap stiffness, movement for the full resistance and both curves.",
            ),
            statics,
        ),
        related=(
            "mechanical/C-6603",
            "mechanical/C-6610",
            "mechanical/C-6612",
            "mechanical/C-6608",
        ),
        formula=_formula,
    )
)
