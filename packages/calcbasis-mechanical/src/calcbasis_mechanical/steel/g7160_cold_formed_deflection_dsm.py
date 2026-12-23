"""mechanical/G-7160 — effective inertia and deflection of a cold-formed beam in service, AISI S100-16 L2."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, s100

CALC_ID = "mechanical/G-7160"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    moment = v["moment"]
    first = v["section_modulus"] * v["yield_strength"] / 1e3
    if moment > first * (1 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the moment is above the yield moment M_y = {first:.4g} kN·m. No result is returned.",
            hint="Service moments must stay below first yield.",
        )
    overall = moment
    lateral = v["lateral_buckling_moment"]
    if lateral is not None and lateral < 2.78 * moment:
        overall = (
            lateral
            if lateral <= 0.56 * moment
            else min(10.0 / 9.0 * moment * (1.0 - 10.0 * moment / (36.0 * lateral)), moment)
        )
    slender = sqrt(overall / v["local_buckling_moment"])
    local = overall
    if slender > 0.776:
        x = (v["local_buckling_moment"] / overall) ** 0.4
        local = (1.0 - 0.15 * x) * x * overall
    out = {"yield_moment": first, "local_slenderness": slender, "local_moment": local}
    reduced = local
    if v["distortional_buckling_moment"] is not None:
        slender_d = sqrt(moment / v["distortional_buckling_moment"])
        distortional = moment if slender_d <= 0.673 else (1.0 - 0.22 / slender_d) / slender_d * moment
        out |= {"distortional_slenderness": slender_d, "distortional_moment": distortional}
        reduced = min(reduced, distortional)
    ratio = min(reduced / moment, 1.0)
    inertia = ratio * v["gross_inertia"]
    out |= {"effective_inertia": inertia, "inertia_ratio": ratio}
    if v["span"] is not None:
        out["deflection"] = 5.0 * moment * 1e6 * (v["span"] * 1e3) ** 2 / (48.0 * E_STEEL * inertia * 1e4)
        out["span_ratio"] = v["span"] * 1e3 / out["deflection"]
    return out


def _moment(name, text, symbol, **extra):
    return Param(name, text, unit="kN*m", symbol=symbol, **_POS, **extra)


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of cold-formed steel beams: effective moment of inertia (AISI S100 DSM)",
        version="1.0.0",
        summary=(
            "Effective moment of inertia of a cold-formed beam under service load by the Direct Strength Method, and the "
            "deflection of a simple span with uniform load."
        ),
        keywords=(
            "cold-formed steel beam deflection effective moment of inertia",
            "serviceability Direct Strength Method AISI S100 L2",
            "Ieff purlin joist service moment",
            "light gauge steel joist deflection local buckling",
            "冷弯型钢 梁 挠度 有效惯性矩",
            "檩条 搁栅 正常使用 挠度 直接强度法",
            "薄壁梁 刚度折减 局部屈曲 AISI S100",
        ),
        inputs=(
            _moment("moment", "Moment under service load.", "M"),
            Param("gross_inertia", "Gross moment of inertia.", unit="cm^4", symbol="I_g", **_POS),
            Param("section_modulus", "Gross section modulus.", unit="cm^3", symbol="S_f", **_POS),
            Param("yield_strength", "Yield stress.", unit="MPa", symbol="F_y", **_POS),
            _moment("local_buckling_moment", "Elastic local buckling moment.", "M_crl"),
            _moment(
                "distortional_buckling_moment",
                "Elastic distortional buckling moment, for flanges with edge stiffeners.",
                "M_crd",
                required=False,
            ),
            _moment(
                "lateral_buckling_moment",
                "Elastic lateral-torsional buckling moment. Left out: fully braced.",
                "M_cre",
                required=False,
            ),
            Param(
                "span",
                "Simple span with uniform load, for the deflection.",
                unit="m",
                symbol="L",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_inertia", "Effective moment of inertia.", "cm^4", "I_eff"),
            Output("deflection", "Deflection at mid-span.", "mm", "δ"),
            Output("span_ratio", "Span over deflection.", "1", "L/δ"),
            Output("inertia_ratio", "Effective over gross moment of inertia.", "1", "M_d/M", intermediate=True),
            Output("yield_moment", "Yield moment.", "kN*m", "M_y", intermediate=True),
            Output("local_slenderness", "Local slenderness in service.", "1", "λ_l", intermediate=True),
            Output("local_moment", "Moment of the local buckling curve.", "kN*m", "M_nl", intermediate=True),
            Output("distortional_slenderness", "Distortional slenderness in service.", "1", "λ_d", intermediate=True),
            Output("distortional_moment", "Moment of the distortional curve.", "kN*m", "M_nd", intermediate=True),
        ),
        formulas=(
            "I_eff = I_g·M_d/M ≤ I_g, M_d = min(M_nl, M_nd), M ≤ M_y = S_f·F_y",
            "M_ne = M (M_cre ≥ 2.78·M), M_cre (M_cre ≤ 0.56·M)",
            "M_ne = (10/9)·M·[1 − 10·M/(36·M_cre)] between",
            "M_nl = M_ne (λ_l ≤ 0.776), λ_l = √(M_ne/M_crl)",
            "M_nl = [1 − 0.15·(M_crl/M_ne)^0.4]·(M_crl/M_ne)^0.4·M_ne above",
            "M_nd = M (λ_d ≤ 0.673), (1 − 0.22/λ_d)/λ_d·M above, λ_d = √(M/M_crd)",
            "δ = 5·M·L²/(48·E·I_eff), E = 203000 MPa",
        ),
        assumptions=(
            "These are the strength curves with the service moment in place of the yield moment, as the specification says.",
            "The effective inertia at the greatest moment is used along the whole span. That is safe.",
        ),
        limitations=(
            "Members without holes. Shear deflection and slip in connections are not counted.",
            "The deflection is for a simple span with uniform load.",
        ),
        sources=(s100("L2, F2.1, F3.2.1, F4.1"),),
        related=("mechanical/G-7106", "mechanical/G-7119", "mechanical/G-7159"),
        formula=_formula,
    )
)
