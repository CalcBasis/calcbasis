"""mechanical/M-4302 — AGMA bending stress of spur and helical gears and its safety (textbook method)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._agma import SHIGLEY
from ._agma_pair import FORCE, GEOMETRY, LOAD, POWER, SPEED, basic_outputs, factor, pair
from ._strength import optional

CALC_ID = "mechanical/M-4302"


def _formula(v, ctx):
    p = pair(CALC_ID, v)
    out = basic_outputs(p, v["power"] is not None)
    if v["face_width"] > 2.0 * p.pinion * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the face width {v['face_width']:g} mm is above twice the pinion diameter {p.pinion:.4g} mm.",
            hint="The load would sit at one end of the teeth. Choose a smaller face_width.",
        )
    load = p.force * v["overload_factor"] * v["dynamic_factor"] * v["size_factor"] * v["distribution_factor"]
    safeties = {}
    for name in ("pinion", "gear"):
        shape = v[f"{name}_bending_factor"] * v[f"{name}_mate_factor"]
        if shape > 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the geometry factor {shape:.3g} of the {name} is above 1.",
                hint="Geometry factors for bending lie between about 0.2 and 0.7.",
            )
        stress = load * v[f"{name}_rim_factor"] / (v["face_width"] * p.module * shape)
        out[f"{name}_stress"] = stress
        out[f"{name}_geometry_used"] = shape
        if v[f"{name}_allowable"] is not None:
            safeties[name] = out[f"{name}_safety"] = v[f"{name}_allowable"] / stress
    if safeties:
        weak = min(safeties, key=safeties.get)
        reserve = safeties[weak]
        out["allowable_force"] = reserve * p.force / 1e3
        if v["power"] is not None:
            out["allowable_power"] = reserve * v["power"]
        if reserve < 1.0 - 1e-12:
            ctx.warn(
                "overloaded", f"The {weak} is overloaded in bending. Use a larger module or a wider or stronger gear."
            )
    return out


def _bend(name: str, mark: str):
    return (
        factor(
            f"{name}_bending_factor",
            f"Geometry factor for bending of the {name}, from the chart: J for spur gears, J' for helical gears.",
            f"J_{mark}",
        ),
        factor(
            f"{name}_mate_factor",
            f"Helical gears: multiplier for the teeth of the mating wheel, from the second chart (0.9 to 1.05), for the {name}.",
            f"c_{mark}",
            1.0,
            "spur gears, or a mating wheel with 75 teeth",
        ),
        factor(
            f"{name}_rim_factor",
            f"Rim thickness factor of the {name}, mechanical/M-4307.",
            f"K_B{mark}",
            1.0,
            "thick rim",
        ),
        optional(
            f"{name}_allowable",
            f"Allowable bending stress of the {name} with life and reliability, from mechanical/M-4308.",
            "MPa",
            f"σ_a{mark}",
        ),
    )


register(
    Calculation(
        id=CALC_ID,
        name="AGMA bending stress of spur and helical gears",
        version="1.0.0",
        summary="Bending stress in the tooth root of a pair of external spur or helical gears from the load factors of the AGMA "
        "method, the safety of both gears and the power they can pass on, by the textbook version of the method.",
        keywords=(
            "AGMA bending stress",
            "helical gear bending stress",
            "tooth root stress AGMA",
            "AGMA 2001 bending",
            "geometry factor J",
            "gear tooth bending safety",
            "bending stress number",
            "AGMA 弯曲应力",
            "斜齿轮弯曲应力 AGMA",
            "齿根弯曲强度 AGMA",
            "弯曲安全系数",
            "齿根应力",
        ),
        inputs=(POWER, SPEED, FORCE, *GEOMETRY, *LOAD, *_bend("pinion", "P"), *_bend("gear", "G")),
        outputs=(
            Output("pinion_stress", "Bending stress of the pinion.", "MPa", "σ_P"),
            Output("gear_stress", "Bending stress of the gear.", "MPa", "σ_G"),
            Output("pinion_safety", "Safety of the pinion.", "1", "S_FP"),
            Output("gear_safety", "Safety of the gear.", "1", "S_FG"),
            Output("allowable_force", "Tangential force at the first limit.", "kN", "W_all"),
            Output("allowable_power", "Power at the first limit.", "kW", "P_all"),
            Output("force", "Tangential force from the power.", "kN", "W"),
            Output("pinion_diameter", "Pitch diameter of the pinion.", "mm", "d_P"),
            Output("pitch_line_velocity", "Pitch line speed.", "m/s", "V"),
            Output(
                "pinion_geometry_used",
                "Geometry factor of the pinion with its multiplier.",
                "1",
                "J_P'",
                intermediate=True,
            ),
            Output(
                "gear_geometry_used", "Geometry factor of the gear with its multiplier.", "1", "J_G'", intermediate=True
            ),
            Output("axial_overlap", "Face width over axial pitch.", "1", "m_F", intermediate=True),
        ),
        formulas=(
            "m_t = m_n/cos ψ, d_P = m_t·z_P, V = π·d_P·n_P/60000, W_t = P/V",
            "W* = W_t·K_o·K_v·K_s·K_m",
            "σ_P = W*·K_BP/(F·m_t·J_P·c_P), σ_G = W*·K_BG/(F·m_t·J_G·c_G)",
            "S_FP = σ_aP/σ_P, S_FG = σ_aG/σ_G",
            "W_all = min(S_FP, S_FG)·W_t, P_all = min(S_FP, S_FG)·P",
        ),
        assumptions=(
            "External gears; the size factor is taken the same for both.",
            "The allowable stresses already hold the factors for life, reliability and temperature.",
        ),
        limitations=(
            "The geometry factors J come from the charts of AGMA 908 or a textbook and must be given.",
            "The textbook version of the method. ANSI/AGMA 2001-D04 has more rules, and that standard was not read.",
            "Idler gears are bent both ways; use 70 % of the allowable stress for them.",
        ),
        sources=(SHIGLEY,),
        related=("mechanical/M-4301", "mechanical/M-4307", "mechanical/M-4308", "mechanical/M-4309"),
        formula=_formula,
    )
)
