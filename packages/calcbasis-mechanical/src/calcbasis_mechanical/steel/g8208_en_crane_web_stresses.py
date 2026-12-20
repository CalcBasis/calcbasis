"""mechanical/G-8208 — local web stresses under crane wheel loads, EN 1993-6 5.7."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8208"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# Table 5.1: coefficient on the cube root, and whether the combined rail + flange inertia is used.
CASES = {
    "rail_rigidly_fixed": 3.25,
    "rail_not_rigidly_fixed": 3.25,
    "rail_on_elastomeric_pad": 4.25,
}

EN_57 = Source(
    title="EN 1993-6:2007, Eurocode 3, Design of steel structures, Part 6: Crane supporting structures, 5.7",
    publisher="CEN",
    license_status="method_cited",
    section="5.7.1 (5.1) and Table 5.1, 5.7.2, 5.7.3 (5.2) to (5.4)",
    note="Local vertical stress σ_oz,Ed = F_z,Ed/(ℓ_eff·t_w). Table 5.1: ℓ_eff = 3.25(I_rf/t_w)^(1/3) for a rail "
    "rigidly fixed to the flange, 3.25((I_r + I_f,eff)/t_w)^(1/3) for a rail not rigidly fixed, and "
    "4.25((I_r + I_f,eff)/t_w)^(1/3) for a rail on a resilient elastomeric pad at least 6 mm thick, with "
    "b_eff = b_fr + h_r + t_f ≤ b. Lower in the web the load spreads at 45° (ℓ_eff + 2z) and, remote from "
    "supports, the stress is multiplied by 1 − (z/h_w)². Local shear 20% of σ_oz,Ed, negligible below z = 0.2h_w. "
    "Web bending from wheel eccentricity σ_T,Ed = 6T_Ed/(a·t_w²)·η·tanh(η), "
    "η = [0.75a·t_w³/I_t · sinh²(πh_w/a)/(sinh(2πh_w/a) − 2πh_w/a)]^0.5, T_Ed = F_z,Ed·e_y, e_y ≥ 0.5t_w. "
    "Method cited; text not reproduced. Checked against a public copy of EN 1993-6:2007 (PDF pages 17 to 19) "
    "on 2026-12-20.",
)
EN_1991_3 = Source(
    title="EN 1991-3:2006, Eurocode 1, Actions on structures, Part 3: Actions induced by cranes and machinery",
    publisher="CEN",
    license_status="method_cited",
    section="2.5.2.1 (2) and Figure 2.2",
    note="The eccentricity of a wheel load on the rail is a portion of the rail head width b_r; the recommended "
    "value is e = 0.25b_r (the National Annex may differ). Checked against a public copy of EN 1991-3:2006 "
    "(PDF page 20) on 2026-12-20.",
)
OWN = Source(
    title="CalcBasis note on the flange inertia",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Where I_f,eff is not entered it is taken as b_eff·t_f³/12, the second moment of area of a rectangular "
    "flange strip of width b_eff about its own centroid.",
)


def _eta(a, tw, it, hw):
    x = math.pi * hw / a
    ratio = 0.5 if x > 300.0 else math.sinh(x) ** 2 / (math.sinh(2.0 * x) - 2.0 * x)
    return math.sqrt(0.75 * a * tw**3 / it * ratio)


def _formula(v, ctx):
    tw, tf, b = v["web_thickness"], v["flange_thickness"], v["flange_width"]
    case = v["rail_fixing"]
    f = v["wheel_load"] * 1000.0
    b_eff = min(v["rail_foot_width"] + v["rail_height"] + tf, b)
    out = {"effective_width": b_eff}
    if case == "rail_rigidly_fixed":
        if v["rail_flange_inertia"] is None:
            raise CalcError(
                "missing_input",
                "A rigidly fixed rail needs I_rf, the inertia of the rail and flange strip acting together.",
                hint="Enter rail_flange_inertia, or choose a rail that is not rigidly fixed.",
            )
        inertia = v["rail_flange_inertia"]
    else:
        if v["rail_inertia"] is None:
            raise CalcError(
                "missing_input",
                "This rail fixing needs I_r, the inertia of the rail about its own axis.",
                hint="Enter rail_inertia.",
            )
        i_f = v["flange_inertia"] if v["flange_inertia"] is not None else b_eff * tf**3 / 12.0
        out["flange_inertia"] = i_f
        inertia = v["rail_inertia"] + i_f
    l_eff = CASES[case] * (inertia / tw) ** (1.0 / 3.0)
    sigma = f / (l_eff * tw)
    out.update(effective_length=l_eff, local_stress=sigma, local_shear=0.2 * sigma)
    if v["wheel_spacing"] is not None and v["wheel_spacing"] < l_eff:
        ctx.warn("superpose", "Wheel spacing x_w < ℓ_eff: the stresses from adjacent wheels should be superposed.")
    z, hw = v["depth_below_flange"], v["web_depth"]
    if z is not None:
        if hw is None:
            raise CalcError(
                "missing_input",
                "The stress lower in the web needs the web depth h_w.",
                hint="Enter web_depth.",
            )
        if z > hw:
            raise CalcError(
                "invalid_value",
                "The depth z is below the bottom of the web.",
                hint="Enter z between 0 and h_w.",
            )
        out["stress_at_depth"] = f / ((l_eff + 2.0 * z) * tw) * (1.0 - (z / hw) ** 2)
        if z > 0.2 * hw:
            ctx.warn("shear_negligible", "Below z = 0.2h_w the local shear stress may be neglected (5.7.2(2)).")
        if v["wheel_spacing"] is not None and v["wheel_spacing"] < l_eff + 2.0 * z:
            ctx.warn("superpose_depth", "At this depth the dispersion lengths of adjacent wheels overlap.")
    a, it, br = v["stiffener_spacing"], v["flange_torsion_constant"], v["rail_head_width"]
    given = [x is not None for x in (a, it, br)]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input",
            "The web bending check needs the stiffener spacing a, the torsion constant I_t and the rail head width.",
            hint="Enter stiffener_spacing, flange_torsion_constant and rail_head_width together.",
        )
    if all(given):
        if hw is None:
            raise CalcError(
                "missing_input",
                "The web bending check needs the web depth h_w.",
                hint="Enter web_depth.",
            )
        e_y = max(v["eccentricity_factor"] * br, 0.5 * tw)
        t_ed = f * e_y
        eta = _eta(a, tw, it, hw)
        out.update(
            eccentricity=e_y,
            torsional_moment=t_ed / 1.0e6,
            eta=eta,
            bending_stress=6.0 * t_ed / (a * tw**2) * eta * math.tanh(eta),
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Local web stresses under crane wheel loads (EN 1993-6)",
        version="1.0.0",
        summary=(
            "Effective loaded length, local vertical compressive stress and local shear stress in the web of a "
            "crane runway beam under a wheel load on the top flange, the stress lower in the web, and the web "
            "bending stress from the lateral eccentricity of the wheel load, per EN 1993-6 5.7."
        ),
        keywords=(
            "EN 1993-6 5.7 local vertical stress web wheel load",
            "crane runway effective loaded length leff 3.25 (Irf/tw)^1/3",
            "crane rail eccentricity web bending sigma T eta tanh",
            "wheel load eccentricity 0.25 br",
            "欧标 吊车梁 轮压 腹板局部压应力",
            "吊车轮压 有效分布长度 欧标",
            "轨道偏心 腹板弯曲应力",
        ),
        inputs=(
            Param("wheel_load", "Design wheel load F_z,Ed.", unit="kN", symbol="F_{z,Ed}", **_POS),
            Param(
                "rail_fixing",
                "Rail fixing case of Table 5.1.",
                kind="choice",
                choices=tuple(CASES),
            ),
            Param("web_thickness", "Web thickness t_w.", unit="mm", symbol="t_w", **_POS),
            Param("flange_thickness", "Top flange thickness t_f.", unit="mm", symbol="t_f", **_POS),
            Param("flange_width", "Overall top flange width b.", unit="mm", symbol="b", **_POS),
            Param("rail_foot_width", "Width of the rail foot b_fr.", unit="mm", symbol="b_{fr}", **_POS),
            Param("rail_height", "Rail height h_r (allowing for wear).", unit="mm", symbol="h_r", **_POS),
            Param(
                "rail_inertia",
                "Second moment of area of the rail I_r (allowing for wear); for a rail not rigidly fixed.",
                unit="mm^4",
                symbol="I_r",
                required=False,
                **_POS,
            ),
            Param(
                "flange_inertia",
                "Second moment of area I_f,eff of the flange of width b_eff; default b_eff·t_f³/12.",
                unit="mm^4",
                symbol="I_{f,eff}",
                required=False,
                **_POS,
            ),
            Param(
                "rail_flange_inertia",
                "Second moment of area I_rf of the rail and flange of width b_eff together; for a rigidly fixed rail.",
                unit="mm^4",
                symbol="I_{rf}",
                required=False,
                **_POS,
            ),
            Param("wheel_spacing", "Distance x_w between adjacent wheels.", unit="mm", required=False, **_POS),
            Param(
                "web_depth", "Overall depth of the web h_w, clear between flanges.", unit="mm", required=False, **_POS
            ),
            Param(
                "depth_below_flange",
                "Depth z below the underside of the top flange for the stress lower in the web.",
                unit="mm",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "stiffener_spacing",
                "Spacing a of the transverse web stiffeners.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "flange_torsion_constant",
                "Torsion constant I_t of the flange (including the rail if rigidly fixed).",
                unit="mm^4",
                symbol="I_t",
                required=False,
                **_POS,
            ),
            Param("rail_head_width", "Rail head width b_r.", unit="mm", symbol="b_r", required=False, **_POS),
            Param(
                "eccentricity_factor",
                "Wheel eccentricity as a fraction of b_r.",
                unit="1",
                default=0.25,
                default_reason="Recommended value e = 0.25b_r of EN 1991-3 2.5.2.1(2).",
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_width", "Effective flange width b_eff.", "mm", "b_eff"),
            Output("flange_inertia", "I_f,eff used.", "mm^4", "I_f,eff"),
            Output("effective_length", "Effective loaded length ℓ_eff.", "mm", "ℓ_eff"),
            Output("local_stress", "Local vertical stress under the flange σ_oz,Ed.", "MPa", "σ_oz,Ed"),
            Output("local_shear", "Local shear stress τ_oxz,Ed = 0.2σ_oz,Ed.", "MPa", "τ_oxz,Ed"),
            Output("stress_at_depth", "Local vertical stress at depth z, remote from supports.", "MPa", "σ_oz(z)"),
            Output("eccentricity", "Wheel eccentricity e_y.", "mm", "e_y"),
            Output("torsional_moment", "Torsional moment T_Ed = F·e_y.", "kN*m", "T_Ed"),
            Output("eta", "Parameter η of (5.3).", "1", "η"),
            Output("bending_stress", "Web bending stress σ_T,Ed.", "MPa", "σ_T,Ed"),
        ),
        formulas=(
            "σ_oz,Ed = F_z,Ed/(ℓ_eff·t_w)   (5.1)",
            "ℓ_eff = 3.25(I_rf/t_w)^(1/3) | 3.25((I_r + I_f,eff)/t_w)^(1/3) | 4.25(...)^(1/3)",
            "b_eff = b_fr + h_r + t_f ≤ b; τ_oxz,Ed = 0.2σ_oz,Ed",
            "σ_oz(z) = F/((ℓ_eff + 2z)·t_w)·[1 − (z/h_w)²]",
            "σ_T,Ed = 6T_Ed/(a·t_w²)·η·tanh η; T_Ed = F_z,Ed·e_y, e_y = max(0.25b_r, 0.5t_w)",
            "η = [0.75a·t_w³/I_t · sinh²(πh_w/a)/(sinh(2πh_w/a) − 2πh_w/a)]^0.5",
        ),
        assumptions=(
            "The wheel load acts on the top flange of an I-section runway beam with a transversely stiffened web.",
            "Rail wear (EN 1993-6 5.6.2) is allowed for in the rail data entered.",
        ),
        limitations=(
            "Adjacent wheels are not superposed; a warning is given when their spread lengths overlap.",
            "Near supports the dispersed support reaction (5.7.1(6)) must also be checked.",
            "The GB 50017 6.1.4 local compression check is mechanical/G-5208.",
        ),
        sources=(EN_57, EN_1991_3, OWN),
        related=("mechanical/G-5208", "mechanical/G-8205", "mechanical/G-8209"),
        formula=_formula,
    )
)
