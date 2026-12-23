"""mechanical/C-1407 — Shear of a slab without stirrups (Eurocode 2, ACI, IS 456, Hong Kong)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._codes import (
    SCOPE_CODES,
    aci318,
    check_range,
    code_param,
    en1992,
    hk_concrete,
    is456,
    slab_shear_strength,
    sp16,
    strength_param,
)
from ._gb import positive

CALC_ID = "mechanical/C-1407"
# largest shear stress of IS 456, Table 20, for M15 to M40, MPa
_IS_MOST = (2.5, 2.8, 3.1, 3.5, 3.7, 4.0)


def _formula(v, ctx):
    code, f = v["code"], v["concrete_strength"]
    check_range(code, f, None, CALC_ID)
    b, d, force = v["width"], v["effective_depth"], v["shear"] * 1e3
    height, steel = v["height"], v["steel_area"]
    if height is not None and height <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: height must be above effective_depth.",
            hint="The effective depth ends at the bars.",
        )
    result = {}
    applied = force / (b * d)
    most = None
    if code == "aci318_95":
        strength = slab_shear_strength(code, f, 0.0, d)[0]
        if d > 600.0:
            ctx.warn(
                "thick_slab",
                "ACI 318-95 has no factor for thick slabs. Newer editions lower the strength of thick slabs with little steel.",
            )
    else:
        if steel is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {code} also needs steel_area.",
                hint="Give the bending steel on the width that reaches past the section by its anchorage.",
            )
        ratio = 100.0 * steel / (b * d)
        result["steel_ratio"] = ratio
        strength, depth = slab_shear_strength(code, f, ratio, d, height)
        if code == "hk2013":
            most = min(0.8 * math.sqrt(f), 7.0)
        elif code == "is456":
            most = 0.5 * _IS_MOST[int((min(f, 40.0) - 15.0) / 5.0 + 1e-9)]
        result["depth_factor"] = depth
    capacity = strength * b * d / 1e3
    use = 100.0 * applied / strength
    result.update(capacity=capacity, utilization=use, shear_strength=strength, shear_stress=applied)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "shear_too_high",
            f"The slab carries {capacity:.4g} kN without stirrups. Make it thicker, or add stirrups or bending steel.",
        )
    if most is not None:
        result["stress_limit"] = most
        if applied > most * (1.0 + 1e-9):
            ctx.warn("section_too_small", f"The shear stress is above {most:.3g} MPa, the most with any stirrups.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear of a slab without stirrups (Eurocode 2, ACI, IS 456, Hong Kong)",
        version="1.0.0",
        summary="Shear that a slab or a footing carries in one direction without stirrups, from its depth, its concrete and its bending steel, to four codes.",
        keywords=(
            "one-way shear",
            "wide beam shear",
            "shear without stirrups",
            "VRd,c",
            "tau c Table 19",
            "concrete shear stress vc",
            "单向受剪",
            "无腹筋受剪",
            "欧标受剪",
            "美标受剪",
            "印度标准受剪",
            "香港守则受剪",
        ),
        inputs=(
            code_param(),
            positive("shear", "Design shear force on the width, with the load factors.", "kN", "V"),
            positive("width", "Width that carries the shear. Take 1000 mm for a strip.", "mm", "b"),
            positive("effective_depth", "Distance from the compression edge to the tension steel.", "mm", "d"),
            strength_param(),
            positive(
                "steel_area",
                "Bending steel on the width that is anchored past the section. ACI does not use it.",
                "mm**2",
                "A_sl",
                False,
            ),
            positive(
                "height", "Height of the slab. Only for IS 456, which gives thin slabs more strength.", "mm", "h", False
            ),
        ),
        outputs=(
            Output("capacity", "Shear that the slab carries without stirrups.", "kN", "V_c"),
            Output("utilization", "Shear over the capacity.", "percent", "η"),
            Output("shear_strength", "Design shear strength as a stress on width times effective depth.", "MPa", "v_c"),
            Output("shear_stress", "Shear stress from the load.", "MPa", "v"),
            Output("steel_ratio", "Bending steel over width times effective depth.", "percent", "ρ_l"),
            Output("depth_factor", "Factor for the depth of the slab.", "1", "k"),
            Output("stress_limit", "Largest shear stress with any stirrups (IS 456 and Hong Kong).", "MPa", "v_max"),
        ),
        formulas=(
            "V_c = v_c·b·d, v = V/(b·d), η = v/v_c",
            "EN 1992: v_c = 0.12·k·(ρ_l·f_ck)^(1/3) ≥ 0.035·k^1.5·√f_ck, k = 1 + √(200/d) ≤ 2, ρ_l ≤ 2 %",
            "ACI: v_c = 0.85·2·√f_ck in psi, √f_ck ≤ 100 psi",
            "Hong Kong: v_c = 0.79/1.25·ρ_l^(1/3)·k·(f_ck/25)^(1/3), k = (400/d)^(1/4) ≥ 0.67",
            "IS 456: v_c = k·0.85·√(0.8·f_ck)·(√(1 + 5·β) − 1)/(6·β), β = 0.8·f_ck/(6.89·ρ_l) ≥ 1",
            "IS 456: k = 1.6 − 0.002·h, between 1.0 and 1.3",
        ),
        assumptions=(
            "The load is spread over the slab, the support presses from below, and there is no axial force.",
            "The critical section lies at the distance d from the face of the column or wall.",
            "IS 456: the formula of SP 16, 4.1, on which Table 19 rests. It agrees with the table within 0.01 MPa.",
            "Hong Kong: ρ_l counts from 0.15 to 3 %, and f_ck from 25 to 80 MPa.",
        ),
        limitations=(
            SCOPE_CODES,
            "Punching around a column is another check.",
            "The higher strength of loads close to a support is not used.",
            "IS 456: concrete above M40 counts as M40.",
        ),
        sources=(
            en1992("6.2.2, expressions 6.2a, 6.2b and 6.3N", "Members without shear reinforcement."),
            aci318("9.3.2.3, 11.1.2 and 11.3.1.1", "Shear strength of concrete."),
            is456("40.1, 40.2, 40.2.3.1, Tables 19 and 20", "Shear strength of solid slabs."),
            sp16("4.1 and Table 61", "Formula behind Table 19."),
            hk_concrete("6.1.2.5, Table 6.3 and 6.1.3.5", "Shear of solid slabs."),
        ),
        related=(
            "mechanical/C-1402",
            "mechanical/C-1405",
            "mechanical/C-1406",
        ),
        formula=_formula,
    )
)
