"""mechanical/C-1210 — Strength of broken rock: Hoek-Brown (FHWA GEC 5)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec5, not_negative, positive, statics

CALC_ID = "mechanical/C-1210"
SCOPE = "The criterion of 1988 as printed in GEC 5, with the exponent 0.5. Later versions of the criterion have other exponents and take the damage by blasting into account."


def _formula(v, ctx):
    strength, m, s = 1000.0 * v["core_strength"], v["m_factor"], v["s_factor"]  # kPa
    normal, side = v["normal_stress"], v["confining_stress"]
    if normal is None and side is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: no stress is given.",
            hint="Give normal_stress for the shear strength, confining_stress for the triaxial strength, or both.",
        )
    result = {
        "mass_strength": strength * math.sqrt(s) / 1000.0,
        "tension_strength": strength * (math.sqrt(m**2 + 4.0 * s) - m) / 2.0,
    }
    if normal is not None:
        h = 1.0 + 16.0 * (m * normal + s * strength) / (3.0 * m**2 * strength)
        if h <= 1.0 + 1e-12:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: rock with s = 0 has no strength without normal stress.",
                hint="Give a normal_stress above zero.",
            )
        turn = math.radians(30.0) + math.asin(h**-1.5) / 3.0
        phi = math.atan(1.0 / math.sqrt(4.0 * h * math.cos(turn) ** 2 - 1.0))
        shear = (1.0 / math.tan(phi) - math.cos(phi)) * m * strength / 8.0
        result |= {
            "shear_strength": shear,
            "friction_angle": math.degrees(phi),
            "cohesion": shear - normal * math.tan(phi),
        }
        if normal > strength:
            ctx.warn(
                "high_stress",
                "The normal stress is above the strength of the rock core. The criterion is not meant for that.",
            )
    if side is not None:
        result["major_stress"] = side + math.sqrt(m * strength * side + s * strength**2)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Strength of broken rock: Hoek-Brown (FHWA GEC 5)",
        version="1.0.0",
        summary="Shear strength of a fractured rock mass from the Hoek-Brown criterion, with the friction angle and the cohesion that hold at one normal stress, and the largest principal stress at failure, to FHWA GEC 5, 6.5.3.3.",
        keywords=(
            "裂缝很多的岩石",
            "破碎岩石强度",
            "rock with many cracks",
            "Hoek-Brown",
            "rock mass strength",
            "fractured rock",
            "shear strength of rock",
            "instantaneous friction angle",
            "instantaneous cohesion",
            "RMR",
            "rock slope",
            "triaxial strength",
            "岩体强度",
            "霍克布朗",
            "破碎岩体",
            "抗剪强度",
            "瞬时内摩擦角",
            "瞬时黏聚力",
            "岩体质量",
            "GEC 5",
        ),
        inputs=(
            positive("core_strength", "Uniaxial compressive strength of the intact rock.", "MPa", "σ_c"),
            Param(
                "m_factor",
                "Constant m of the rock mass, from the kind of rock and its quality (GEC 5, Table 45).",
                unit="1",
                symbol="m",
                hard_min=0.0001,
                hard_max=40.0,
            ),
            Param(
                "s_factor",
                "Constant s of the rock mass, from its quality: 1 for intact rock, 0 for crushed rock (GEC 5, Table 45).",
                unit="1",
                symbol="s",
                hard_min=0.0,
                hard_max=1.0,
            ),
            not_negative("normal_stress", "Effective normal stress on the sliding plane.", "kPa", "σ'", False),
            not_negative("confining_stress", "Effective minor principal stress.", "kPa", "σ_3", False),
        ),
        outputs=(
            Output("shear_strength", "Shear strength on the plane.", "kPa", "τ"),
            Output("friction_angle", "Friction angle that holds at this normal stress.", "deg", "φ_i"),
            Output("cohesion", "Cohesion that holds at this normal stress.", "kPa", "c_i"),
            Output("major_stress", "Major principal stress at failure.", "kPa", "σ_1"),
            Output("mass_strength", "Uniaxial compressive strength of the rock mass.", "MPa", "σ_m"),
            Output("tension_strength", "Tensile strength of the rock mass, as a positive number.", "kPa", "σ_t"),
        ),
        formulas=(
            "h = 1 + 16·(m·σ' + s·σ_c)/(3·m²·σ_c)",
            "φ_i = atan(1/√(4·h·cos²(30° + asin(h^(−1.5))/3) − 1))",
            "τ = (cot φ_i − cos φ_i)·m·σ_c/8",
            "c_i = τ − σ'·tan φ_i",
            "σ_1 = σ_3 + √(m·σ_c·σ_3 + s·σ_c²)",
            "σ_m = σ_c·√s, σ_t = σ_c·(√(m² + 4·s) − m)/2",
        ),
        assumptions=(
            "The rock mass is broken so evenly that it has the same strength in all directions.",
            "The stresses are effective stresses: water pressure is already taken off.",
        ),
        limitations=(
            SCOPE,
            "Not for rock with one or two clear sets of joints: check sliding on the joints instead.",
            "φ_i and c_i hold only near the given normal stress. Work out new values for each part of a sliding surface.",
            "m and s are not worked out here. Table 45 of GEC 5 gives them from the kind of rock and the rock mass rating.",
            "The table ends at a rating of 3; very weak rock behaves like soil.",
        ),
        sources=(
            gec5("6.5.3.3, Equations 88 to 90", "Strength of fractured rock."),
            statics,
        ),
        related=(
            "mechanical/C-2306",
            "mechanical/C-6305",
        ),
        formula=_formula,
    )
)
