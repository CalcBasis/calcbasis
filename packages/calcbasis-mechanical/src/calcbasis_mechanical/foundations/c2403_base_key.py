"""mechanical/C-2403 — Sliding of a base with a key (FHWA)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, not_negative, positive, zero

CALC_ID = "mechanical/C-2403"
SCOPE = "Follows the FHWA Soils and Foundations manual (2006). Other codes limit the passive pressure in other ways."


def _formula(v, ctx):
    width, key, front = v["width"], v["key_depth"], v["key_distance"]
    if front > width:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the key lies behind the base.",
            hint="key_distance goes from the toe to the front of the key, at most the width.",
        )
    phi, c = math.radians(v["friction_angle"]), v["cohesion"]
    kp = math.tan(math.pi / 4.0 + phi / 2.0) ** 2
    top = kp * v["unit_weight"] * v["cover"] + 2.0 * c * math.sqrt(kp)
    bottom = top + kp * v["unit_weight"] * key
    passive = (top + bottom) / 2.0 * key
    friction = v["vertical_load"] * math.tan(math.radians(v["base_friction_angle"]))
    base = friction + v["adhesion"] * width
    keyed = friction + v["adhesion"] * (width - front) + c * front
    total = keyed + v["passive_share"] * passive
    push = v["horizontal_load"]
    safety = total / push
    if safety < v["required_safety"] * (1.0 - 1e-9):
        ctx.warn(
            "sliding",
            "The safety against sliding is too small even with the key. Make the key deeper or the base wider.",
        )
    if v["cover"] > 0.0:
        ctx.warn(
            "cover_must_stay",
            "The soil above the toe counts here. The manual ignores it, because it can be dug or washed away.",
        )
    return {
        "safety": safety,
        "safety_without_key": base / push,
        "resistance": total,
        "base_resistance": keyed,
        "passive_resistance": passive,
        "used_passive_resistance": v["passive_share"] * passive,
        "passive_factor": kp,
        "key_force": v["passive_share"] * passive,
        "key_moment": v["passive_share"] * key**2 * (top / 2.0 + (bottom - top) / 3.0),
        "required_utilization": 100.0 * v["required_safety"] / safety,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sliding of a base with a key (FHWA)",
        version="1.0.0",
        summary="Safety against sliding of a wall or footing with a concrete key below its base, with the passive pressure in front of the key, per metre of length.",
        keywords=(
            "shear key",
            "base key",
            "sliding resistance",
            "retaining wall key",
            "passive pressure",
            "keyed foundation",
            "抗滑键",
            "基底凸榫",
            "防滑键",
            "挡土墙凸榫",
            "抗滑移",
            "被动土压力",
        ),
        inputs=(
            positive(
                "vertical_load",
                "Vertical load on the base, per metre of length. Leave live load behind the wall out.",
                "kN/m",
                "V",
            ),
            positive("horizontal_load", "Horizontal load on the base, per metre of length.", "kN/m", "H"),
            positive("width", "Width of the base.", "m", "B"),
            positive("key_depth", "Depth of the key below the base.", "m", "h_k"),
            not_negative("key_distance", "Distance from the toe to the front of the key.", "m", "a_k"),
            Param(
                "friction_angle",
                "Friction angle of the soil below the base.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=45.0,
            ),
            zero("cohesion", "Cohesion of the soil below the base.", "kPa", "c", "sand"),
            Param(
                "base_friction_angle",
                "Friction angle between base and soil.",
                unit="deg",
                symbol="δ_b",
                hard_min=0.0,
                hard_max=45.0,
            ),
            zero("adhesion", "Adhesion between base and soil.", "kPa", "c_a", "none, on the safe side"),
            positive(
                "unit_weight",
                "Unit weight of the soil in front of the key. Below the water table take off the buoyancy.",
                "kN/m**3",
                "γ",
            ),
            zero("cover", "Depth of soil above the toe that surely stays.", "m", "D_c", "left out, as the manual does"),
            Param(
                "passive_share",
                "Share of the passive pressure that is counted. FHWA Figure 10-20 uses all of it with a safety factor of 1.5; less keeps the movement small.",
                unit="1",
                symbol="k_p",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "required_safety",
                "Safety factor that is wanted.",
                "1",
                "F_r",
                default=1.5,
                default_reason="the value of the manual for sliding",
            ),
        ),
        outputs=(
            Output("safety", "Safety factor against sliding.", "1", "F_S"),
            Output("safety_without_key", "Safety factor of the same base without the key.", "1", "F_0"),
            Output("resistance", "Whole resistance, per metre.", "kN/m", "F_R"),
            Output(
                "base_resistance",
                "Resistance of the base and of the soil block in front of the key, per metre.",
                "kN/m",
                "F_b",
            ),
            Output("passive_resistance", "Full passive pressure in front of the key, per metre.", "kN/m", "P_p"),
            Output("used_passive_resistance", "Passive pressure that is counted, per metre.", "kN/m", "P_u"),
            Output("passive_factor", "Factor of the passive pressure.", "1", "K_p"),
            Output("key_force", "Shear at the top of the key, per metre.", "kN/m", "V_k"),
            Output("key_moment", "Moment at the top of the key, per metre.", "kN*m/m", "M_k"),
            Output("required_utilization", "Wanted over present safety.", "percent", "η"),
        ),
        formulas=(
            "F_S = F_R/H, F_R = F_b + k_p·P_p",
            "F_b = V·tan δ_b + c_a·(B − a_k) + c·a_k",
            "P_p = K_p·γ·h_k·(D_c + h_k/2) + 2·c·√K_p·h_k, K_p = tan²(45° + φ/2)",
            "F_0 = (V·tan δ_b + c_a·B)/H, η = F_r/F_S",
            "V_k = P_u = k_p·P_p, M_k: moment of P_u about the base",
        ),
        assumptions=(
            "The block of soil between toe and key moves with the wall and shears along the level of the key.",
            "The passive pressure is that of Rankine for level ground.",
            "The friction angle of the base also holds below the block, as in the figure.",
        ),
        limitations=(
            SCOPE,
            "Full passive pressure needs a movement of some centimetres in loose soil.",
            "The figure is for rock, granular soil and stiff clay; a key in soft clay or in disturbed soil is of little use.",
            "Check the key itself as a cantilever for V_k and M_k, for example with mechanical/C-1403.",
        ),
        sources=(fhwa_soils("10.5.5, Figure 10-20", "Sliding resistance of a keyed base; safety factor 1.5."),),
        related=(
            "mechanical/C-2401",
            "mechanical/C-9404",
            "mechanical/C-9401",
            "mechanical/C-1410",
        ),
        formula=_formula,
    )
)
