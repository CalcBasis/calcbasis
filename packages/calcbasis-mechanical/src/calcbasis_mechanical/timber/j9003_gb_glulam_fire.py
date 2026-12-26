"""mechanical/J-9003 — glulam beam or column in fire (GB/T 50708)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GLU_SCOPE, gb50708, glu_beam, glu_column, missing, scope_error

CALC_ID = "mechanical/J-9003"


_STRONG, _BUCKLE, _STIFF = 1.36, 1.22, 1.05  # 7.1.5


def _formula(v, ctx):
    load, moment, time = v["force"], v["moment"], v["time"]
    if load == 0.0 and moment == 0.0:
        raise missing(CALC_ID, "there is no load.", "Give moment or force.")
    rate = 1.2 * v["charring_rate"] / time**0.187
    char = rate * time
    width, depth = v["width"] - 2.0 * char, v["depth"] - (1.0 if v["exposure"] == "three" else 2.0) * char
    if width <= 0.0 or depth <= 0.0:
        raise scope_error(CALC_ID, "the fire leaves no section.", "Use a larger section or a protection.")
    out = {
        "effective_rate": rate,
        "char_depth": char,
        "residual_width": width,
        "residual_depth": depth,
        "residual_modulus": width * depth**2 / 6.0,
    }
    lengths = [v["effective_length_depth"], v["effective_length_width"]]
    held = v["lateral_length"] is None and lengths == [None, None]
    if not held and v["modulus"] is None:
        raise missing(CALC_ID, "the checks of stability need modulus.", "Give the modulus of elasticity.")
    stiff = _STIFF * v["modulus"] if v["modulus"] is not None else 0.0
    bending = pushing = 0.0
    room = 1.0
    if load > 0.0:
        if v["compressive_strength_k"] is None:
            raise missing(CALC_ID, "a compressed member needs compressive_strength_k.", "Take it from Annex B.")
        strength, stress = _STRONG * v["compressive_strength_k"], 1000.0 * load / (width * depth)
        phi = 1.0
        for length, side in zip(lengths, (depth, width), strict=True):
            if length is not None:
                critical, factor = glu_column(CALC_ID, 1000.0 * length / side, stiff, strength, _BUCKLE)
                phi = min(phi, factor)
                if side is depth:
                    room = 1.0 - stress / critical
        pushing = stress / (phi * strength)
        out |= {"compression_stress": stress, "compression_limit": phi * strength, "column_factor": phi}
    if moment > 0.0:
        if v["bending_strength_k"] is None:
            raise missing(CALC_ID, "a bent member needs bending_strength_k.", "Take it from Annex B.")
        if room <= 0.0:
            raise scope_error(CALC_ID, "the member buckles in the fire.", "Use a larger section or hold it closer.")
        strength, stress, tip = _STRONG * v["bending_strength_k"], 1e6 * moment / out["residual_modulus"], 1.0
        if v["lateral_length"] is not None:
            tip = glu_beam(CALC_ID, 1000.0 * v["lateral_length"], depth, width, stiff, strength, _BUCKLE)[2]
        limit = min(v["volume_factor"], tip) * strength
        bending = stress / (limit * room)
        out |= {"bending_stress": stress, "bending_limit": limit, "beam_factor": tip}
    use = pushing**2 + bending if moment > 0.0 else pushing
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The member does not last as long as required.")
    return {"utilization": use} | out


register(
    Calculation(
        id=CALC_ID,
        name="Glulam beam or column in fire (GB/T 50708)",
        version="1.0.0",
        summary="Takes the char off a glulam section with fire on three or four sides and checks bending, compression and stability of the rest with the raised strengths for fire.",
        keywords=(
            "fire resistance",
            "charring rate",
            "residual section",
            "炭化速率",
            "剩余截面",
            "耐火极限",
            "抗火",
            "防火设计",
            "GB/T 50708",
            "glulam",
            "glued laminated timber",
            "胶合木",
            "木结构",
        ),
        inputs=(
            Param(
                "time",
                "Required fire resistance.",
                unit="h",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "exposure",
                "three: both sides and the bottom. four: all sides.",
                kind="choice",
                choices=("three", "four"),
                required=False,
                default="three",
                default_reason="beam under a floor",
            ),
            Param(
                "moment",
                "Moment from characteristic loads.",
                unit="kN*m",
                symbol="M",
                required=False,
                default=0.0,
                default_reason="no moment",
                hard_min=0.0,
            ),
            Param(
                "force",
                "Compression from characteristic loads.",
                unit="kN",
                symbol="N",
                required=False,
                default=0.0,
                default_reason="no axial load",
                hard_min=0.0,
            ),
            Param(
                "bending_strength_k",
                "Characteristic bending strength from Annex B.",
                unit="MPa",
                symbol="f_mk",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressive_strength_k",
                "Characteristic compressive strength from Annex B.",
                unit="MPa",
                symbol="f_ck",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Modulus of elasticity. Needed for stability.",
                unit="MPa",
                symbol="E",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume_factor",
                "Factor for the size before the fire, from mechanical/J-5007.",
                symbol="k_v",
                required=False,
                default=1.0,
                default_reason="depth up to 300 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "lateral_length",
                "Effective length for tipping sideways from Table 5.1.4, for example 1.63·l_u + 3·h for an even load on a simple beam held at distances l_u of at least 7·h. Leave it out for a beam that is held all along.",
                unit="m",
                symbol="l_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_length_depth",
                "Effective length for buckling in the direction of the depth.",
                unit="m",
                symbol="l_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_length_width",
                "Effective length for buckling in the direction of the width.",
                unit="m",
                symbol="l_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "charring_rate",
                "Nominal rate of charring over one hour.",
                unit="mm/h",
                symbol="β_n",
                required=False,
                default=38.0,
                default_reason="softwood",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("effective_rate", "Effective rate of charring.", "mm/h", "β_e"),
            Output("char_depth", "Effective depth of char.", "mm", "T"),
            Output("residual_width", "Width that is left.", "mm", "b_t"),
            Output("residual_depth", "Depth that is left.", "mm", "h_t"),
            Output("residual_modulus", "Section modulus that is left.", "mm**3", "W_t"),
            Output("bending_stress", "Bending stress in the rest.", "MPa", "σ_m"),
            Output("bending_limit", "Bending strength in fire with the factors for size and tipping.", "MPa", "f_m,fi"),
            Output("compression_stress", "Compressive stress in the rest.", "MPa", "σ_c"),
            Output("compression_limit", "Compressive strength in fire with the stability factor.", "MPa", "f_c,fi"),
            Output("beam_factor", "Factor for tipping in fire.", "1", "φ_l"),
            Output("column_factor", "Stability factor in fire.", "1", "φ"),
        ),
        formulas=(
            "β_e = 1.2·β_n/t^0.187, T = β_e·t",
            "b_t = b - 2·T, h_t = h - T (three sides), h - 2·T (four)",
            "f_m,fi = min(k_v, φ_l)·1.36·f_mk, f_c,fi = φ·1.36·f_ck",
            "f_mE = 1.22·0.67·(1.05·E)/λ², f_cE = 1.22·0.47·(1.05·E)/(l_0/b)²",
            "U = (σ_c/f_c,fi)² + σ_m/(f_m,fi·(1 - σ_c/f_cEx)) (both loads)",
        ),
        assumptions=(
            "Bare glulam in the standard fire. The factor 1.2 covers the round corners and the hot layer below the char.",
            "The factor of 1.22 raises the critical stresses f_mE and f_cE, as in the American report the clause was taken from. Loads count with their characteristic values, without partial factors.",
        ),
        limitations=(
            GLU_SCOPE,
            "Fire resistance up to 2 h. The outer layers must be changed for it as 7.2.1 asks: one or two core layers on the stretched side become layers of the outer grade.",
            "The effective lengths may grow in the fire when bracing burns away.",
            "Joints need a protection of their own. GB 50005-2017 gives the same char and the same factor of 1.36, but other rules for stability: mechanical/J-9001 and mechanical/J-9002.",
        ),
        sources=(gb50708("7.1.2 to 7.1.6", "Equation 7.1.4 and Tables 7.1.4 and 7.1.6."),),
        related=(
            "mechanical/J-9001",
            "mechanical/J-9002",
            "mechanical/J-5007",
            "mechanical/J-9013",
        ),
        formula=_formula,
    )
)
