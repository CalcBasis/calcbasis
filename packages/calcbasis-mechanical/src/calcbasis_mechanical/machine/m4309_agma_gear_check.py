"""mechanical/M-4309 — spur gear pair by the textbook version of the AGMA method."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._agma import (
    ENCLOSURE,
    GRADE,
    NOTES,
    QUALITY,
    RELIABILITY,
    SHIGLEY,
    TEMPERATURE,
    alignment,
    check_width,
    dynamic,
    hardness_ratio_factor,
    proportion,
    reliability_factor,
    steel_strength,
)
from ._drive import positive, whole
from .m4308_agma_allowable_stress import life_factors

CALC_ID = "mechanical/M-4309"


def _formula(v, ctx):
    zp, zg = whole(CALC_ID, v["pinion_teeth"], "pinion_teeth", 5), whole(CALC_ID, v["gear_teeth"], "gear_teeth", 5)
    if zg < zp:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the gear has {zg} teeth, fewer than the pinion with {zp}.",
            hint="Name the smaller wheel the pinion; give pinion_speed for it.",
        )
    width, diameter, ratio = v["face_width"], v["module"] * zp, zg / zp
    speed = math.pi * diameter * v["pinion_speed"] / 60000.0
    force = 1000.0 * v["power"] / speed
    kv, limit = dynamic(v["quality_number"], speed)[2:]
    if speed > limit * (1.0 + 1e-12):
        ctx.warn(
            "above_speed_limit",
            f"The quality is good for {limit:.4g} m/s; the teeth run at {speed:.4g} m/s. Choose a better quality.",
        )
    km = v["load_distribution_factor"]
    if km is None:
        check_width(CALC_ID, width, diameter)
        km = 1.0 + proportion(width, diameter) + alignment(v["enclosure"], width)
    angle = math.radians(v["pressure_angle"])
    shape = math.cos(angle) * math.sin(angle) / 2.0 * ratio / (ratio + 1.0)
    load = force * v["overload_factor"] * kv * v["size_factor"] * km
    contact = v["elastic_coefficient"] * math.sqrt(load / (diameter * width * shape))
    lower = v["temperature_factor"] * reliability_factor(v["reliability"])
    out = {
        "tangential_force": force / 1e3,
        "pitch_line_velocity": speed,
        "dynamic_factor": kv,
        "distribution_factor": km,
        "geometry_factor": shape,
        "contact_stress": contact,
    }
    safe = []
    for name, cycles in (("pinion", v["pinion_cycles"]), ("gear", v["pinion_cycles"] / ratio)):
        if cycles < 1e4 * (1.0 - 1e-12):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the {name} sees only {cycles:.4g} load cycles; the curves are used from 10 000 on.",
                hint="Give more pinion_cycles, or check the gears for static strength.",
            )
        hardness = v[f"{name}_hardness"]
        strong = steel_strength(CALC_ID, hardness, v["steel_grade"])
        y, z = life_factors("through_hardened", hardness, cycles)
        work = hardness_ratio_factor(v["pinion_hardness"], hardness, ratio) if name == "gear" else 1.0
        bending = load * v[f"{name}_rim_factor"] / (width * v["module"] * v[f"{name}_bending_factor"])
        against_break = strong[0] * y / (lower * bending)
        against_pits = strong[1] * z * work / (lower * contact)
        out |= {
            f"{name}_bending_stress": bending,
            f"{name}_bending_safety": against_break,
            f"{name}_contact_safety": against_pits,
        }
        safe += [against_break, against_pits**2]
    out["load_reserve"] = min(safe)
    out["allowable_power"] = min(safe) * v["power"]
    if min(safe) < 1.0:
        what = ("the pinion teeth break", "the pinion pits", "the gear teeth break", "the gear pits")[
            safe.index(min(safe))
        ]
        ctx.warn(
            "overloaded", f"The gears carry only {min(safe):.3g} times this load before {what} within the wanted life."
        )
    return out


def _factor(name: str, text: str, symbol: str, value: float, why: str) -> Param:
    return positive(name, text, None, symbol, required=False, default=value, default_reason=why)


register(
    Calculation(
        id=CALC_ID,
        name="AGMA spur gear check (textbook method)",
        version="1.0.0",
        summary="Bending and contact stress of a pair of external spur gears of through-hardened steel and the safety factors of both gears, "
        "by the textbook version of the AGMA method.",
        keywords=(
            "AGMA gear design",
            "spur gear strength AGMA",
            "Shigley gear example",
            "bending and wear of gears",
            "gear safety factor",
            "gear power rating",
            "AGMA 齿轮校核",
            "直齿轮强度 AGMA",
            "齿轮弯曲和接触强度",
            "齿轮安全系数",
            "Shigley 齿轮",
        ),
        inputs=(
            positive("power", "Power that the pair passes on.", "kW", "P"),
            positive("pinion_speed", "Speed of the pinion.", "rpm", "n_P"),
            positive("pinion_teeth", "Number of teeth of the pinion.", None, "z_P"),
            positive("gear_teeth", "Number of teeth of the gear.", None, "z_G"),
            positive("module", "Module.", "mm", "m"),
            positive("face_width", "Net face width of the narrower gear.", "mm", "F"),
            Param(
                "pressure_angle",
                "Pressure angle.",
                unit="deg",
                symbol="φ",
                default=20.0,
                default_reason="standard tooth form",
                hard_min=14.0,
                hard_max=30.0,
            ),
            QUALITY,
            positive(
                "pinion_bending_factor",
                "Geometry factor for bending of the pinion, from the chart (often 0.2 to 0.4).",
                None,
                "J_P",
            ),
            positive(
                "gear_bending_factor",
                "Geometry factor for bending of the gear, from the chart (often 0.3 to 0.5).",
                None,
                "J_G",
            ),
            positive("pinion_hardness", "Brinell hardness of the pinion, 160 to 400 HB.", None, "HB_P"),
            positive("gear_hardness", "Brinell hardness of the gear, 160 to 400 HB.", None, "HB_G"),
            GRADE,
            positive("pinion_cycles", "Number of turns of the pinion in the wanted life.", None, "N"),
            RELIABILITY,
            _factor(
                "overload_factor",
                "Overload factor for shocks from the motor and the machine.",
                "K_o",
                1.0,
                "uniform load",
            ),
            ENCLOSURE,
            positive(
                "load_distribution_factor",
                "Load distribution factor, if known. Left out, it is calculated for uncrowned teeth near the middle between the bearings.",
                None,
                "K_mg",
                required=False,
            ),
            _factor("size_factor", "Size factor.", "K_s", 1.0, "usual size of teeth"),
            _factor("pinion_rim_factor", "Rim thickness factor of the pinion.", "K_BP", 1.0, "thick rim"),
            _factor("gear_rim_factor", "Rim thickness factor of the gear.", "K_BG", 1.0, "thick rim"),
            TEMPERATURE,
            _factor(
                "elastic_coefficient",
                "Elastic coefficient of the pair in √MPa.",
                "C_p",
                191.0,
                "steel on steel, table 14-8",
            ),
        ),
        outputs=(
            Output("load_reserve", "Smallest factor by which the load may grow.", "1", "S"),
            Output("allowable_power", "Power at which the first gear reaches its limit.", "kW", "P_all"),
            Output("pinion_bending_safety", "Safety of the pinion against bending.", "1", "S_FP"),
            Output("gear_bending_safety", "Safety of the gear against bending.", "1", "S_FG"),
            Output("pinion_contact_safety", "Safety of the pinion against pitting, on the stress.", "1", "S_HP"),
            Output("gear_contact_safety", "Safety of the gear against pitting, on the stress.", "1", "S_HG"),
            Output("pinion_bending_stress", "Bending stress of the pinion.", "MPa", "σ_P"),
            Output("gear_bending_stress", "Bending stress of the gear.", "MPa", "σ_G"),
            Output("contact_stress", "Contact stress of both gears.", "MPa", "σ_c"),
            Output("tangential_force", "Tangential force at the pitch circle.", "kN", "W_t"),
            Output("pitch_line_velocity", "Pitch line speed.", "m/s", "V"),
            Output("dynamic_factor", "Dynamic factor.", "1", "K_v", intermediate=True),
            Output("distribution_factor", "Load distribution factor.", "1", "K_m", intermediate=True),
            Output("geometry_factor", "Geometry factor for pitting.", "1", "I", intermediate=True),
        ),
        formulas=(
            "d_P = m·z_P, m_G = z_G/z_P, V = π·d_P·n_P/60000, W_t = P/V",
            "K_v = [(A + √(196.85·V))/A]^B, B = 0.25·(12 − Q_v)^(2/3), A = 50 + 56·(1 − B)",
            "K_m = 1 + C_pf + C_ma (see M-4306)",
            "I = cos φ·sin φ/2·m_G/(m_G + 1)",
            "W = W_t·K_o·K_v·K_s·K_m",
            "σ = W·K_B/(F·m·J), σ_c = C_p·√[W/(d_P·F·I)]",
            "S_F = S_t·Y_N/(K_T·K_R·σ), S_H = S_c·Z_N·C_H/(K_T·K_R·σ_c) (see M-4308)",
            "S = min(S_FP, S_FG, S_HP², S_HG²), P_all = S·P",
        ),
        assumptions=(
            "External spur gears without profile shift; the gear turns N/m_G times.",
            "The contact stress grows with the root of the load, so S_H² is compared with S_F.",
        ),
        limitations=(
            "The geometry factors J come from the charts of AGMA 908 or a textbook and must be given.",
            "This is a check for study and first design. The rating by ANSI/AGMA 2001-D04 has more rules, and that standard was not read.",
            "Scuffing, wear at low speed and the heat of the gear box are not covered.",
        ),
        sources=(SHIGLEY, NOTES),
        related=("mechanical/M-4202", "mechanical/M-4203", "mechanical/M-4308", "mechanical/M-4306"),
        formula=_formula,
    )
)
