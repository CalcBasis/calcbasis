"""mechanical/G-7188 — composite bridge girder in positive bending, AASHTO LRFD 6.10.7.1 and Appendix D6."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7188"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _plastic(slab, haunch, parts):
    """Plastic neutral axis from the top of the slab, and plastic moment, in N and mm."""
    ps, ts = slab
    steel = sum(force for force, _ in parts)
    if ps >= steel:
        depth = ts * steel / ps
        moment = ps / ts * depth**2 / 2.0
        top = ts + haunch
        for force, height in parts:
            moment += force * (top + height / 2.0 - depth)
            top += height
        return depth, moment, 0.0
    balance = (steel - ps) / 2.0
    top = ts + haunch
    for force, height in parts:
        if balance <= force:
            depth = top + height * balance / force
            break
        balance -= force
        top += height
    moment = ps * (depth - ts / 2.0)
    top = ts + haunch
    for force, height in parts:
        inside = min(max(depth - top, 0.0), height)
        moment += force / height * (inside * (depth - top - inside / 2.0))
        moment += force / height * ((height - inside) * (top + (height + inside) / 2.0 - depth))
        top += height
    web_top = ts + haunch + parts[0][1]
    return depth, moment, max(min(depth - web_top, parts[1][1]), 0.0)


def _formula(v, ctx):
    fyc, fyw, fyt = v["top_yield_strength"], v["web_yield_strength"], v["bottom_yield_strength"]
    fyc = fyc or fyt
    fyw = fyw or fyt
    ts, haunch = v["slab_thickness"], v["haunch"]
    tc, d, tt, tw = v["top_flange_thickness"], v["web_depth"], v["bottom_flange_thickness"], v["web_thickness"]
    if max(fyc, fyt) > 485.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a flange yield strength is above 485 MPa (70 ksi). No result is returned.",
            hint="The section cannot be compact. Use the elastic rules for noncompact sections.",
        )
    if d / tw > 150.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: D/t_w = {d / tw:.0f} is above 150. No result is returned.",
            hint="Use a thicker web. A web with longitudinal stiffeners is not compact.",
        )
    ps = 0.85 * v["concrete_strength"] * v["effective_width"] * ts
    webs = v["web_count"]
    parts = [
        (fyc * v["top_flange_width"] * tc, tc),
        (fyw * webs * d * tw, d),
        (fyt * v["bottom_flange_width"] * tt, tt),
    ]
    dp, mp, dcp = _plastic((ps, ts), haunch, parts)
    if dp > ts + haunch + tc + d:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the plastic neutral axis is in the bottom flange. No result is returned.",
            hint="Check the bottom flange size.",
        )
    limit = 3.76 * sqrt(v["elastic_modulus"] / fyc)
    if 2.0 * dcp / tw > limit:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: 2·D_cp/t_w = {2.0 * dcp / tw:.0f} is above {limit:.0f}. No result is returned.",
            hint="The section is not compact. Use a thicker web or the elastic rules.",
        )
    dt = ts + haunch + tc + d + tt
    reduced = mp if dp <= 0.1 * dt else mp * (1.07 - 0.7 * dp / dt)
    mp, reduced = mp / 1e6, reduced / 1e6
    out = {
        "plastic_moment": mp,
        "neutral_axis_depth": dp,
        "ductility_ratio": dp / (0.42 * dt),
        "slab_force": ps / 1000.0,
        "steel_force": sum(f for f, _ in parts) / 1000.0,
        "section_depth": dt,
        "web_plastic_depth": dcp,
    }
    moduli = [v[n] for n in ("steel_modulus", "long_term_modulus", "short_term_modulus")]
    my = None
    if any(m is not None for m in moduli):
        if any(m is None for m in moduli):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the three section moduli go together. No result is returned.",
                hint="Enter the moduli to the bottom flange for steel, long-term and short-term sections.",
            )
        m1, m2 = v["steel_moment"], v["long_term_moment"]
        rest = fyt - (m1 / moduli[0] + m2 / moduli[1]) * 1000.0
        if rest <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the bottom flange yields under the permanent loads alone. No result is returned.",
                hint="Use a larger bottom flange.",
            )
        my = m1 + m2 + rest * moduli[2] / 1000.0
        out["yield_moment"] = my
    mn = reduced
    if v["continuous"] == "yes":
        if my is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a continuous span needs the three section moduli. No result is returned.",
                hint="The resistance is limited to 1.3·R_h·M_y there.",
            )
        mn = min(reduced, 1.3 * v["hybrid_factor"] * my)
    out["nominal_resistance"] = mn
    out["design_resistance"] = v["flexure_factor"] * mn
    if out["ductility_ratio"] > 1.0:
        ctx.warn("ductility", "The plastic neutral axis is too deep (D_p > 0.42·D_t): the deck may crush early.")
    if v["moment"] is not None:
        effect = v["moment"]
        if v["lateral_stress"]:
            if my is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: lateral_stress needs the three section moduli. No result is returned.",
                    hint="The check uses S_xt = M_y/F_yt.",
                )
            effect += v["lateral_stress"] * my / fyt / 3.0
        out["utilisation"] = effect / out["design_resistance"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The moment is above the design resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Composite bridge girder in positive bending: plastic moment and resistance (AASHTO LRFD)",
        version="1.0.0",
        summary="Plastic moment, yield moment and bending resistance of a compact composite steel bridge girder with a concrete deck, in positive bending, with the ductility check of the deck.",
        keywords=(
            "AASHTO 6.10.7 composite section positive flexure",
            "bridge girder plastic moment Mp composite deck",
            "yield moment My composite girder D6.2.2",
            "ductility Dp 0.42 Dt",
            "steel composite bridge girder flexural resistance",
            "钢混组合梁桥 正弯矩 塑性弯矩 AASHTO",
            "桥梁组合梁 屈服弯矩 抗弯承载力",
            "桥面板 延性 塑性中和轴 Dp",
        ),
        inputs=(
            Param("effective_width", "Effective width of the deck.", unit="mm", symbol="b_eff", **_POS),
            Param("slab_thickness", "Structural thickness of the deck.", unit="mm", symbol="t_s", **_POS),
            Param("concrete_strength", "Compressive strength of the deck concrete.", unit="MPa", symbol="f'_c", **_POS),
            Param(
                "haunch",
                "Gap from the underside of the deck to the top of the top flange.",
                unit="mm",
                symbol="h_c",
                default=0.0,
                default_reason="Deck directly on the flange.",
                hard_min=0.0,
            ),
            Param(
                "top_flange_width",
                "Width of the top flange. Tub girder: both flanges together.",
                unit="mm",
                symbol="b_c",
                **_POS,
            ),
            Param("top_flange_thickness", "Thickness of the top flange.", unit="mm", symbol="t_c", **_POS),
            Param("web_depth", "Web depth.", unit="mm", symbol="D", **_POS),
            Param("web_thickness", "Thickness of one web.", unit="mm", symbol="t_w", **_POS),
            Param(
                "web_count",
                "Webs. For sloping webs enter 2/cos θ.",
                unit="1",
                symbol="n_w",
                default=1.0,
                default_reason="I-girder.",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param("bottom_flange_width", "Width of the bottom flange.", unit="mm", symbol="b_t", **_POS),
            Param("bottom_flange_thickness", "Thickness of the bottom flange.", unit="mm", symbol="t_t", **_POS),
            Param("bottom_yield_strength", "Yield strength of the bottom flange.", unit="MPa", symbol="F_yt", **_POS),
            Param(
                "top_yield_strength",
                "Yield strength of the top flange. Left out: as the bottom flange.",
                unit="MPa",
                symbol="F_yc",
                required=False,
                **_POS,
            ),
            Param(
                "web_yield_strength",
                "Yield strength of the web. Left out: as the bottom flange.",
                unit="MPa",
                symbol="F_yw",
                required=False,
                **_POS,
            ),
            Param(
                "continuous",
                "yes: continuous span, the resistance is limited to 1.3·R_h·M_y. no: simple span.",
                kind="choice",
                choices=("yes", "no"),
            ),
            Param(
                "steel_modulus",
                "Section modulus of the steel section to the bottom flange.",
                unit="cm^3",
                symbol="S_NC",
                required=False,
                **_POS,
            ),
            Param(
                "long_term_modulus",
                "Section modulus of the long-term composite section (3n) to the bottom flange.",
                unit="cm^3",
                symbol="S_LT",
                required=False,
                **_POS,
            ),
            Param(
                "short_term_modulus",
                "Section modulus of the short-term composite section (n) to the bottom flange.",
                unit="cm^3",
                symbol="S_ST",
                required=False,
                **_POS,
            ),
            Param(
                "steel_moment",
                "Factored moment on the steel section alone.",
                unit="kN*m",
                symbol="M_D1",
                default=0.0,
                default_reason="No load before the deck hardens.",
                hard_min=0.0,
            ),
            Param(
                "long_term_moment",
                "Factored permanent moment on the composite section.",
                unit="kN*m",
                symbol="M_D2",
                default=0.0,
                default_reason="No permanent load after the deck hardens.",
                hard_min=0.0,
            ),
            Param("moment", "Total factored moment.", unit="kN*m", symbol="M_u", required=False, hard_min=0.0),
            Param(
                "lateral_stress",
                "Lateral bending stress of the bottom flange.",
                unit="MPa",
                symbol="f_l",
                default=0.0,
                default_reason="No lateral bending.",
                hard_min=0.0,
            ),
            Param(
                "hybrid_factor",
                "Hybrid factor.",
                unit="1",
                symbol="R_h",
                default=1.0,
                default_reason="Web and flanges of the same steel.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
            Param(
                "flexure_factor",
                "Resistance factor for bending.",
                unit="1",
                symbol="φ_f",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("design_resistance", "Design bending resistance.", "kN*m", "φ_f·M_n"),
            Output("nominal_resistance", "Nominal bending resistance.", "kN*m", "M_n"),
            Output("utilisation", "Moment with one third of the lateral bending over the design resistance.", "1", "U"),
            Output("plastic_moment", "Plastic moment.", "kN*m", "M_p"),
            Output("yield_moment", "Yield moment.", "kN*m", "M_y"),
            Output("neutral_axis_depth", "Plastic neutral axis below the top of the deck.", "mm", "D_p"),
            Output("ductility_ratio", "Depth of the plastic neutral axis over its limit.", "1", "D_p/(0.42·D_t)"),
            Output("slab_force", "Compression capacity of the deck.", "kN", "P_s", intermediate=True),
            Output("steel_force", "Yield force of the steel section.", "kN", "P_a", intermediate=True),
            Output("section_depth", "Depth of the composite section.", "mm", "D_t", intermediate=True),
            Output(
                "web_plastic_depth",
                "Depth of the web in compression at the plastic moment.",
                "mm",
                "D_cp",
                intermediate=True,
            ),
        ),
        formulas=(
            "P_s = 0.85·f'_c·b_eff·t_s, P_c = F_yc·b_c·t_c, P_w = F_yw·n_w·D·t_w, P_t = F_yt·b_t·t_t",
            "D_p from equal compression and tension, M_p = Σ P_i·d_i about it",
            "D_p ≤ 0.1·D_t: M_n = M_p, otherwise M_n = M_p·(1.07 − 0.7·D_p/D_t)",
            "F_yt = M_D1/S_NC + M_D2/S_LT + M_AD/S_ST, M_y = M_D1 + M_D2 + M_AD",
            "Continuous: M_n ≤ 1.3·R_h·M_y",
            "Ductility: D_p ≤ 0.42·D_t",
            "Compact: 2·D_cp/t_w ≤ 3.76·√(E/F_yc)",
            "U = (M_u + f_l·S_xt/3)/(φ_f·M_n), S_xt = M_y/F_yt",
        ),
        assumptions=(
            "The bottom flange yields first. The deck reinforcement and the concrete in the haunch are left out.",
            "Full shear connection, see mechanical/G-7189.",
            "In the slab, the plastic neutral axis is found by equal forces, with no tension in the concrete.",
        ),
        limitations=(
            "Compact sections only: flanges up to 485 MPa, D/t_w up to 150. Noncompact sections are refused.",
            "Strongly curved or skewed bridges need the elastic rules.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("i_girder", "10.1.1.3, 10.1.1.4 and 10.2.4.1 (AASHTO LRFD 6.10.7 and D6)"),
            fhwa("straight_tub", "8.1.1.3, 8.1.1.4 and 8.5.1"),
        ),
        related=(
            "mechanical/G-7189",
            "mechanical/G-7502",
        ),
        formula=_formula,
    )
)
