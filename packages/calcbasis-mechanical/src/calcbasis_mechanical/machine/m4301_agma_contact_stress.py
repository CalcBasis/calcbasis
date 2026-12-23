"""mechanical/M-4301 — AGMA contact stress of spur and helical gears and its safety against pitting (textbook method)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._agma import SHIGLEY
from ._agma_pair import FORCE, GEOMETRY, LOAD, POWER, SPEED, basic_outputs, factor, pair, warn_overlap
from ._strength import optional

CALC_ID = "mechanical/M-4301"


def load_sharing(zp: float, zg: float, helix: float, across: float, normal: float, addendum: float) -> float:
    """m_N of external helical gears; all lengths in normal modules."""
    rp, rg = zp / 2.0 / math.cos(helix), zg / 2.0 / math.cos(helix)
    whole_line = (rp + rg) * math.sin(across)
    reach = (min(math.sqrt((r + addendum) ** 2 - (r * math.cos(across)) ** 2), whole_line) for r in (rp, rg))
    return math.pi * math.cos(normal) / (0.95 * (sum(reach) - whole_line))


def _formula(v, ctx):
    p = pair(CALC_ID, v)
    normal = math.radians(v["normal_pressure_angle"])
    across = math.atan(math.tan(normal) / math.cos(p.helix))
    out = basic_outputs(p, v["power"] is not None)
    shape = v["geometry_factor"]
    if shape is None:
        share = (
            load_sharing(v["pinion_teeth"], v["gear_teeth"], p.helix, across, normal, v["addendum_coefficient"])
            if p.helix > 0.0
            else 1.0
        )
        shape = math.cos(across) * math.sin(across) / (2.0 * share) * p.ratio / (p.ratio + 1.0)
        out["load_sharing"] = share
        warn_overlap(ctx, p)
    load = p.force * v["overload_factor"] * v["dynamic_factor"] * v["size_factor"] * v["distribution_factor"]
    stress = v["elastic_coefficient"] * math.sqrt(load * v["surface_factor"] / (p.pinion * v["face_width"] * shape))
    out |= {"contact_stress": stress, "geometry_factor_used": shape}
    safeties = []
    for name in ("pinion", "gear"):
        if v[f"{name}_allowable"] is not None:
            out[f"{name}_safety"] = v[f"{name}_allowable"] / stress
            safeties.append(out[f"{name}_safety"])
    if safeties:
        reserve = min(safeties) ** 2
        out["load_reserve"] = reserve
        out["allowable_force"] = reserve * p.force / 1e3
        if v["power"] is not None:
            out["allowable_power"] = reserve * v["power"]
        if reserve < 1.0 - 1e-12:
            ctx.warn(
                "pitting",
                "The contact stress is above the allowable stress. Use wider or larger gears or harder steel.",
            )
    if v["face_width"] > 2.0 * p.pinion * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the face width {v['face_width']:g} mm is above twice the pinion diameter {p.pinion:.4g} mm.",
            hint="The load would sit at one end of the teeth. Choose a smaller face_width.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="AGMA contact stress of spur and helical gears",
        version="1.0.0",
        summary="Contact stress of a pair of external spur or helical gears from the load factors of the AGMA method, with the geometry "
        "factor for pitting, the safety of both gears and the power they can pass on, by the textbook version of the method.",
        keywords=(
            "AGMA contact stress",
            "pitting resistance",
            "helical gear contact stress",
            "AGMA 2001 contact",
            "gear wear stress",
            "contact stress number",
            "helical gear AGMA example",
            "AGMA 接触应力",
            "斜齿轮接触应力 AGMA",
            "齿面接触强度 AGMA",
            "点蚀安全系数",
            "齿轮齿面应力",
        ),
        inputs=(
            POWER,
            SPEED,
            FORCE,
            *GEOMETRY,
            Param(
                "normal_pressure_angle",
                "Pressure angle in the normal section.",
                unit="deg",
                symbol="φ_n",
                default=20.0,
                default_reason="standard tooth form",
                hard_min=14.0,
                hard_max=30.0,
            ),
            Param(
                "addendum_coefficient",
                "Addendum in normal modules.",
                symbol="a*",
                default=1.0,
                default_reason="standard full depth teeth",
                hard_min=0.5,
                hard_max=1.5,
            ),
            *LOAD,
            factor(
                "surface_factor", "Surface condition factor.", "C_f", 1.0, "good surface; no other value is published"
            ),
            Param(
                "elastic_coefficient",
                "Elastic coefficient of the pair in √MPa.",
                symbol="C_p",
                default=191.0,
                default_reason="steel on steel, table 14-8",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            optional(
                "geometry_factor", "Geometry factor for pitting, if known. Left out, it is calculated.", None, "I_in"
            ),
            optional(
                "pinion_allowable",
                "Allowable contact stress of the pinion with life and reliability, from mechanical/M-4308.",
                "MPa",
                "σ_aP",
            ),
            optional("gear_allowable", "Allowable contact stress of the gear, the same way.", "MPa", "σ_aG"),
        ),
        outputs=(
            Output("contact_stress", "Contact stress of both gears.", "MPa", "σ_c"),
            Output("pinion_safety", "Safety of the pinion on the stress.", "1", "S_HP"),
            Output("gear_safety", "Safety of the gear on the stress.", "1", "S_HG"),
            Output("load_reserve", "Factor by which the load may grow.", "1", "S"),
            Output("allowable_force", "Tangential force at the limit.", "kN", "W_all"),
            Output("allowable_power", "Power at the limit.", "kW", "P_all"),
            Output("geometry_factor_used", "Geometry factor for pitting.", "1", "I"),
            Output("force", "Tangential force from the power.", "kN", "W"),
            Output("pinion_diameter", "Pitch diameter of the pinion.", "mm", "d_P"),
            Output("pitch_line_velocity", "Pitch line speed.", "m/s", "V"),
            Output("load_sharing", "Load sharing ratio.", "1", "m_N", intermediate=True),
            Output("axial_overlap", "Face width over axial pitch.", "1", "m_F", intermediate=True),
        ),
        formulas=(
            "d_P = m_n·z_P/cos ψ, V = π·d_P·n_P/60000, W_t = P/V",
            "σ_c = C_p·√[W_t·K_o·K_v·K_s·K_m·C_f/(d_P·F·I)]",
            "I = cos φ_t·sin φ_t/(2·m_N)·m_G/(m_G + 1), tan φ_t = tan φ_n/cos ψ, m_G = z_G/z_P",
            "spur: m_N = 1; helical: m_N = π·m_n·cos φ_n/(0.95·Z)",
            "Z = √[(r_P + a)² − r_bP²] + √[(r_G + a)² − r_bG²] − (r_P + r_G)·sin φ_t",
            "m_F = F·sin ψ/(π·m_n)",
            "S_H = σ_a/σ_c, S = min(S_HP², S_HG²), W_all = S·W_t, P_all = S·P",
        ),
        assumptions=(
            "External gears without profile shift, both of the same steel or with the elastic coefficient given.",
            "The contact stress grows with the root of the load.",
            "Each root in the length Z counts at most (r_P + r_G)·sin φ_t, as the source asks.",
        ),
        limitations=(
            "The textbook version of the method. ANSI/AGMA 2001-D04 has more rules, and that standard was not read.",
            "Give the pinion's allowable stress for its own number of cycles; the gear turns fewer times.",
            "Bending of the teeth is checked with mechanical/M-4302.",
        ),
        sources=(SHIGLEY,),
        related=("mechanical/M-4302", "mechanical/M-4303", "mechanical/M-4308", "mechanical/M-4309"),
        formula=_formula,
    )
)
