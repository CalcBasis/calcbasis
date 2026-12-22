"""mechanical/M-2402 — interference that a press fit needs, and the largest one it stands."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._press_fit import GEOMETRY, LAME, MATERIAL, friction, joint_pressure, ratios
from ._strength import optional

CALC_ID = "mechanical/M-2402"
NEEDED = Source(
    title="Pressure and interference of a joint that must not slip",
    license_status="own_derivation",
    note="The friction μ·p·π·d·l has to reach S times the resultant of 2·T/d and the axial force. The upper limit of the pressure is "
    "that at which von Mises' stress at the hub bore or inside the shaft reaches the yield strength divided by the safety.",
)
PERSSON = Source(
    title="Persson, B. N. J.: Influence of Surface Roughness on Press Fits",
    publisher="Tribology Letters 71 (2023) 19, Springer (open access)",
    license_status="method_cited",
    section="equation 1 and footnote 6",
    url="https://link.springer.com/content/pdf/10.1007/s11249-022-01688-y.pdf",
    note="Quotes the rule of DIN 7190 for the flattened peaks: a loss of 0.8·R_z in the edition of 2001, 0.4·R_z in that of 2017. The "
    "standard itself was not read.",
)


def _formula(v, ctx):
    big, small = ratios(CALC_ID, v)
    d, length = v["joint_diameter"], v["joint_length"]
    load = math.hypot(2e3 * v["torque"] / d, 1e3 * v["axial_load"])
    if load <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: neither a torque nor an axial load is given.",
            hint="Give torque, axial_load or both; without a load any interference holds.",
        )
    needed = v["slip_safety"] * load / (v["friction_coefficient"] * math.pi * d * length)
    per_pressure = 1.0 / joint_pressure(v, big, small, 1.0)  # µm per MPa
    loss = v["flattening_factor"] * (v["shaft_roughness"] + v["hub_roughness"]) + v["extra_loss"]
    least = needed * per_pressure
    out = {
        "required_pressure": needed,
        "effective_interference": least,
        "flattening_loss": loss,
        "min_interference": least + loss,
        "friction_force": v["slip_safety"] * load / 1e3,
    }
    limits = {}
    if v["hub_yield_strength"] is not None:
        limits["hub"] = v["hub_yield_strength"] * (1.0 - big**2) / math.sqrt(3.0 + big**4)
    if v["shaft_yield_strength"] is not None:
        limits["shaft"] = v["shaft_yield_strength"] * (1.0 if small == 0.0 else (1.0 - small**2) / 2.0)
    if limits:
        part = min(limits, key=limits.get)
        top = limits[part] / v["yield_safety"]
        out["allowable_pressure"] = top
        out["max_interference"] = top * per_pressure + loss
        out["interference_range"] = out["max_interference"] - out["min_interference"]
        if out["interference_range"] < 0.0:
            ctx.warn(
                "no_elastic_fit",
                f"The {part} yields before the joint holds the load. Make the joint longer or larger, raise the friction or choose a "
                "stronger material.",
            )
    if v["hole_tolerance"] is not None:
        out["shaft_lower_deviation"] = out["min_interference"] + v["hole_tolerance"]
        if limits:
            out["shaft_upper_deviation"] = out["max_interference"]
            out["shaft_tolerance"] = out["max_interference"] - out["shaft_lower_deviation"]
            if out["interference_range"] >= 0.0 and out["shaft_tolerance"] <= 0.0:
                ctx.warn("hole_tolerance_too_wide", "The hole tolerance uses up the whole range; choose a finer hole.")
    return out


def _roughness(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="um", symbol=symbol, default=0.0, default_reason="smooth surface", hard_min=0.0)


def _load(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, default=0.0, default_reason="no such load", hard_min=0.0)


def _safety(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, symbol=symbol, default=1.0, default_reason="no margin", hard_min=1.0)


register(
    Calculation(
        id=CALC_ID,
        name="Required interference of a press fit",
        version="1.0.0",
        summary="Smallest interference with which a cylindrical press fit carries a torque and an axial load, with the flattening of the "
        "surface peaks, the largest interference before hub or shaft yields, and the shaft deviations for a basic hole.",
        keywords=(
            "required interference",
            "minimum interference",
            "press fit selection",
            "interference fit design",
            "surface flattening",
            "DIN 7190",
            "GB/T 5371",
            "所需过盈量",
            "最小过盈量",
            "过盈配合选择",
            "压平量",
            "过盈配合设计",
        ),
        inputs=(
            *GEOMETRY,
            _load("torque", "Torque to be carried.", "N*m", "T"),
            _load("axial_load", "Axial force to be carried at the same time.", "kN", "F_a"),
            friction("friction_coefficient", "Friction coefficient of the joint against slipping.", "μ", required=True),
            _safety("slip_safety", "Wanted safety against slipping.", "S_r"),
            _roughness("shaft_roughness", "Roughness Rz of the shaft.", "Rz_s"),
            _roughness("hub_roughness", "Roughness Rz of the hub bore.", "Rz_h"),
            Param(
                "flattening_factor",
                "Share of the two roughness values that is lost when the peaks are flattened.",
                symbol="k_G",
                default=0.8,
                default_reason="rule of the 2001 edition of DIN 7190, on the safe side; the 2017 edition takes half of it",
                hard_min=0.0,
                hard_max=2.0,
                range_reason="more than the whole roughness of both surfaces cannot be lost",
            ),
            Param(
                "extra_loss",
                "Interference lost in service by heat or centrifugal force.",
                unit="um",
                symbol="ΔU",
                default=0.0,
                default_reason="same temperature, slow shaft",
                hard_min=0.0,
            ),
            optional("hub_yield_strength", "Yield strength of the hub.", "MPa", "R_eh"),
            optional("shaft_yield_strength", "Yield strength of the shaft.", "MPa", "R_es"),
            _safety("yield_safety", "Wanted safety against yielding.", "S_F"),
            positive(
                "hole_tolerance",
                "Tolerance of a basic hole (H), whose lower deviation is zero.",
                "um",
                "T_h",
                required=False,
            ),
            *MATERIAL,
        ),
        outputs=(
            Output("min_interference", "Smallest interference to be measured before joining.", "um", "U_min"),
            Output("max_interference", "Largest interference in the elastic range.", "um", "U_max"),
            Output("interference_range", "Room between the two.", "um", "ΔU_z"),
            Output("shaft_lower_deviation", "Lower deviation of the shaft for a basic hole.", "um", "ei"),
            Output("shaft_upper_deviation", "Upper deviation of the shaft for a basic hole.", "um", "es"),
            Output("shaft_tolerance", "Largest tolerance of the shaft.", "um", "T_s"),
            Output("required_pressure", "Joint pressure that holds the load.", "MPa", "p_min"),
            Output("allowable_pressure", "Largest joint pressure in the elastic range.", "MPa", "p_max"),
            Output("effective_interference", "Interference that makes this pressure.", "um", "Z_min"),
            Output("flattening_loss", "Interference that is lost.", "um", "G"),
            Output("friction_force", "Friction force the joint needs, with the safety.", "kN", "F_R"),
        ),
        formulas=(
            "F_R = S_r·√((2·T/d)² + F_a²), p_min = F_R/(μ·π·d·l)",
            "Q = d/D, q = d_i/d",
            "Z_min = p_min·d·[((1 + Q²)/(1 − Q²) + ν_h)/E_h + ((1 + q²)/(1 − q²) − ν_s)/E_s]",
            "G = k_G·(Rz_s + Rz_h) + ΔU, U_min = Z_min + G",
            "hub: p_max = (R_eh/S_F)·(1 − Q²)/√(3 + Q⁴)",
            "solid shaft: p_max = R_es/S_F; hollow shaft: p_max = (R_es/S_F)·(1 − q²)/2",
            "U_max = Z_min·p_max/p_min + G, ΔU_z = U_max − U_min",
            "ei = U_min + T_h, es = U_max, T_s = es − ei",
        ),
        assumptions=(
            "Elastic parts of the same length, plane stress, uniform pressure.",
            "The lost interference is counted for the largest interference too, as in the usual rules; a joint made by cooling or heating "
            "loses less.",
        ),
        limitations=(
            "The friction coefficient decides the result; it depends on the materials, on oil and on pressing or shrinking.",
            "The edges of the hub press harder than this; under changing torque or bending look at the fretting there.",
            "DIN 7190-1 and GB/T 5371 were not read; compare with them where the fit has to follow a standard.",
        ),
        sources=(LAME, NEEDED, PERSSON),
        related=("mechanical/M-2401", "mechanical/M-1003", "mechanical/M-2404", "mechanical/M-2405"),
        formula=_formula,
    )
)
