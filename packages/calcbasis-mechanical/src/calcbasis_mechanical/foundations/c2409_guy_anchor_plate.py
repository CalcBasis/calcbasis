"""mechanical/C-2409 — Anchor plate of a guy rope (GB 50135)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50135, positive

CALC_ID = "mechanical/C-2409"


def _formula(v, ctx):
    b, length, depth, pull = v["plate_width"], v["plate_length"], v["depth"], v["pull"]
    angle = math.radians(v["rope_angle"])
    gamma = v["unit_weight"]
    if v["rope_angle"] > 45.0:
        lost = [n for n in ("uplift_angle", "critical_depth", "plate_weight") if v[n] is None]
        if lost:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rope steeper than 45° also needs {', '.join(lost)}.",
                hint="Tables 7.4.3-1 and 7.4.3-2 of GB 50135 give the angle and the critical depth; the angle is 0 for poor backfill.",
            )
        flat = b * math.sin(angle)
        body = min(depth, v["critical_depth"])
        slope = math.tan(math.radians(v["uplift_angle"]))
        volume = body * (flat * length + (flat + length) * body * slope + 4.0 / 3.0 * (body * slope) ** 2)
        volume += flat * length * (depth - body)
        soil = gamma * volume
        holds = soil / v["soil_safety"] + v["plate_weight"] / v["weight_safety"]
        result = {
            "allowable_pull": holds / math.sin(angle),
            "soil_weight": soil,
            "uplift_part": pull * math.sin(angle),
            "uplift_resistance": holds,
        }
    else:
        lost = [n for n in ("pressure_factor", "constant_factor") if v[n] is None]
        if lost:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a rope at 45° or flatter also needs {', '.join(lost)}.",
                hint="Take a_1 and a_2 from Table J.0.4-4 of GB 50135.",
            )
        result = {
            "allowable_pull": 0.5
            * gamma
            * b
            * length
            * min(b, depth, 1.0)
            * (v["pressure_factor"] * depth / b + v["constant_factor"])
            / v["soil_safety"]
        }
        ctx.warn("undisturbed_soil", "This formula is only for a plate in undisturbed soil.")
        if result["allowable_pull"] <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the two factors give no resistance.",
                hint="Check a_1 and a_2 in Table J.0.4-4.",
            )
    use = pull / result["allowable_pull"]
    if use > 1.0 + 1e-9:
        ctx.warn("pull_too_high", "The pull is above what the plate can hold. Go deeper or take a larger plate.")
    return {
        **result,
        "utilization": 100.0 * use,
        "plate_tilt": 90.0 - v["rope_angle"],
        "horizontal_part": pull * math.cos(angle),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Anchor plate of a guy rope (GB 50135)",
        version="1.0.0",
        summary="Pull that an inclined anchor plate in the ground can hold for a guyed mast, by the weight of the earth above it or, for flat ropes, by the soil in front, to GB 50135-2019.",
        keywords=(
            "guy anchor",
            "anchor plate",
            "guyed mast foundation",
            "deadman anchor",
            "inclined uplift",
            "earth weight method",
            "拉绳锚板",
            "拉线基础",
            "锚板抗拔",
            "桅杆拉绳地锚",
            "地锚",
            "土重法",
            "GB 50135",
        ),
        inputs=(
            positive(
                "pull", "Pull of the rope, characteristic combination. The plate is square to the rope.", "kN", "F"
            ),
            Param(
                "rope_angle", "Angle of the rope to the ground.", unit="deg", symbol="θ", hard_min=10.0, hard_max=90.0
            ),
            positive("plate_width", "Side of the plate in the plane of the rope.", "m", "b"),
            positive("plate_length", "Other side of the plate, level.", "m", "l"),
            positive("depth", "Depth of the middle of the plate below the ground.", "m", "h_t"),
            positive(
                "unit_weight",
                "Unit weight of the earth for this check (Table 7.4.3-1). Below water take off the buoyancy.",
                "kN/m**3",
                "γ_0",
            ),
            positive("plate_weight", "Weight of the anchor plate, for a rope steeper than 45°.", "kN", "G_f", False),
            Param(
                "uplift_angle",
                "Angle of the earth body to the vertical (Table 7.4.3-1), for a rope steeper than 45°.",
                unit="deg",
                symbol="α_0",
                required=False,
                hard_min=0.0,
                hard_max=45.0,
            ),
            positive(
                "critical_depth", "Critical depth (Table 7.4.3-2), for a rope steeper than 45°.", "m", "h_cr", False
            ),
            Param(
                "pressure_factor",
                "Factor a_1 of Table J.0.4-4, for a rope at 45° or flatter.",
                unit="1",
                symbol="a_1",
                required=False,
            ),
            Param(
                "constant_factor",
                "Factor a_2 of Table J.0.4-4, for a rope at 45° or flatter.",
                unit="1",
                symbol="a_2",
                required=False,
            ),
            positive(
                "soil_safety",
                "Safety factor on the soil, γ_R1 or γ_R3.",
                "1",
                "γ_R1",
                default=2.0,
                default_reason="the value of the standard",
            ),
            positive(
                "weight_safety",
                "Safety factor on the weight of the plate.",
                "1",
                "γ_R2",
                default=1.4,
                default_reason="the value of the standard",
            ),
        ),
        outputs=(
            Output("allowable_pull", "Pull that the plate can hold.", "kN", "F_a"),
            Output("utilization", "Pull over this value.", "percent", "η"),
            Output("soil_weight", "Weight of the earth body.", "kN", "G_e"),
            Output("uplift_part", "Vertical part of the pull.", "kN", "F_v"),
            Output("uplift_resistance", "Vertical resistance with the safety factors.", "kN", "R_v"),
            Output("horizontal_part", "Horizontal part of the pull.", "kN", "F_h"),
            Output("plate_tilt", "Angle of the plate to the horizontal.", "deg", "θ_1"),
        ),
        formulas=(
            "θ > 45°: F_a = R_v/sin θ, R_v = G_e/γ_R1 + G_f/γ_R2",
            "h = min(h_t, h_cr), t = tan α_0, θ_1 = 90° − θ",
            "G_e = γ_0·(h·(b·l·cos θ_1 + (b·cos θ_1 + l)·h·t + 4/3·h²·t²) + b·l·cos θ_1·(h_t − h))",
            "θ ≤ 45°: F_a = 0.5·γ_0·b·l·s·(a_1·h_t/b + a_2)/γ_R1, s = min(b, h_t, 1 m)",
            "F_v = F·sin θ, F_h = F·cos θ, η = F/F_a",
        ),
        assumptions=(
            "The rope pulls square to the plate.",
            "The earth body starts at the edges of the plate and opens by the angle α_0.",
        ),
        limitations=(
            SCOPE,
            "The tables of the standard are not copied: read the angle, the critical depth and a_1, a_2 there. Take α_0 = 0 when the backfill is not controlled.",
            "The formula for flat ropes in the copy of the standard that we could read lacks a length in its units. The smallest of the plate width, the depth and 1 m fills the gap, which never gives more than the printed numbers. Test the anchor before you rely on it.",
            "The standard gives no separate check of the horizontal part for steep ropes; check that the soil in front of the plate holds F_h.",
            "Strength of the plate, the rod and its anchorage are not covered.",
        ),
        sources=(gb50135("7.4.3, 7.4.4, J.0.2 and J.0.3", "Earth weight method and the formula for flat ropes."),),
        related=(
            "mechanical/C-2407",
            "mechanical/C-2408",
            "mechanical/C-2211",
        ),
        formula=_formula,
    )
)
