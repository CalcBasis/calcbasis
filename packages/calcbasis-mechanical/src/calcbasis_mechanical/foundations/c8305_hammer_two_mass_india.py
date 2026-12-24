"""mechanical/C-8305 — Hammer foundation as two masses (IS 2974 Part 2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is2974_2, positive

CALC_ID = "mechanical/C-8305"
SCOPE = "Follows IS 2974 (Part 2):1980 with Amendment 1 of 1984. Use the values of the maker of the machine first."
_G = 9.80665
# mass of the tup up to, in t: amplitude of block and anvil in mm
_LIMITS = ((1.0, 1.0, 1.0), (3.0, 1.5, 2.0), (math.inf, 2.0, 3.0))
_THICK = ((1.0, 1.0), (2.0, 1.25), (4.0, 1.75), (6.0, 2.25), (math.inf, 2.5))


def _formula(v, ctx):
    tup, anvil, block = v["tup_mass"], v["anvil_mass"], v["block_mass"]
    if v["impact_speed"] is not None:
        speed = v["impact_speed"]
    elif v["drop"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give drop or impact_speed.",
            hint="For a double acting hammer give drop, steam_pressure and piston_area.",
        )
    elif (v["steam_pressure"] is None) != (v["piston_area"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a double acting hammer needs steam_pressure and piston_area.",
            hint="Leave both out for free fall.",
        )
    elif v["steam_pressure"] is None:
        speed = math.sqrt(2.0 * _G * v["drop"])
    else:
        speed = 0.65 * math.sqrt(2.0 * _G * v["drop"] * (1.0 + v["steam_pressure"] * v["piston_area"] / (tup * _G)))
    area = v["base_area"]
    ways = [v["ground_stiffness"], None if v["subgrade_modulus"] is None else v["subgrade_modulus"] * area]
    if v["shear_modulus"] is not None:
        ways.append(7.6 * math.sqrt(area / math.pi) * v["shear_modulus"] * 1000.0)
    ways = [w for w in ways if w is not None]
    if len(ways) != 1:
        raise CalcError(
            "missing_input" if not ways else "invalid_value",
            f"{CALC_ID}: give exactly one of ground_stiffness, subgrade_modulus and shear_modulus.",
            hint="Each of them gives the stiffness of the ground.",
        )
    k2 = ways[0]
    if v["support_stiffness"] is not None:
        k2 = k2 * v["support_stiffness"] / (k2 + v["support_stiffness"])
    k1 = v["pad_modulus"] * 1000.0 * v["anvil_area"] / (v["pad_thickness"] / 1000.0)
    bounce = 1.0 + v["restitution"]
    after = speed * bounce / (1.0 + anvil / tup)
    pad, soil, beta = k1 / anvil, k2 / (anvil + block), anvil / block
    total = (pad + soil) * (1.0 + beta)
    root = math.sqrt(total**2 - 4.0 * (1.0 + beta) * pad * soil)
    high, low = (total + root) / 2.0, (total - root) / 2.0
    w1, w2, gap = math.sqrt(high), math.sqrt(low), high - low
    anvil_move = abs(pad - high) / (gap * w2) * after
    block_move = abs((pad - low) * (pad - high)) / (pad * gap * w2) * after
    both_anvil = anvil_move + abs(pad - low) / (gap * w1) * after
    both_block = block_move * (1.0 + w2 / w1)
    squeeze = anvil * _G / k1 + after / math.sqrt(pad)
    push = k1 * squeeze / v["anvil_area"]
    down = after * bounce / (1.0 + block / anvil) / math.sqrt(soil)
    pressure = (_G * (anvil + block) + k2 * down) / area
    single = speed * bounce / (1.0 + (anvil + block) / tup) / math.sqrt(soil)
    allowed_block, allowed_anvil = next((b, a) for top, b, a in _LIMITS if tup <= top * (1.0 + 1e-9))
    turn = 2.0 * math.pi
    result = {
        "lower_frequency": w2 / turn,
        "higher_frequency": w1 / turn,
        "anvil_displacement": anvil_move * 1e3,
        "block_displacement": block_move * 1e3,
        "anvil_displacement_both": both_anvil * 1e3,
        "block_displacement_both": both_block * 1e3,
        "single_mass_displacement": single * 1e3,
        "anvil_utilization": 100.0 * anvil_move * 1e3 / allowed_anvil,
        "block_utilization": 100.0 * max(block_move, single) * 1e3 / allowed_block,
        "anvil_limit": allowed_anvil,
        "block_limit": allowed_block,
        "impact_speed_used": speed,
        "anvil_speed": after,
        "pad_deflection": squeeze * 1e3,
        "pad_stress": push / 1e3,
        "soil_pressure": pressure,
        "pad_stiffness": k1,
        "ground_stiffness_used": k2,
        "block_ratio": block / anvil,
        "least_block_thickness": next(t for top, t in _THICK if tup <= top * (1.0 + 1e-9)),
    }
    if v["allowable_pressure"] is not None:
        result["pressure_utilization"] = 100.0 * pressure / (0.8 * v["allowable_pressure"])
        if result["pressure_utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", "The pressure on the soil is above 80 % of the allowable pressure (4.2.2).")
    if v["pad_strength"] is not None:
        result["pad_utilization"] = 100.0 * push / 1e3 / v["pad_strength"]
        if result["pad_utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("pad_overloaded", "The stress in the pad is above its allowed stress.")
    for part in ("anvil", "block"):
        if result[f"{part}_utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                f"{part}_moves_too_much",
                f"The {part} moves {result[f'{part}_utilization']:.4g} % of the limit of the standard.",
            )
    if block < 3.0 * anvil * (1.0 - 1e-9):
        ctx.warn(
            "light_block",
            "The block should have at least 3 times the mass of the anvil, and 4 to 6 times on clay or sand.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Hammer foundation as two masses (IS 2974 Part 2)",
        version="1.0.0",
        summary="Natural frequencies and movements of anvil and foundation block of a hammer, stress in the pad and in the soil, and sizes of the block, to IS 2974 (Part 2):1980.",
        keywords=(
            "锤击后砧座和基础的位移",
            "anvil and block move after a hammer blow",
            "hammer foundation",
            "two-mass system",
            "anvil",
            "coefficient of restitution",
            "elastic pad",
            "drop hammer",
            "impact",
            "IS 2974",
            "Indian standard",
            "锻锤基础",
            "双质量体系",
            "砧座",
            "恢复系数",
            "冲击机器基础",
            "印度规范",
            "弹性垫",
        ),
        inputs=(
            positive("tup_mass", "Mass of the falling tup.", "t", "m_t"),
            positive("anvil_mass", "Mass of the anvil. With the frame when it stands on the anvil.", "t", "m_a"),
            positive(
                "block_mass", "Mass of the foundation block. With the frame when it stands on the block.", "t", "m_b"
            ),
            positive("drop", "Height of fall or stroke.", "m", "h", False),
            positive("steam_pressure", "Pressure on the piston of a double acting hammer.", "kPa", "p", False),
            positive("piston_area", "Area of the piston.", "m**2", "A_p", False),
            positive("impact_speed", "Speed at impact when it is known.", "m/s", "v_g", False),
            Param(
                "restitution",
                "Coefficient of restitution of the blow.",
                unit="1",
                symbol="e",
                default=0.6,
                default_reason="upper value of the standard",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("anvil_area", "Area of the bottom of the anvil.", "m**2", "A_a"),
            positive("pad_modulus", "Elastic modulus of the pad.", "MPa", "E_1"),
            positive("pad_thickness", "Thickness of the pad.", "mm", "t_1"),
            positive("base_area", "Area of the base of the block.", "m**2", "A_b"),
            positive("ground_stiffness", "Stiffness of the ground from tests.", "kN/m", "k_s", False),
            positive(
                "subgrade_modulus", "Coefficient of elastic uniform compression of the soil.", "kN/m**3", "C_u", False
            ),
            positive("shear_modulus", "Dynamic shear modulus of the soil.", "MPa", "G", False),
            positive(
                "support_stiffness",
                "Stiffness of springs or short bearing piles between block and soil, for piles n·E_p·A_p/l.",
                "kN/m",
                "k_p",
                False,
            ),
            positive("pad_strength", "Allowed stress of the pad.", "MPa", "σ_pa", False),
            positive("allowable_pressure", "Allowable bearing pressure for static load.", "kPa", "p_a", False),
        ),
        outputs=(
            Output("lower_frequency", "Lower natural frequency.", "Hz", "f_n2"),
            Output("higher_frequency", "Higher natural frequency.", "Hz", "f_n1"),
            Output("anvil_displacement", "Amplitude of the anvil in the lower mode.", "mm", "a_a"),
            Output("block_displacement", "Amplitude of the block in the lower mode.", "mm", "a_b"),
            Output("anvil_displacement_both", "Amplitude of the anvil with both modes added.", "mm", "a_a2"),
            Output("block_displacement_both", "Amplitude of the block with both modes added.", "mm", "a_b2"),
            Output("single_mass_displacement", "Amplitude when anvil and block move as one.", "mm", "δ_s"),
            Output("anvil_utilization", "Movement of the anvil over its limit.", "percent", "η_a"),
            Output("block_utilization", "Larger movement of the block over its limit.", "percent", "η_b"),
            Output("anvil_limit", "Allowed movement of the anvil.", "mm", "a_alim"),
            Output("block_limit", "Allowed movement of the block.", "mm", "a_blim"),
            Output("impact_speed_used", "Speed of the tup at impact.", "m/s", "V_t"),
            Output("anvil_speed", "Speed of the anvil after the blow.", "m/s", "V_1"),
            Output("pad_deflection", "Deflection of the pad with its static part.", "mm", "δ_1"),
            Output("pad_stress", "Stress in the pad.", "MPa", "σ_1"),
            Output("pad_utilization", "Stress in the pad over the allowed one.", "percent", "η_1"),
            Output("soil_pressure", "Pressure below the block with the blow.", "kPa", "σ_2"),
            Output("pressure_utilization", "Pressure over 80 % of the allowable one.", "percent", "η_2"),
            Output("pad_stiffness", "Stiffness of the pad.", "kN/m", "k_1"),
            Output("ground_stiffness_used", "Stiffness below the block.", "kN/m", "k_2"),
            Output("block_ratio", "Mass of the block over that of the anvil.", "1", "r_b"),
            Output("least_block_thickness", "Least thickness of the block below the anvil.", "m", "h_min"),
        ),
        formulas=(
            "V_t = √(2·g·h), double acting: V_t = 0.65·√(2·g·h·(m_t·g + p·A_p)/(m_t·g))",
            "V_1 = V_t·(1 + e)/(1 + m_a/m_t)",
            "k_1 = E_1·A_a/t_1",
            "k_s = C_u·A_b, or k_s = 7.6·G·r with r = √(A_b/π)",
            "k_2 = k_s, with springs or piles k_2 = k_p·k_s/(k_p + k_s)",
            "ω_a² = k_1/m_a, ω_b² = k_2/(m_a + m_b), β = m_a/m_b",
            "ω⁴ − (ω_a² + ω_b²)·(1 + β)·ω² + (1 + β)·ω_a²·ω_b² = 0, roots ω_1 > ω_2, f = ω/(2·π)",
            "a_a = |ω_a² − ω_1²|/((ω_1² − ω_2²)·ω_2)·V_1",
            "a_b = |(ω_a² − ω_2²)·(ω_a² − ω_1²)|/(ω_a²·(ω_1² − ω_2²)·ω_2)·V_1",
            "a_a2 = a_a + |ω_a² − ω_2²|/((ω_1² − ω_2²)·ω_1)·V_1, a_b2 = a_b·(1 + ω_2/ω_1)",
            "δ_1 = m_a·g/k_1 + V_1/ω_a, σ_1 = k_1·δ_1/A_a",
            "σ_2 = (g·(m_a + m_b) + k_2·V_1·(1 + e)/((1 + m_b/m_a)·ω_b))/A_b",
            "δ_s = V_t·(1 + e)/((1 + (m_a + m_b)/m_t)·ω_b)",
        ),
        assumptions=(
            "Anvil and block are rigid and move only up and down on springs without damping.",
            "Limits by the mass of the tup: up to 1 t 1 mm for block and anvil, up to 3 t 1.5 and 2 mm, above 2 and 3 mm (the lower end of 3 to 4 mm).",
        ),
        limitations=(
            SCOPE,
            "The standard numbers the movements a_1 and a_2 the other way round than the masses in its Figure 3. The exact solution shows that a_1 belongs to the block and a_2 to the anvil.",
            "The standard takes only the lower mode. The values with both modes are given to compare.",
            "The standard asks for a frequency of the foundation well away from the rate of the blows. Below 150 blows a minute this is not needed.",
            "Damping in soil and pad is left out, which makes the movements larger.",
        ),
        sources=(
            is2974_2("4.2 to 4.5 and Appendix A", "Limits, sizes and the two-mass system for hammer foundations."),
        ),
        related=(
            "mechanical/C-8301",
            "mechanical/C-8302",
            "mechanical/C-8501",
        ),
        formula=_formula,
    )
)
