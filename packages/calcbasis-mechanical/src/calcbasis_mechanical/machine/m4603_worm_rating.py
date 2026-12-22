"""mechanical/M-4603 — wear and strength rating of a worm gear pair (IS 7443)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-4603"
IS_7443 = Source(
    title="IS 7443:2002, Method for load rating of worm gears (first revision)",
    publisher="Bureau of Indian Standards, 2002",
    license_status="cite_only",
    section="5 and 6, example A-1",
    url="https://law.resource.org/pub/in/bis/S01/is.7443.2002.pdf",
    note="Aligned with BS 721 Part 2:1983. The tables of the stress factors and the zone factor and the charts of the speed factors are not "
    "reproduced; their values are inputs. The example A-1 is a verification case.",
)
NORMAL_HOURS = 26000.0


def _formula(v, ctx):
    m, q = v["module"], v["diameter_quotient"]
    starts = whole(CALC_ID, v["starts"], "the number of worm threads", 1)
    teeth = whole(CALC_ID, v["wheel_teeth"], "the number of wheel teeth", 1)
    worm, wheel = q * m, teeth * m
    lead = math.atan(starts / q)
    speed = v["worm_speed"]
    rubbing = math.pi * worm * speed / (60e3 * math.cos(lead))
    normal_width = 2.0 * m * math.sqrt(q + 1.0)
    width = v["face_width"] if v["face_width"] is not None else normal_width
    if width > 1.15 * normal_width * (1.0 + 1e-6):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wheel is {width:g} mm wide; the method counts at most {1.15 * normal_width:.4g} mm.",
            hint="Give the face width of the worm wheel, at most 2.3·m·√(q + 1).",
        )
    zone = v["zone_factor"] * width / normal_width
    reach = m * (q + 2.0) + 0.4 * m * math.cos(lead)
    root = reach * math.asin(width / reach)
    time = v["running_hours"]
    wear_life = (27000.0 / (1000.0 + time)) ** (1.0 / 3.0)
    strength_life = (26200.0 / (200.0 + time)) ** (1.0 / 7.0)
    surface = 0.00191 * zone * wheel**1.8 * m
    bending = 0.0018 * m * root * wheel * math.cos(lead)
    limits = {
        "worm_wear_torque": wear_life * surface * v["worm_wear_speed_factor"] * v["worm_surface_factor"],
        "wheel_wear_torque": wear_life * surface * v["wheel_wear_speed_factor"] * v["wheel_surface_factor"],
        "worm_strength_torque": strength_life * bending * v["worm_strength_speed_factor"] * v["worm_bending_factor"],
        "wheel_strength_torque": strength_life * bending * v["wheel_strength_speed_factor"] * v["wheel_bending_factor"],
    }
    least = min(limits.values())
    wheel_speed = speed * starts / teeth
    out = dict(limits)
    out.update(
        allowable_wheel_torque=least,
        allowable_power=least * wheel_speed * math.pi / 30e3,
        momentary_torque=min(
            0.00382 * v["wheel_surface_factor"] * zone * wheel**1.8 * m,
            0.004 * v["wheel_bending_factor"] * root * wheel * m * math.cos(lead),
        ),
        rubbing_speed=rubbing,
        wheel_speed=wheel_speed,
        root_length=root,
        wear_life_factor=wear_life,
        strength_life_factor=strength_life,
        lead_angle=math.degrees(lead),
    )
    if v["friction"] is not None:
        out["efficiency"] = 100.0 * math.tan(lead) / math.tan(lead + math.atan(v["friction"]))
    if v["wheel_torque"] is not None:
        out["safety"] = least / v["wheel_torque"]
        if out["safety"] < 1.0:
            ctx.warn("overloaded", f"The wheel torque is above the allowable one of {least:.4g} N·m.")
    if rubbing > 12.5:
        ctx.warn(
            "rubbing_speed",
            f"The rubbing speed of {rubbing:.3g} m/s is above 12.5 m/s, the limit for splash lubrication.",
        )
    return out


def _factor(name: str, text: str, symbol: str) -> Param:
    return positive(name, text, None, symbol)


register(
    Calculation(
        id=CALC_ID,
        name="Worm gear wear and strength rating (IS 7443)",
        version="1.0.0",
        summary="Wheel torque and power that a worm gear pair can carry by wear and by tooth strength for a given running time, with the "
        "rubbing speed, by IS 7443, which follows BS 721.",
        keywords=(
            "worm gear rating",
            "worm gear strength",
            "worm wheel wear",
            "BS 721",
            "IS 7443",
            "worm gear load capacity",
            "蜗轮强度",
            "蜗杆传动强度计算",
            "蜗轮齿面接触强度",
            "蜗轮齿根弯曲强度",
            "蜗轮磨损",
        ),
        inputs=(
            positive("module", "Axial module of the worm.", "mm", "m"),
            positive("starts", "Number of worm threads.", None, "z_1"),
            positive("wheel_teeth", "Number of wheel teeth.", None, "z_2"),
            positive("diameter_quotient", "Worm diameter over module.", None, "q"),
            positive("worm_speed", "Speed of the worm.", "rpm", "n_1"),
            optional("face_width", "Effective face width of the wheel. Left out, 2·m·√(q + 1).", "mm", "b"),
            _factor("zone_factor", "Zone factor for q and z_1 at the full face width, table 2 of the standard.", "Y_z"),
            _factor(
                "worm_wear_speed_factor",
                "Speed factor for wear of the worm, at rubbing speed and worm speed, figure 1.",
                "X_c1",
            ),
            _factor(
                "wheel_wear_speed_factor",
                "Speed factor for wear of the wheel, at rubbing speed and wheel speed, figure 1.",
                "X_c2",
            ),
            _factor("worm_strength_speed_factor", "Speed factor for strength at the worm speed, figure 2.", "X_b1"),
            _factor("wheel_strength_speed_factor", "Speed factor for strength at the wheel speed, figure 2.", "X_b2"),
            _factor(
                "worm_surface_factor",
                "Surface stress factor of the worm material on that of the wheel, table 1.",
                "S_c1",
            ),
            _factor(
                "wheel_surface_factor",
                "Surface stress factor of the wheel material on that of the worm, table 1.",
                "S_c2",
            ),
            _factor("worm_bending_factor", "Bending stress factor of the worm material, table 1.", "S_b1"),
            _factor("wheel_bending_factor", "Bending stress factor of the wheel material, table 1.", "S_b2"),
            positive(
                "running_hours",
                "Wanted running time at this load.",
                "h",
                "t",
                required=False,
                default=NORMAL_HOURS,
                default_reason="normal rating of the standard",
            ),
            optional("wheel_torque", "Torque on the wheel, with the service factor.", "N*m", "T_2"),
            optional("friction", "Friction coefficient at the rubbing speed, figure 4, for the efficiency.", None, "μ"),
        ),
        outputs=(
            Output("allowable_wheel_torque", "Smallest of the four torques below.", "N*m", "T_zul"),
            Output("allowable_power", "Power on the wheel at this torque.", "kW", "P_2"),
            Output("safety", "Allowable over given wheel torque.", "1", "S"),
            Output("worm_wear_torque", "Wheel torque by wear of the worm.", "N*m", "T_c1"),
            Output("wheel_wear_torque", "Wheel torque by wear of the wheel.", "N*m", "T_c2"),
            Output("worm_strength_torque", "Wheel torque by strength of the worm thread.", "N*m", "T_b1"),
            Output("wheel_strength_torque", "Wheel torque by strength of the wheel teeth.", "N*m", "T_b2"),
            Output("momentary_torque", "Wheel torque allowed for a few seconds now and then.", "N*m", "T_m"),
            Output("efficiency", "Efficiency of the mesh with the worm driving.", "percent", "η"),
            Output("rubbing_speed", "Speed at which the flanks rub.", "m/s", "v_s"),
            Output("wheel_speed", "Speed of the wheel.", "rpm", "n_2"),
            Output("root_length", "Length of the root of the wheel teeth.", "mm", "l_r"),
            Output("lead_angle", "Lead angle of the worm.", "deg", "γ"),
            Output("wear_life_factor", "Factor of the running time for wear.", "1", "k_c"),
            Output("strength_life_factor", "Factor of the running time for strength.", "1", "k_b"),
        ),
        formulas=(
            "tan γ = z_1/q, d_1 = q·m, d_2 = z_2·m, n_2 = n_1·z_1/z_2",
            "v_s = π·d_1·n_1/(60000·cos γ)",
            "k_c = [27000/(1000 + t)]^(1/3), k_b = [26200/(200 + t)]^(1/7), t in h",
            "Y = Y_z·b/(2·m·√(q + 1))",
            "T_c1 = 0.00191·k_c·X_c1·S_c1·Y·d_2^1.8·m, T_c2 alike with X_c2·S_c2",
            "l_r = (d_a1 + 2·c)·arcsin[b/(d_a1 + 2·c)], d_a1 = m·(q + 2), c = 0.2·m·cos γ",
            "T_b1 = 0.0018·k_b·X_b1·S_b1·m·l_r·d_2·cos γ, T_b2 alike with X_b2·S_b2",
            "T_zul = min(T_c1, T_c2, T_b1, T_b2), P_2 = T_zul·π·n_2/30000, S = T_zul/T_2",
            "T_m = min(0.00382·S_c2·Y·d_2^1.8·m, 0.004·S_b2·l_r·d_2·m·cos γ)",
            "η = tan γ/tan(γ + arctan μ)",
        ),
        assumptions=(
            "Involute worm, accurate and stiff: the worm bends less than 0.3 % of its diameter.",
            "Good lubrication; steady load at constant speed.",
        ),
        limitations=(
            "Continuous running is often limited by the oil temperature (95 °C in the standard); see mechanical/M-4605.",
            "Shock loads need a service factor on the wheel torque.",
            "ISO/TS 14521 and DIN 3996 use other methods and are not covered.",
        ),
        sources=(IS_7443,),
        related=("mechanical/M-4601", "mechanical/M-4602", "mechanical/M-4604", "mechanical/M-4605"),
        formula=_formula,
    )
)
