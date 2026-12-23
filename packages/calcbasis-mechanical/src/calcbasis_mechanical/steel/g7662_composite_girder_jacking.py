"""mechanical/G-7662 — jacking limit and rotation per heat for the lower flange of a composite girder, after FHWA-IF-99-004, chapter 7."""

from __future__ import annotations

from math import ceil, degrees, radians, sin

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7662"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    slender = v["depth"] / v["web_thickness"]
    plastic = v["yield_strength"] * v["flange_width"] ** 2 * v["flange_thickness"] / 4.0 / 1e6
    share = min(1.0, slender / 1e4 * (15.0 + 2.75 * slender))
    arm = v["moment_per_force"]
    if arm is None:
        if v["span"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the link between jacking force and moment is missing. No result is returned.",
                hint="Enter moment_per_force from an elastic analysis, or span for a simple span with the jack in the middle.",
            )
        arm = v["span"] / 4.0
    limit = v["flange_ratio"] * plastic
    locked = v["residual_moment"]
    flange = limit - (locked if locked is not None else 0.0)
    if flange <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the residual moment alone reaches the limit of the flange. No result is returned.",
            hint="Make the first heats without jacks, or check the residual moment.",
        )
    applied = flange / share
    ratio = flange / plastic
    stiffness = (slender / 46.0) ** 2
    basic = 0.0147 * sin(radians(v["vee_angle"]) / 3.0)
    rotation = stiffness * (0.6 + 2.0 * ratio) * basic
    out = {
        "jacking_force": applied / arm,
        "jacking_moment": applied,
        "flange_moment": flange,
        "plastic_moment": plastic,
        "distribution_factor": share,
        "stiffness_factor": stiffness,
        "rotation": degrees(rotation),
        "rotation_mrad": 1000.0 * rotation,
    }
    if locked is None:
        out["first_heats_force"] = 0.5 * applied / arm
        ctx.warn(
            "residual_moment_unknown", "Without the residual moment the first two heats take half the jacking force."
        )
    if v["damage_angle"] is not None:
        heats = radians(v["damage_angle"]) / rotation
        out["heats"] = float(ceil(heats - 1e-9))
    if not 31.0 <= slender <= 55.0:
        ctx.warn("outside_tested_range", "The web factors come from girders with a depth of 31 to 55 web thicknesses.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Jacking force limit for heat straightening a composite girder flange",
        version="1.0.0",
        summary="Largest jacking force on the bent lower flange of a composite girder, with the part that the web carries to the deck, and the rotation of one heat.",
        keywords=(
            "heat straightening composite girder jacking force",
            "impact damaged bottom flange repair jacking limit",
            "web stiffness reduction factor lower flange",
            "residual moment impact girder one third plastic moment",
            "组合梁 下翼缘 撞击 热矫正 顶推力",
            "车辆撞击 钢梁 修复 千斤顶",
            "热矫正 顶推力 限值",
        ),
        inputs=(
            Param("depth", "Depth of the girder.", unit="mm", symbol="d", **_POS),
            Param("web_thickness", "Thickness of the web.", unit="mm", symbol="t_w", **_POS),
            Param("flange_width", "Width of the lower flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of the lower flange.", unit="mm", symbol="t_f", **_POS),
            Param("yield_strength", "Yield strength of the steel.", unit="MPa", symbol="F_y", **_POS),
            Param("vee_angle", "Angle of the vee heat.", unit="deg", symbol="θ", hard_max=60.0, **_POS),
            Param(
                "flange_ratio",
                "Largest moment in the flange over its plastic moment.",
                unit="1",
                symbol="k_f",
                default=0.3333333333333333,
                default_reason="Limit of the manual for composite girders.",
                hard_max=0.3333333333333333,
                **_POS,
            ),
            Param(
                "residual_moment",
                "Residual moment in the flange at the damage, counted positive when it adds to the jacking moment. Leave empty when unknown.",
                unit="kN*m",
                symbol="M_r",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "moment_per_force",
                "Moment at the damage per unit of jacking force, from an elastic analysis of the flange between its diaphragms.",
                unit="m",
                symbol="j",
                required=False,
                **_POS,
            ),
            Param(
                "span",
                "Span of the flange as a simple beam with the jack in the middle. Used without moment_per_force.",
                unit="m",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param(
                "damage_angle",
                "Damage angle to remove at this place.",
                unit="deg",
                symbol="φ_d",
                required=False,
                hard_max=90.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("jacking_force", "Largest jacking force.", "kN", "P_j"),
            Output(
                "first_heats_force",
                "Jacking force for the first two heats when the residual moment is unknown.",
                "kN",
                "P_1",
            ),
            Output("rotation", "Expected rotation of one heat at the largest force.", "deg", "φ_c"),
            Output("rotation_mrad", "Expected rotation of one heat in milliradians.", "1", "φ_m"),
            Output("heats", "Number of heats at the largest force, rounded up.", "1", "n"),
            Output(
                "jacking_moment",
                "Moment of the jacking force as if the flange stood alone.",
                "kN*m",
                "M_j",
                intermediate=True,
            ),
            Output("flange_moment", "Part of the moment that acts in the flange.", "kN*m", "M_f", intermediate=True),
            Output(
                "plastic_moment",
                "Plastic moment of the flange about its strong axis.",
                "kN*m",
                "M_p",
                intermediate=True,
            ),
            Output(
                "distribution_factor",
                "Share of the jacking moment that acts in the flange.",
                "1",
                "γ",
                intermediate=True,
            ),
            Output("stiffness_factor", "Factor for the stiffness of the web.", "1", "F_a", intermediate=True),
        ),
        formulas=(
            "M_p = F_y·b_f²·t_f/4",
            "γ = (d/t_w)·(15 + 2.75·d/t_w)/10000 ≤ 1",
            "M_f = k_f·M_p − M_r; M_j = M_f/γ",
            "P_j = M_j/j; j = L/4 without an analysis",
            "P_1 = P_j/2 (first two heats, residual moment unknown)",
            "φ_c = (d/(46·t_w))²·(0.6 + 2·M_f/M_p)·0.0147·sin(θ/3)",
            "n = φ_d/φ_c, rounded up",
        ),
        assumptions=(
            "The deck holds the upper flange. The web gets a line heat together with each vee heat in the flange.",
            "Heating at 650 °C. The flange never takes more than the whole jacking moment.",
        ),
        limitations=(
            "The web factors are curve fits to three girders and are rough outside them.",
            "Diaphragms next to the damage must be loosened or modelled in the elastic analysis.",
            "Too much jacking can crack the heated flange. Use jacks with a gauge.",
            "The manual advises against straightening the same place more than twice.",
            "The manual is from 1998. Check the current rules of the bridge owner and of AASHTO for heat straightening.",
        ),
        sources=(fhwa("heat_straightening", "Chapter 7", "Equations 7.1 to 7.25 with Example 7.1."),),
        related=(
            "mechanical/G-7661",
            "mechanical/G-7663",
            "mechanical/G-7660",
        ),
        formula=_formula,
    )
)
