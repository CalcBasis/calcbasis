"""mechanical/A-4407 — strength and stiffness of beam braces (Aluminum Design Manual 2020)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._adm2020 import ADM_NOTE, FACTORS, METHOD, MODULUS, errata_january, optional_load
from ._en1999 import bad, choice, need, outside, positive

CALC_ID = "mechanical/A-4407"


def _checked(out, v, ctx):
    ratios = []
    for given, needed in (("brace_strength", "required_force"), ("brace_stiffness", "required_stiffness")):
        if v[given] is not None and needed in out:
            if v[given] <= 0.0:
                raise bad(f"{given} must be above zero.", "Leave it out to get the required value alone.")
            ratios.append(out[needed] / v[given])
    if ratios:
        out["utilization"] = max(ratios)
        if out["utilization"] > 1.0:
            ctx.warn("brace_fails", "The brace is not strong or not stiff enough.")
    return out


def _formula(v, ctx):
    safety, resistance = FACTORS["beam_brace"]
    factor = safety if v["method"] == "asd" else 1.0 / resistance
    moment = v["moment"] * 1.0e6
    out = {"safety": factor}
    if v["bracing"] != "torsional":
        why = "Lateral bracing"
        length, depth = need(v, "unbraced_length", why), need(v, "flange_distance", why)
        double = 2.0 if v["curvature"] == "near_inflection" else 1.0
        force, stiff = (0.01, 4.0) if v["bracing"] == "panel" else (0.02, 10.0)
        out["flange_force"] = moment / depth / 1.0e3
        out["required_force"] = force * moment * double / depth / 1.0e3
        out["required_stiffness"] = factor * stiff * moment * double / (length * depth)
        return _checked(out, v, ctx)
    why = "Torsional bracing"
    span, inertia = need(v, "span", why), need(v, "inertia_effective", why)
    count = need(v, "braces", why)
    system = factor * 2.4 * span * moment**2 / (count * v["modulus"] * inertia * v["moment_factor"] ** 2)
    out["required_moment"] = 0.02 * moment / 1.0e6
    out["system_stiffness"] = system / 1.0e6
    needed = system
    if v["web_stiffness"] is not None:
        web = v["web_stiffness"] * 1.0e6
        if web <= system:
            raise outside(
                CALC_ID,
                "the web is too soft: no brace can make up for its distortion.",
                "Add a web stiffener at the brace, or use more braces.",
            )
        needed = system / (1.0 - system / web)
    else:
        ctx.warn("web_taken_as_rigid", "No web stiffness was entered. The web is taken as rigid at the brace.")
    out["required_torsional_stiffness"] = needed / 1.0e6
    ratios = []
    if v["brace_moment"] is not None:
        ratios.append(out["required_moment"] / v["brace_moment"])
    if v["brace_torsional_stiffness"] is not None:
        ratios.append(out["required_torsional_stiffness"] / v["brace_torsional_stiffness"])
    if v["brace_strength"] is not None or v["brace_stiffness"] is not None:
        raise bad(
            "A force and a stiffness in kN/m describe a lateral brace.",
            "Enter brace_moment and brace_torsional_stiffness.",
        )
    if ratios:
        out["utilization"] = max(ratios)
        if out["utilization"] > 1.0:
            ctx.warn("brace_fails", "The brace is not strong or not stiff enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bracing of aluminium beams: strength and stiffness of the braces (US manual 2020)",
        version="1.0.1",
        summary=(
            "Force and stiffness that panel braces, point braces and torsional braces need so that an aluminium I-beam counts "
            "as held sideways, by appendix 6 of the Aluminum Design Manual 2020."
        ),
        keywords=(
            "aluminum beam bracing required strength stiffness ADM appendix 6",
            "lateral brace 0.02 Mr/ho stiffness 10 Mr/(Lbr ho) aluminum",
            "torsional bracing aluminum beam stiffness",
            "铝合金 梁 侧向支撑 刚度 承载力 美标",
            "铝梁 支撑力 点支撑 扭转支撑",
        ),
        inputs=(
            choice(
                "bracing",
                "Kind of brace: panel (holds one brace point against the next), point (holds a point against something "
                "outside the beam) or torsional (stops the section from twisting).",
                "panel",
                "point",
                "torsional",
            ),
            positive("moment", "Largest required moment of the beam beside the brace.", "kN*m", "M_r"),
            positive(
                "unbraced_length", "For lateral braces: unbraced length beside the brace.", "mm", "L_br", required=False
            ),
            positive(
                "flange_distance",
                "For lateral braces: distance between the middles of the flanges.",
                "mm",
                "h_o",
                required=False,
            ),
            choice(
                "curvature",
                "Place of the brace: usual, or near_inflection for the brace closest to the point where the bending changes "
                "sign.",
                "usual",
                "near_inflection",
                default="usual",
                default_reason="Beam that is bent in one direction only.",
            ),
            positive("span", "For torsional braces: span of the beam.", "mm", "L", required=False),
            positive(
                "braces",
                "For torsional braces: number of braces within the span.",
                "1",
                "n_b",
                hard_min=1.0,
                hard_min_exclusive=False,
                whole=True,
                required=False,
            ),
            positive(
                "inertia_effective",
                "For torsional braces: effective second moment of area about the weak axis, I_y for two equal flanges.",
                "mm**4",
                "I_ye",
                required=False,
            ),
            positive(
                "moment_factor",
                "For torsional braces: moment factor C_b (A-3206).",
                "1",
                "C_b",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=3.0,
                default=1.0,
                default_reason="Constant moment, on the safe side.",
            ),
            positive(
                "web_stiffness",
                "For torsional braces: stiffness of the web against distortion, with its stiffener.",
                "kN*m/rad",
                "β_sec",
                required=False,
            ),
            MODULUS,
            METHOD,
            optional_load("brace_strength", "Available strength of a lateral brace.", "kN", "P_b"),
            optional_load("brace_stiffness", "Stiffness of a lateral brace.", "N/mm", "k_b"),
            optional_load("brace_moment", "Available moment of a torsional brace.", "kN*m", "M_b"),
            optional_load("brace_torsional_stiffness", "Stiffness of a torsional brace.", "kN*m/rad", "k_t"),
        ),
        outputs=(
            Output("required_force", "Force that a lateral brace must carry.", "kN", "P_br"),
            Output("required_stiffness", "Stiffness that a lateral brace needs.", "N/mm", "β_br"),
            Output("required_moment", "Moment that a torsional brace must carry.", "kN*m", "M_br"),
            Output("required_torsional_stiffness", "Stiffness that a torsional brace needs.", "kN*m/rad", "β_Tb"),
            Output("utilization", "Required over available value of the brace, the larger one.", "1", "U"),
            Output("system_stiffness", "Stiffness of brace and web together.", "kN*m/rad", "β_T", intermediate=True),
            Output("flange_force", "Force in the flange.", "kN", "F_f", intermediate=True),
            Output("safety", "Factor on the ideal stiffness.", "1", "s", intermediate=True),
        ),
        formulas=(
            "s = 2.00 (asd), 1/0.75 (lrfd); C_d = 1 (usual), 2 (near_inflection)",
            "F_f = M_r/h_o",
            "P_br = 0.01·C_d·F_f, β_br = s·4·M_r·C_d/(L_br·h_o) (panel)",
            "P_br = 0.02·C_d·F_f, β_br = s·10·M_r·C_d/(L_br·h_o) (point)",
            "M_br = 0.02·M_r, β_T = s·2.4·L·M_r²/(n_b·E·I_ye·C_b²) (torsional)",
            "β_Tb = β_T/(1 − β_T/β_sec)",
            "U = max(P_br/P_b, β_br/k_b); max(M_br/M_b, β_Tb/k_t) (torsional)",
        ),
        assumptions=(
            ADM_NOTE,
            "I-section with one or two axes of symmetry, bent in its plane of symmetry, without axial force.",
            "Lateral braces sit near the compressed flange, on a free cantilever end near the flange in tension, and next to a "
            "change of sign near both flanges.",
        ),
        limitations=(
            "The published pages do not define the effective second moment of area or the web stiffness. Enter I_y for "
            "two equal flanges. For other sections take both values from the manual.",
            "For a point brace between others, the unbraced length need not be taken shorter than the one that the beam "
            "could have at this moment.",
            "The joints between brace and beam must carry the brace force as well. Columns are not covered.",
        ),
        sources=(errata_january("Appendix 6, 6.3.1 and 6.3.2", "Panel, point and torsional bracing of beams."),),
        related=("mechanical/A-3206", "mechanical/A-3205", "mechanical/A-4202"),
        formula=_formula,
    )
)
