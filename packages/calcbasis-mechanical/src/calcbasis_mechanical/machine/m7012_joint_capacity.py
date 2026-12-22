"""mechanical/M-7012 — universal joint: forces on the cross, needle bearing life and trunnion stress."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._bearing import iso_281
from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-7012"
CROSS = Source(
    title="Couple on the cross of a universal joint",
    license_status="own_derivation",
    note="The yokes can only press on the cross within its plane, so the couple stands at right angles to the cross. Its part along the driving shaft is the torque, which gives T·√(1 + tan²β·cos²φ) for all four "
    "trunnions. In each turn a needle bearing swings by 2·β there and back, which counts as β/90° of a full turn.",
)
LIFE = iso_281(
    "Basic rating life", "Exponent 10/3 for roller bearings; here with the turns that have the same rolling way."
)
STEPS = 360
POWER = 10.0 / 3.0


def _formula(v, ctx):
    beta, arm = math.radians(v["angle"]), v["cross_distance"]
    torque = v["torque"]
    base = 1e3 * torque / arm
    values = [math.sqrt(1.0 + (math.tan(beta) * math.cos(2.0 * math.pi * k / STEPS)) ** 2) for k in range(STEPS)]
    peak = base / math.cos(beta)
    mean = base * (sum(x**POWER for x in values) / STEPS) ** (1.0 / POWER)
    out = {
        "trunnion_force": peak,
        "lowest_trunnion_force": base,
        "equivalent_force": mean,
        "peak_torque": torque / math.cos(beta),
    }
    if v["dynamic_rating"] is not None:
        need(CALC_ID, v, "the life", "speed")
        ratio = 1e3 * v["dynamic_rating"] / mean
        swing = v["angle"] / 90.0
        life = 1e6 * ratio**POWER / swing
        out.update(
            life_turns=life,
            life=life / (60.0 * v["speed"]),
            equivalent_speed=v["speed"] * swing,
        )
        if v["wanted_life"] is not None:
            need_c = mean * (v["wanted_life"] * 60.0 * v["speed"] * swing / 1e6) ** (1.0 / POWER)
            out["needed_rating"] = need_c / 1e3
            out["torque_for_life"] = torque * 1e3 * v["dynamic_rating"] / need_c
            if out["life"] < v["wanted_life"] * (1.0 - 1e-9):
                ctx.warn(
                    "life_short",
                    "The needle bearings do not reach the wanted life. Take a larger joint or a smaller angle.",
                )
        if ratio < 2.0:
            ctx.warn(
                "heavy_load", "The force is more than half of the dynamic rating. The life formula does not hold there."
            )
    if v["static_rating"] is not None:
        out["static_safety"] = 1e3 * v["static_rating"] / peak
        if out["static_safety"] < 1.0:
            ctx.warn(
                "needles_dent",
                "The largest force is above the static rating. The needles press dents into the trunnion.",
            )
    if v["trunnion_diameter"] is not None:
        need(CALC_ID, v, "the stress in the trunnion", "load_arm")
        d, bore = v["trunnion_diameter"], v["trunnion_bore"]
        if bore >= d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bore is not smaller than the trunnion.",
                hint="trunnion_bore is the diameter of the grease hole along the trunnion.",
            )
        bend = 32.0 * d * peak * v["load_arm"] / (math.pi * (d**4 - bore**4))
        shear = 4.0 * peak / (math.pi * (d**2 - bore**2))
        out.update(bending_stress=bend, shear_stress=shear, equivalent_stress=math.sqrt(bend**2 + 3.0 * shear**2))
        if v["allowable_stress"] is not None:
            out["stress_utilization"] = out["equivalent_stress"] / v["allowable_stress"]
            if out["stress_utilization"] > 1.0 + 1e-9:
                ctx.warn("trunnion_overstressed", "The stress at the root of the trunnion is above the allowable one.")
    if v["angle"] < 2.0:
        ctx.warn(
            "small_angle",
            "Below about 2° the needles hardly roll. They can dig into the trunnion, whatever the life formula says.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Universal joint: trunnion forces and bearing life",
        version="1.0.0",
        summary="Force on the trunnions of a universal joint, life of its needle bearings, static safety and stress at the root of the trunnion.",
        keywords=(
            "universal joint life",
            "cardan joint capacity",
            "cross trunnion force",
            "needle bearing universal joint",
            "u-joint torque capacity",
            "spider trunnion stress",
            "万向节寿命",
            "万向节扭矩容量",
            "十字轴受力",
            "十字轴滚针轴承",
            "十字轴强度",
        ),
        inputs=(
            positive("torque", "Torque of the driving shaft, with the service factor.", "N*m", "T"),
            Param(
                "angle",
                "Working angle between the shafts.",
                unit="deg",
                symbol="β",
                required=True,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
            ),
            positive("cross_distance", "Distance between the middles of two opposite needle bearings.", "mm", "D_k"),
            optional("speed", "Speed of the driving shaft.", "rpm", "n"),
            optional("dynamic_rating", "Dynamic load rating of one needle bearing.", "kN", "C"),
            optional("static_rating", "Static load rating of one needle bearing.", "kN", "C_0"),
            optional("wanted_life", "Wanted life.", "h", "L_w"),
            optional("trunnion_diameter", "Diameter of the trunnion.", "mm", "d"),
            Param(
                "trunnion_bore",
                "Bore of the trunnion for grease.",
                unit="mm",
                symbol="d_b",
                default=0.0,
                default_reason="solid",
                hard_min=0.0,
            ),
            optional("load_arm", "Distance from the middle of the needles to the root of the trunnion.", "mm", "s"),
            optional("allowable_stress", "Allowable equivalent stress in the trunnion.", "MPa", "σ_zul"),
        ),
        outputs=(
            Output("trunnion_force", "Largest force on each trunnion.", "N", "F_max"),
            Output("lowest_trunnion_force", "Lowest force on each trunnion.", "N", "F_min"),
            Output("equivalent_force", "Constant force with the same bearing life.", "N", "F_m"),
            Output("peak_torque", "Couple on the cross at the worst angle.", "N*m", "T_max"),
            Output("life", "Basic rating life of the needle bearings.", "h", "L_h"),
            Output("life_turns", "Turns of the shaft in this time.", "1", "N_L"),
            Output("equivalent_speed", "Speed of a turning bearing with the same rolling way.", "rpm", "n_e"),
            Output("needed_rating", "Dynamic rating for the wanted life.", "kN", "C_req"),
            Output("torque_for_life", "Torque at which the wanted life is reached.", "N*m", "T_L"),
            Output("static_safety", "Static rating over largest force.", "1", "S_0"),
            Output("bending_stress", "Bending stress at the root of the trunnion.", "MPa", "σ_b"),
            Output("shear_stress", "Shear stress there.", "MPa", "τ"),
            Output("equivalent_stress", "Both together.", "MPa", "σ_v"),
            Output("stress_utilization", "Equivalent stress over allowable stress.", "1", "u"),
        ),
        formulas=(
            "F(φ) = T/D_k·√(1 + tan²β·cos²φ), F_min = T/D_k, F_max = T/(D_k·cos β)",
            "F_m = [mean of F(φ)^(10/3) over one turn]^(3/10)",
            "n_e = n·β/90°, L_h = 10⁶·(C/F_m)^(10/3)/(60·n_e), N_L = 60·n·L_h",
            "C_req = F_m·(60·n_e·L_w/10⁶)^(3/10), T_L = T·C/C_req, S_0 = C_0/F_max",
            "σ_b = 32·d·F_max·s/[π·(d⁴ − d_b⁴)], τ = 4·F_max/[π·(d² − d_b²)], σ_v = √(σ_b² + 3·τ²)",
        ),
        assumptions=(
            "The four trunnions share the couple evenly, and the force acts in the middle of the needles.",
            "The driven shaft runs without mass effects; its uneven speed adds torque that is not contained.",
            "All needles roll without tilting.",
        ),
        limitations=(
            "The life is that of one bearing. That of all four together is lower, about 0.4 of it with the Weibull slope of 1.5 that ISO 281 uses.",
            "The notch at the root of the trunnion raises the stress. Compare with a fatigue strength that contains it.",
            "Makers rate their joints with formulas of their own; use those for the final choice.",
        ),
        sources=(CROSS, LIFE),
        related=("mechanical/M-7010", "mechanical/M-7011", "mechanical/M-3110"),
        formula=_formula,
    )
)
