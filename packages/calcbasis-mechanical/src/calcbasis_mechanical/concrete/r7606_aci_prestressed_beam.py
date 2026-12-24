"""mechanical/R-7606 — Prestressed beam: stresses, bending and shear (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._aci import (
    BENDING,
    FC,
    FY_TIE,
    INCH,
    PSI,
    SCOPE_CODES,
    SHEAR,
    aci318,
    aci_beta,
    check_range,
    root_stress,
    tie_yield,
)
from ._beam import (
    need_together,
)

CALC_ID = "mechanical/R-7606"


def _formula(v, ctx):
    f, early, h, dp, web = v["concrete_strength"], v["transfer_strength"], v["height"], v["tendon_depth"], v["width"]
    check_range("aci318_95", f, None, CALC_ID)
    if dp >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tendon_depth must be below height.",
            hint="It ends at the centroid of the tendons.",
        )
    if early > f * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: transfer_strength must not be above concrete_strength.",
            hint="It is the strength on the day of the prestressing.",
        )
    if need_together(
        CALC_ID,
        "Give flange_width and flange_thickness together, or leave both out for a rectangle.",
        flange_width=v["flange_width"],
        flange_thickness=v["flange_thickness"],
    ):
        wide, thick = v["flange_width"], v["flange_thickness"]
        if wide < web or thick >= h:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the flange must be at least as wide as the web and thinner than the beam.",
                hint="flange_width is the whole width with the web.",
            )
    else:
        wide, thick = web, 0.0
    fpu, fpy, fse, fpi = v["tendon_strength"], v["tendon_yield"], v["effective_stress"], v["transfer_stress"]
    if not fse <= fpi * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_stress must not be above transfer_stress.",
            hint="The losses make the stress smaller with time.",
        )
    if fse < 0.5 * fpu * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the effective stress is below half of the tendon strength, where Eq. (18-3) does not hold.",
            hint="Use strain compatibility.",
        )
    yielding = fpy / fpu
    if not 0.80 * (1.0 - 1e-9) <= yielding <= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: tendon_yield must be 0.80 to 1 times tendon_strength.",
            hint="0.85 for stress-relieved and 0.90 for low-relaxation strand.",
        )
    if fpi > min(0.82 * fpy, 0.74 * fpu) * (1.0 + 1e-9):
        ctx.warn("tendon_stress_high", "The tendon stress after transfer is above 0.82·f_py or 0.74·f_pu (18.5.1).")
    # concrete section
    wings = (wide - web) * thick
    area = web * h + wings
    top = (web * h**2 / 2.0 + wings * thick / 2.0) / area
    inertia = web * h**3 / 12.0 + web * h * (h / 2.0 - top) ** 2 + wings * (thick**2 / 12.0 + (top - thick / 2.0) ** 2)
    low = h - top
    away = dp - top
    aps = v["tendon_area"]

    def faces(stress, moment):
        """Stress at the top and the bottom, compression positive."""
        push = aps * stress
        bend = (moment * 1e6 - push * away) / inertia
        return push / area + bend * top, push / area - bend * low

    root, first = math.sqrt(f / PSI) * PSI, math.sqrt(early / PSI) * PSI
    top_i, low_i = faces(fpi, v["own_moment"])
    top_l, low_l = faces(fse, v["lasting_moment"])
    top_s, low_s = faces(fse, v["service_moment"])
    pull_i = (6.0 if v["place"] == "simple_end" else 3.0) * first
    pull_s = (12.0 if v["deflection_checked"] == "yes" else 6.0) * root
    if max(top_i, low_i) > 0.60 * early * (1.0 + 1e-9):
        ctx.warn("transfer_compression", "The compression at transfer is above 0.60 of the early strength (18.4.1).")
    if -min(top_i, low_i) > pull_i * (1.0 + 1e-9):
        ctx.warn(
            "transfer_tension",
            "The tension at transfer is above the limit of 18.4.1. Bonded bars must carry the whole tension there.",
        )
    if max(top_l, low_l) > 0.45 * f * (1.0 + 1e-9) or max(top_s, low_s) > 0.60 * f * (1.0 + 1e-9):
        ctx.warn(
            "service_compression",
            "The compression in use is above 0.45 of the strength for lasting loads or 0.60 for all loads (18.4.2).",
        )
    if -min(top_s, low_s) > pull_s * (1.0 + 1e-9):
        ctx.warn("service_tension", "The tension in use is above the limit of 18.4.2.")
    # bending strength
    beta = aci_beta(f)
    gamma = 0.28 if yielding >= 0.90 * (1.0 - 1e-9) else 0.40 if yielding >= 0.85 * (1.0 - 1e-9) else 0.55
    bars, d, fy = v["steel_area"], v["effective_depth"], v["yield_strength"]
    if bars > 0.0:
        if d is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: steel_area needs effective_depth.",
                hint="Distance from the top to the centre of these bars.",
            )
        if not dp * (1.0 - 1e-9) <= d < h:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: effective_depth must lie between tendon_depth and height.",
                hint="The bars lie below or beside the tendons.",
            )
    omega = 0.0 if bars == 0.0 else bars * fy / (wide * d * f)
    fps = fpu * (1.0 - gamma / beta * (aps / (wide * dp) * fpu / f + (0.0 if bars == 0.0 else d / dp * omega)))
    fps = min(fps, fpy) if fps > 0.0 else 0.0
    if fps < fse:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: there is too much steel for Eq. (18-3).",
            hint="Make the section larger or use strain compatibility.",
        )
    tension = aps * fps + bars * fy
    level = (aps * fps * dp + (bars * fy * d if bars > 0.0 else 0.0)) / tension
    sides = 0.0
    a = tension / (0.85 * f * wide)
    if wide > web and a > thick:
        sides = 0.85 * f * wings
        a = (tension - sides) / (0.85 * f * web)
        index = (tension - sides) / (web * dp * f)
    else:
        index = tension / (wide * dp * f)
    if index > 0.36 * beta * (1.0 + 1e-9):
        ctx.warn(
            "too_much_steel",
            "The steel index is above 0.36·β_1. Only the strength of the compressed concrete counts (18.8.2).",
        )
        a = 0.36 * beta * dp / 0.85
    breadth = web if sides else wide
    nominal = 0.85 * f * breadth * a * (level - a / 2.0) + sides * (level - thick / 2.0)
    moment = BENDING * nominal / 1e6
    crack = inertia / low * (7.5 * root + faces(fse, 0.0)[1]) / 1e6
    use = 100.0 * v["moment"] / moment
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("moment_too_high", f"The moment uses {use:.4g} % of the design moment.")
    if moment < 1.2 * crack * (1.0 - 1e-9) and moment < 2.0 * v["moment"]:
        ctx.warn("cracks_and_fails", "The design moment is below 1.2 times the cracking moment (18.8.3).")
    result = {
        "utilization": use,
        "moment_strength": moment,
        "tendon_stress": fps,
        "block_depth": a,
        "steel_index": index,
        "index_limit": 0.36 * beta,
        "cracking_moment": crack,
        "transfer_top": top_i,
        "transfer_bottom": low_i,
        "lasting_top": top_l,
        "service_top": top_s,
        "service_bottom": low_s,
        "transfer_tension_limit": pull_i,
        "service_tension_limit": pull_s,
    }
    if need_together(
        CALC_ID,
        "Give shear_force and shear_moment together, or leave both out.",
        shear_force=v["shear_force"],
        shear_moment=v["shear_moment"],
    ):
        force = v["shear_force"] * 1000.0
        depth = max(dp, 0.8 * h)
        capped = root_stress(f)
        if fse * aps < 0.4 * (aps * fpu + bars * fy) * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the prestress is below 40 % of the tensile strength of all bending steel.",
                hint="Eq. (11-9) needs more prestress. Leave the shear force out.",
            )
        share = min(force * dp / (v["shear_moment"] * 1e6), 1.0)
        concrete = min(max(0.6 * capped + 700.0 * PSI * share, 2.0 * capped), 5.0 * capped) * web * depth
        steel, fyv = 0.0, tie_yield(v["tie_strength"])
        if need_together(
            CALC_ID,
            "Give stirrup_area and stirrup_spacing together.",
            stirrup_area=v["stirrup_area"],
            stirrup_spacing=v["stirrup_spacing"],
        ):
            s = v["stirrup_spacing"]
            steel = min(v["stirrup_area"] * fyv * depth / s, 8.0 * capped * web * depth)
            limit = min(0.75 * h, 24.0 * INCH) / (2.0 if steel > 4.0 * capped * web * depth * (1.0 + 1e-9) else 1.0)
            result["largest_spacing"] = limit
            if s > limit * (1.0 + 1e-9):
                ctx.warn("spacing_too_large", f"The stirrups must be at most {limit:.4g} mm apart (11.5.4).")
        least = min(50.0 * PSI * web / fyv, aps * fpu / (80.0 * fyv * depth) * math.sqrt(depth / web))
        strength = SHEAR * (concrete + steel)
        result |= {
            "shear_strength": strength / 1000.0,
            "concrete_part": SHEAR * concrete / 1000.0,
            "shear_use": 100.0 * force / strength,
            "least_stirrups": 1000.0 * least,
        }
        if force > strength * (1.0 + 1e-9):
            ctx.warn("shear_too_high", f"The shear force uses {result['shear_use']:.4g} % of the design strength.")
        given = 0.0 if v["stirrup_area"] is None else v["stirrup_area"] / v["stirrup_spacing"]
        if force > SHEAR * concrete / 2.0 and given < least * (1.0 - 1e-9):
            ctx.warn(
                "too_few_stirrups",
                "The shear force is above half of the concrete part, so the least stirrups are needed (11.5.5).",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed beam: stresses, bending and shear (ACI 318-95)",
        version="1.0.0",
        summary="A prestressed beam with bonded tendons: concrete stresses at transfer and in use, design moment with the tendon stress of Eq. (18-3), cracking moment and shear strength, to ACI 318-95, 11.4 and 18.4 to 18.8.",
        keywords=(
            "prestressed beam",
            "bonded tendons",
            "allowable stress",
            "tendon stress at nominal strength",
            "cracking moment",
            "web reinforcement",
            "shear strength",
            "ACI 318",
            "预应力梁",
            "美标预应力",
            "允许应力",
            "有粘结预应力筋",
            "预应力梁受剪",
            "极限应力",
        ),
        inputs=(
            positive("width", "Width of the web.", "mm", "b_w"),
            positive("flange_width", "Width of the top flange. Leave it out for a rectangle.", "mm", "b_f", False),
            positive("flange_thickness", "Thickness of the top flange.", "mm", "h_f", False),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("tendon_depth", "From the top to the centroid of the tendons.", "mm", "d_p"),
            positive("tendon_area", "Area of the tendons.", "mm**2", "A_ps"),
            positive("tendon_strength", "Specified tensile strength of the tendons.", "MPa", "f_pu"),
            positive("tendon_yield", "Specified yield strength of the tendons.", "MPa", "f_py"),
            positive("transfer_stress", "Tendon stress right after transfer.", "MPa", "f_pi"),
            positive("effective_stress", "Tendon stress after all losses.", "MPa", "f_se"),
            FC,
            positive("transfer_strength", "Cylinder strength of the concrete at transfer.", "MPa", "f_ci"),
            not_negative("own_moment", "Moment that acts at transfer, mostly the own weight.", "kN*m", "M_g"),
            not_negative("lasting_moment", "Moment from the lasting service loads.", "kN*m", "M_l"),
            not_negative("service_moment", "Moment from all service loads.", "kN*m", "M_s"),
            positive("moment", "Factored bending moment.", "kN*m", "M_u"),
            Param(
                "place",
                "Where the section lies: in the span, or at the end of a simply supported beam, where more tension is allowed at transfer.",
                kind="choice",
                choices=("span", "simple_end"),
                default="span",
                default_reason="the place of the largest moment",
            ),
            Param(
                "deflection_checked",
                "Whether the deflection was found with cracked sections and the cover meets 7.7.3.2, so that twice the tension is allowed in use.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the basic limit",
            ),
            zero("steel_area", "Area of common bars in tension.", "mm**2", "A_s", "tendons only"),
            positive("effective_depth", "From the top to the centre of these bars.", "mm", "d", False),
            Param(
                "yield_strength",
                "Specified yield strength of these bars.",
                unit="MPa",
                symbol="f_yk",
                default=413.7,
                default_reason="Grade 60",
                hard_min=200.0,
                hard_max=552.0,
            ),
            positive(
                "shear_force", "Factored shear force at the section that is checked for shear.", "kN", "V_u", False
            ),
            positive(
                "shear_moment", "Factored moment at the same section with this shear force.", "kN*m", "M_v", False
            ),
            positive("stirrup_area", "Area of all legs of one stirrup.", "mm**2", "A_v", False),
            positive("stirrup_spacing", "Spacing of the stirrups.", "mm", "s", False),
            FY_TIE,
        ),
        outputs=(
            Output("utilization", "Moment over design moment.", "percent", "η"),
            Output("moment_strength", "Design moment with φ = 0.90.", "kN*m", "φM_n"),
            Output("tendon_stress", "Tendon stress at the nominal strength.", "MPa", "f_ps"),
            Output("block_depth", "Depth of the stress block.", "mm", "a"),
            Output("steel_index", "Steel index of the section.", "1", "ω"),
            Output("index_limit", "Largest index that counts.", "1", "ω_max"),
            Output("cracking_moment", "Moment at the first crack.", "kN*m", "M_cr"),
            Output("transfer_top", "Stress at the top at transfer. Compression is positive.", "MPa", "σ_1"),
            Output("transfer_bottom", "Stress at the bottom at transfer.", "MPa", "σ_2"),
            Output("lasting_top", "Stress at the top under the lasting loads.", "MPa", "σ_3"),
            Output("service_top", "Stress at the top under all service loads.", "MPa", "σ_4"),
            Output("service_bottom", "Stress at the bottom under all service loads.", "MPa", "σ_5"),
            Output("transfer_tension_limit", "Tension allowed at transfer.", "MPa", "σ_ti"),
            Output("service_tension_limit", "Tension allowed in use.", "MPa", "σ_ts"),
            Output("shear_strength", "Design shear force. Only with shear_force.", "kN", "φV_n"),
            Output("concrete_part", "Part of the concrete.", "kN", "φV_c"),
            Output("shear_use", "Shear force over design shear force.", "percent", "η_V"),
            Output("least_stirrups", "Least stirrups, area of the legs per metre.", "mm**2/m", "a_min"),
            Output("largest_spacing", "Largest spacing of the stirrups.", "mm", "s_max"),
        ),
        formulas=(
            "σ = P/A ± (M − P·e)·y/I, P = A_ps·f_pi or A_ps·f_se, on the whole concrete section",
            "limits at transfer: 0.60·f_ci, σ_ti = 3·√f_ci, 6·√f_ci at simple ends, in psi",
            "limits in use: 0.45·f_ck lasting, 0.60·f_ck all loads, σ_ts = 6·√f_ck or 12·√f_ck, in psi",
            "f_ps = f_pu·{1 − γ_p/β_1·[A_ps/(b_f·d_p)·f_pu/f_ck + d/d_p·A_s·f_yk/(b_f·d·f_ck)]} ≤ f_py",
            "γ_p = 0.55, 0.40 or 0.28 for f_py/f_pu of at least 0.80, 0.85 or 0.90",
            "T = A_ps·f_ps + A_s·f_yk, a = T/(0.85·f_ck·b_f), or in the web below the flange",
            "φM_n = 0.90·[C_w·(d_t − a/2) + C_f·(d_t − h_f/2)], d_t is the level of T",
            "ω = T/(b_f·d_p·f_ck), for the web alone with a > h_f, ω_max = 0.36·β_1",
            "M_cr = I/y_b·(7.5·√f_ck + σ_pe), φM_n ≥ 1.2·M_cr",
            "φV_c = 0.85·(0.6·√f_ck + 700·V_u·d_p/M_v)·b_w·d_v, between 2 and 5·√f_ck, in psi",
            "V_u·d_p/M_v ≤ 1, d_v = max(d_p, 0.8·h), φV_n = φV_c + 0.85·A_v·f_yv·d_v/s",
            "a_min = min(50·b_w/f_yv, A_ps·f_pu/(80·f_yv·d_v)·√(d_v/b_w)), s_max = 0.75·h ≤ 24 in",
        ),
        assumptions=(
            "The tendons are bonded and lie in one group.",
            "Stresses are found on the concrete section without the steel.",
            "Compression bars are not counted.",
        ),
        limitations=(
            SCOPE_CODES,
            "For rectangles and T-beams with the flange on top. Unbonded tendons need another tendon stress (18.7.2).",
            "The anchorage zone, the losses and the deflection are not checked.",
            "Near the ends of pretensioned beams the prestress is not yet complete, and V_c is smaller (11.4.3 and 11.4.4).",
        ),
        sources=(
            aci318("18.4", "Allowable stresses of the concrete."),
            aci318("18.5", "Allowable stresses of the tendons."),
            aci318("18.7", "Bending strength."),
            aci318("18.8", "Limits of the steel."),
            aci318("11.4.1", "Shear strength of the concrete."),
            aci318("11.5", "Stirrups."),
        ),
        related=(
            "mechanical/R-7601",
            "mechanical/R-7603",
            "mechanical/R-7604",
            "mechanical/R-7605",
        ),
        formula=_formula,
    )
)
