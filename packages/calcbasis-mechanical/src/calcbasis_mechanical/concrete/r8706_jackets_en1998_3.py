"""mechanical/R-8706 — Concrete, steel and fibre jackets for old members (EN 1998-3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    statics,
)
from ._existing_en import SCOPE_EXISTING, en1998_3

CALC_ID = "mechanical/R-8706"


def _formula(v, ctx):
    kind = v["jacket"]
    needs = {
        "concrete": ("yield_moment", "yield_rotation"),
        "steel": ("height", "jacket_thickness", "strip_width", "strip_spacing", "steel_strength"),
    }.get(kind, ("height", "width", "effective_depth", "jacket_thickness", "fibre_modulus", "tension_strength"))
    if kind == "fibre_wrap":
        needs += ("fibre_strength", "corner_radius", "concrete_strength", "fibre")
    for name in needs:
        if v[name] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a {kind} jacket needs {name}.", hint="Give " + ", ".join(needs) + "."
            )
    old, last = v["shear_strength"], v["ultimate_rotation"]
    if kind == "concrete":
        result = {
            "new_shear_strength": 0.9 * old,
            "new_yield_moment": v["yield_moment"],
            "new_yield_rotation": 1.05 * v["yield_rotation"],
            "new_ultimate_rotation": last,
        }
    else:
        strut, lean = math.radians(v["strut_angle"]), math.radians(v["fibre_angle"])
        reach = 1.0 / math.tan(strut) + 1.0 / math.tan(lean)
        thick = v["jacket_thickness"]
        wide, space = v["strip_width"], v["strip_spacing"]
        if (wide is None) != (space is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: strips need strip_width and strip_spacing.",
                hint="Leave both out for a sheet without gaps.",
            )
        if wide is not None and wide > space * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: strip_width is above strip_spacing.",
                hint="The spacing runs from middle to middle. For a jacket without gaps both are the same.",
            )
        result = {}
        if kind == "steel":
            extra = 0.5 * v["height"] * 2.0 * thick * wide / space * v["steel_strength"] * reach * math.sin(lean)
        else:
            depth, web, stiff = v["effective_depth"], v["width"], v["fibre_modulus"] * 1000.0
            if depth >= v["height"]:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: effective_depth must be below height.",
                    hint="It ends at the centre of the tension bars.",
                )
            lever = 0.9 * depth
            if wide is None:
                wide = space = lever * math.sin(strut + lean) / math.sin(strut)
            cover = math.sqrt(1.5 * (2.0 - wide / space) / (1.0 + wide / 100.0))
            peel = math.sqrt(0.6 * stiff * v["tension_strength"] * cover / thick) / v["debonding_factor"]
            bond = math.sqrt(stiff * thick / math.sqrt(4.0 * 1.8 * v["tension_strength"] * cover))
            k = 1.0 - 2.0 / math.pi
            part = bond * math.sin(lean) / lever
            if part >= 1.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the member is too small for the bond length of these sheets.",
                    hint="Use thinner sheets.",
                )
            if kind == "fibre_wrap":
                corner = v["corner_radius"] / web
                if corner > 0.5:
                    raise CalcError(
                        "invalid_value",
                        f"{CALC_ID}: corner_radius is above half the width.",
                        hint="The radius of the rounded corner is in mm.",
                    )
                bent = peel + max((0.2 + 1.6 * corner) * v["fibre_strength"] - peel, 0.0)
                works = peel * (1.0 - k * part / 2.0) + 0.5 * (bent - peel) * (1.0 - part)
            elif kind == "fibre_u":
                works = peel * (1.0 - k * part)
            else:
                equal = cover / 3.0 / (peel / stiff) * math.sin(lean)
                rigid = lever - bond * math.sin(lean) + equal
                works = peel * rigid / lever * (1.0 - math.sqrt(k * equal / rigid)) ** 2
            if kind == "fibre_sides":
                extra = lever * works * 2.0 * thick * math.sin(lean) / math.sin(strut) * wide / space
            else:
                extra = lever * works * 2.0 * thick * (wide / space) ** 2 * reach * math.sin(lean)
            result |= {"debonding_strength": peel, "bond_length": bond, "fibre_stress": works}
            if kind == "fibre_wrap":
                stop = min(v["fibre_strength"], (0.02 if v["fibre"] == "glass" else 0.015) * stiff)
                share = 2.0 * thick / web
                hold = stop * (1.0 - min(0.5, 0.7 * stop * share / v["concrete_strength"]))
                radius = v["corner_radius"]
                even = max(
                    1.0 - ((web - 2.0 * radius) ** 2 + (v["height"] - 2.0 * radius) ** 2) / (3.0 * web * v["height"]),
                    0.0,
                )
                if v["strip_width"] is None:
                    gain = 25.0 ** (even * share * hold / v["concrete_strength"])
                    result |= {"wrap_confinement": even, "rotation_gain": gain}
                    if last is not None:
                        result["new_ultimate_rotation"] = gain * last
        result |= {"jacket_shear": extra / 1000.0, "new_shear_strength": old + extra / 1000.0}
        if v["crushing_shear"] is not None and result["new_shear_strength"] > v["crushing_shear"]:
            result["new_shear_strength"] = max(v["crushing_shear"], old)
            ctx.warn(
                "web_crushes",
                "The web crushes first, so a thicker jacket does not help. The strength stops at crushing_shear.",
            )
    if v["shear_force"] is not None:
        result["utilization"] = 100.0 * v["shear_force"] / result["new_shear_strength"]
    return {name: value for name, value in result.items() if value is not None}


register(
    Calculation(
        id=CALC_ID,
        name="Concrete, steel and fibre jackets for old members (EN 1998-3)",
        version="1.0.0",
        summary="Shear strength and rotation of an existing concrete member after it gets a concrete jacket, a steel jacket or glued fibre sheets, to EN 1998-3, A.4.",
        keywords=(
            "jacket",
            "jacketing",
            "retrofit",
            "strengthening",
            "FRP",
            "carbon fibre",
            "wrapping",
            "steel straps",
            "concrete jacket",
            "EN 1998-3",
            "Eurocode 8",
            "欧标",
            "加固",
            "外包混凝土",
            "外包钢",
            "碳纤维",
            "抗震加固",
            "纤维布",
        ),
        inputs=(
            Param(
                "jacket",
                "concrete: new concrete with bars all round. steel: corner angles with plates or straps. fibre_wrap: fibre sheets all round. fibre_u: on the sides and the bottom. fibre_sides: on the two sides.",
                kind="choice",
                choices=("concrete", "steel", "fibre_wrap", "fibre_u", "fibre_sides"),
            ),
            positive(
                "shear_strength",
                "Shear strength without the jacket. For a concrete jacket: of the whole new section as if cast in one piece.",
                "kN",
                "V_R",
            ),
            not_negative("shear_force", "Shear to carry.", "kN", "V_E", False),
            positive(
                "ultimate_rotation",
                "Rotation near collapse without the jacket. For a concrete jacket: of the whole new section as if cast in one piece.",
                "rad",
                "θ_u",
                False,
            ),
            positive(
                "yield_moment", "Yield moment of the whole new section, for a concrete jacket.", "kN*m", "M_y", False
            ),
            positive(
                "yield_rotation",
                "Rotation at yield of the whole new section, for a concrete jacket.",
                "rad",
                "θ_y",
                False,
            ),
            positive("height", "Height of the section in the direction of the shear.", "mm", "h", False),
            positive("width", "Width of the section.", "mm", "b_w", False),
            positive("effective_depth", "Effective depth.", "mm", "d", False),
            positive(
                "jacket_thickness", "Thickness of the steel, or of all fibre layers on one side.", "mm", "t_j", False
            ),
            positive("strip_width", "Width of a strap or strip, across its own direction.", "mm", "w_f", False),
            positive(
                "strip_spacing",
                "Distance of the strips from middle to middle. The same as strip_width for a steel plate without gaps.",
                "mm",
                "s_f",
                False,
            ),
            positive("steel_strength", "Design yield strength of the steel jacket.", "MPa", "f_yj", False),
            Param("fibre", "Kind of fibre.", kind="choice", choices=("carbon", "aramid", "glass"), required=False),
            positive("fibre_modulus", "Modulus of the fibre sheet.", "GPa", "E_f", False),
            positive("fibre_strength", "Tensile strength of the fibre sheet.", "MPa", "f_fu", False),
            positive("tension_strength", "Mean tensile strength of the old concrete.", "MPa", "f_ctm", False),
            positive("concrete_strength", "Compressive strength of the old concrete.", "MPa", "f_c", False),
            not_negative("corner_radius", "Radius of the rounded corners.", "mm", "R", False),
            Param(
                "strut_angle",
                "Angle of the struts to the axis of the member.",
                unit="deg",
                symbol="θ",
                default=45.0,
                default_reason="the usual safe value",
                hard_min=21.8,
                hard_max=45.0,
            ),
            Param(
                "fibre_angle",
                "Angle of the straps or fibres to the axis of the member.",
                unit="deg",
                symbol="β",
                default=90.0,
                default_reason="across the member",
                hard_min=45.0,
                hard_max=90.0,
            ),
            Param(
                "debonding_factor",
                "Partial factor for peeling of the fibre sheet.",
                unit="1",
                symbol="γ_fd",
                default=1.5,
                default_reason="recommended value",
                hard_min=1.0,
                hard_max=2.0,
            ),
            positive(
                "crushing_shear",
                "Shear that crushes the web of the old member, for steel and fibre jackets.",
                "kN",
                "V_max",
                False,
            ),
        ),
        outputs=(
            Output("jacket_shear", "Shear that the steel or fibre jacket takes.", "kN", "V_j"),
            Output("new_shear_strength", "Shear strength with the jacket.", "kN", "V_n"),
            Output("utilization", "Shear over this strength.", "percent", "η"),
            Output("new_yield_moment", "Yield moment with the concrete jacket.", "kN*m", "M_n"),
            Output("new_yield_rotation", "Rotation at yield with the concrete jacket.", "rad", "θ_yn"),
            Output("new_ultimate_rotation", "Rotation near collapse with the jacket.", "rad", "θ_un"),
            Output("debonding_strength", "Stress at which the sheet peels off.", "MPa", "f_fdd"),
            Output("bond_length", "Length that the sheet needs for its bond.", "mm", "L_e"),
            Output("fibre_stress", "Stress that counts for the shear.", "MPa", "f_fe"),
            Output("wrap_confinement", "Share of the section that the wrap holds.", "1", "α_f"),
            Output("rotation_gain", "Factor on the ultimate rotation from the wrap.", "1", "k_f"),
        ),
        formulas=(
            "concrete: V_n = 0.9·V_R, M_n = M_y, θ_yn = 1.05·θ_y, θ_un = θ_u",
            "steel: V_j = 0.5·h·(2·t_j·w_f/s_f)·f_yj·(cot θ + cot β)·sin β",
            "z = 0.9·d, k = 1 − 2/π, k_b = √[1.5·(2 − w_f/s_f)/(1 + w_f/100 mm)]",
            "f_fdd = √(0.6·E_f·f_ctm·k_b/t_j)/γ_fd, L_e = √[E_f·t_j/√(4·τ_m)], τ_m = 1.8·f_ctm·k_b",
            "wrap: f_fe = f_fdd·[1 − k·L_e·sin β/(2·z)] + 0.5·(f_R − f_fdd)·[1 − L_e·sin β/z]; f_R = max[f_fdd, (0.2 + 1.6·R/b_w)·f_fu]",
            "U shape: f_fe = f_fdd·[1 − k·L_e·sin β/z]",
            "sides: f_fe = f_fdd·(z_r/z)·[1 − √(k·L_q/z_r)]², L_q = (k_b/3)·(E_f/f_fdd)·sin β, z_r = z − L_e·sin β + L_q",
            "wrap, U shape: V_j = 0.9·d·f_fe·2·t_j·(w_f/s_f)²·(cot θ + cot β)·sin β",
            "sides: V_j = 0.9·d·f_fe·2·t_j·(sin β/sin θ)·w_f/s_f",
            "V_n = V_R + V_j ≤ V_max",
            "sheet without gaps: w_f = s_f = 0.9·d·sin(θ + β)/sin θ",
            "wrap without gaps: k_f = 25^(α_f·ρ_f·f_h/f_c), ρ_f = 2·t_j/b_w, f_h = f_m·(1 − 0.7·f_m·ρ_f/f_c), f_m = min(f_fu, ε_uf·E_f)",
            "α_f = 1 − [(b_w − 2·R)² + (h − 2·R)²]/(3·b_w·h), ε_uf = 0.015 (carbon, aramid) or 0.02 (glass)",
        ),
        assumptions=(
            "Only half of the yield strength of the steel jacket counts, so that it keeps the cracks small.",
            "The fibres run around the member at the angle β, and the same jacket is on both sides.",
        ),
        limitations=(
            SCOPE_EXISTING,
            "Work out V_R, θ_u and V_max with the pages for existing members, without the factor γ_el, and apply that factor to the new strength and rotation.",
            "The standard prints the confinement term of the wrap as α·ρ_f·f_f,e, a stress. The page divides it by f_c, as in the term for the links, because the exponent must be a plain number.",
            "The factor 1 − 0.7·f_m·ρ_f/f_c is not taken below 0.5, a limit of this page. A wrap that heavy needs its own check.",
            "For the rotation gain the wrap must reach far enough from the end that the old part beside it does not yield first, A.4.4.3 (7).",
            "The rotation gain is only given for a sheet without gaps.",
            "Clamping of short laps by a jacket, and round columns, are not part of this page.",
        ),
        sources=(
            en1998_3("A.4.1 to A.4.4, Expressions (A.17) to (A.31), (A.35) and (A.36)", "Jackets."),
            statics,
        ),
        related=(
            "mechanical/R-8705",
            "mechanical/R-9603",
        ),
        formula=_formula,
    )
)
