"""mechanical/C-8109 — Block foundation of a reciprocating machine (IS 2974 Part 1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is2974_1, not_negative, positive, zero
from ._machine import SPEED, angular

CALC_ID = "mechanical/C-8109"
SCOPE = "Follows IS 2974 (Part 1):1982, Appendix B, for a block on soil springs. Use the values of the maker of the machine first."


def _roots(ratio, fz, f1, f2, fx, offset):
    """The three natural frequencies squared when the centre of gravity stands off the centre of the base (B-2.3)."""
    c3, c2 = -ratio, ratio * (fz + f1 + f2) + offset * fz
    c1 = -ratio * (fz * f1 + fz * f2 + f1 * f2) - offset * fz * fx
    c0 = ratio * fz * f1 * f2
    shift = -c2 / (3.0 * c3)
    p = (3.0 * c3 * c1 - c2 * c2) / (3.0 * c3 * c3)
    q = (2.0 * c2**3 - 9.0 * c3 * c2 * c1 + 27.0 * c3 * c3 * c0) / (27.0 * c3**3)
    size = 2.0 * math.sqrt(max(-p, 0.0) / 3.0)
    if size == 0.0:
        return [shift] * 3
    angle = math.acos(min(max(3.0 * q / (p * size), -1.0), 1.0)) / 3.0
    return sorted(shift + size * math.cos(angle - 2.0 * math.pi * k / 3.0) for k in range(3))


def _formula(v, ctx):
    mass, area, high = v["mass"], v["base_area"], v["centre_height"]
    cu, ct, cf = v["compression_modulus"], v["shear_modulus"], v["rocking_modulus"]
    inertia = v["mass_inertia"]
    base = inertia + mass * high**2
    lift = cf * v["base_inertia"] - mass * 9.80665 * high
    if lift <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the soil springs do not hold the block upright.",
            hint="C_φ·I must exceed W·L. Check the base and the height of the centre of gravity.",
        )
    omega = angular(v["speed"])
    square = (2.0 * math.pi) ** 2
    fz, fx, ff = cu * area / mass / square, ct * area / mass / square, lift / base / square
    gamma = inertia / base
    root = math.sqrt(max((ff + fx) ** 2 - 4.0 * gamma * ff * fx, 0.0))
    f1, f2 = (ff + fx - root) / (2.0 * gamma), (ff + fx + root) / (2.0 * gamma)
    result = {
        "vertical_frequency": math.sqrt(fz),
        "first_frequency": math.sqrt(f1),
        "second_frequency": math.sqrt(f2),
        "sliding_frequency": math.sqrt(fx),
        "rocking_frequency": math.sqrt(ff),
        "inertia_ratio": gamma,
    }
    run = v["speed"] / 60.0
    names = [math.sqrt(x) for x in (fz, f1, f2)]
    off = v["offset"]
    small = True
    if off > 0.0:
        if v["base_side"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: an offset needs base_side.",
                hint="Side of the base in the direction of the offset.",
            )
        small = off <= 0.05 * v["base_side"] * (1.0 + 1e-9)
        names = [math.sqrt(x) for x in _roots(inertia / mass, fz, f1, f2, fx, off**2)]
        result |= {f"joint_frequency_{i + 1}": x for i, x in enumerate(names)}
    close = [x for x in names if 0.4 * (1.0 - 1e-9) < run / x < 1.5]
    if close:
        ctx.warn(
            "near_resonance",
            f"The machine runs at {run:.4g} Hz, between 0.4 and 1.5 times a natural frequency ({', '.join(f'{x:.4g}' for x in close)} Hz). IS 2974 keeps out of this range where possible (5.2).",
        )
    if not small:
        ctx.warn(
            "large_offset",
            "The offset is more than 5 % of the side, so the movements no longer separate. Only the frequencies are given.",
        )
        return result
    stiff = cu * area
    dash = 2.0 * v["damping"] * math.sqrt(stiff * mass)
    down = math.hypot(stiff - mass * omega**2, dash * omega)
    slide = ct * area
    tilt = lift + slide * high**2 - inertia * omega**2
    below = (slide - mass * omega**2) * tilt - (slide * high) ** 2
    if (down < 1e-6 * stiff and v["vertical_force"] > 0.0) or abs(below) < 1e-6 * slide * lift:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the machine runs at a natural frequency, so the vibration has no limit in this method.",
            hint="Change the base or the mass of the block.",
        )
    px, moment = v["horizontal_force"], v["dynamic_moment"]
    # force and moment act in the sense that adds up
    move = (abs(tilt) * px + slide * high * moment) / abs(below)
    turn = (slide * high * px + abs(slide - mass * omega**2) * moment) / abs(below)
    top = move + v["top_height"] * turn
    up = v["vertical_force"] / down
    limit = v["allowed_amplitude"]
    use = 100.0 * max(top, up) * 1000.0 / limit
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("amplitude_too_large", f"The vibration is {max(top, up) * 1e6:.4g} µm, above the limit.")
    if run > 20.0 and limit > 0.2 * (1.0 - 1e-9):
        ctx.warn(
            "lower_limit",
            "Above 20 Hz the limit of 0.2 mm is too high for buildings nearby. Read the limit from Figure 3 of the standard.",
        )
    return result | {
        "vertical_amplitude": up * 1e6,
        "sliding_amplitude": move * 1e6,
        "rocking_amplitude": turn,
        "top_amplitude": top * 1e6,
        "utilization": use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Block foundation of a reciprocating machine (IS 2974 Part 1)",
        version="1.0.0",
        summary="Natural frequencies and vibration of a block foundation in vertical, sliding and rocking movement on elastic soil, with an offset centre of gravity, to IS 2974 (Part 1):1982, Appendix B.",
        keywords=(
            "reciprocating machine foundation",
            "block foundation",
            "natural frequency",
            "coefficient of elastic uniform compression",
            "sliding and rocking",
            "amplitude",
            "IS 2974",
            "Indian standard",
            "往复式机器基础",
            "块式基础",
            "固有频率",
            "振幅",
            "弹性均匀压缩系数",
            "印度规范",
            "压缩机基础",
        ),
        inputs=(
            positive("mass", "Mass of the foundation with the machine.", "t", "m"),
            positive(
                "mass_inertia",
                "Mass moment of inertia about the axis of rocking through the centre of gravity (C-8007).",
                "t*m**2",
                "M_m",
            ),
            positive("centre_height", "Height of the centre of gravity above the bottom of the base.", "m", "L"),
            positive("base_area", "Area of the base.", "m**2", "A"),
            positive("base_inertia", "Second moment of the base area about its axis of rocking.", "m**4", "I"),
            positive(
                "compression_modulus", "Coefficient of elastic uniform compression of the soil.", "kN/m**3", "C_u"
            ),
            positive("shear_modulus", "Coefficient of elastic uniform shear.", "kN/m**3", "C_τ"),
            positive("rocking_modulus", "Coefficient of elastic non-uniform compression.", "kN/m**3", "C_φ"),
            SPEED,
            zero("vertical_force", "Amplitude of the vertical force.", "kN", "P_z", "no vertical force"),
            zero(
                "horizontal_force",
                "Amplitude of the horizontal force at the centre of gravity.",
                "kN",
                "P_x",
                "no horizontal force",
            ),
            zero("dynamic_moment", "Amplitude of the moment about the centre of gravity.", "kN*m", "M_i", "no moment"),
            not_negative("top_height", "Height of the top of the foundation above the centre of gravity.", "m", "h"),
            zero(
                "offset",
                "Horizontal distance from the centre of the base to the centre of gravity.",
                "m",
                "ε",
                "the centre of gravity stands above the centre of the base",
            ),
            positive("base_side", "Side of the base in the direction of the offset.", "m", "b", False),
            Param(
                "damping",
                "Damping ratio of the vertical vibration.",
                unit="1",
                symbol="ζ",
                default=0.0,
                default_reason="no damping, the larger vibration",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "allowed_amplitude",
                "Allowed vibration of the foundation. The value of the maker comes first.",
                "mm",
                "a_lim",
                default=0.2,
                default_reason="IS 2974 (Part 1), 5.3.2, below 20 Hz",
            ),
        ),
        outputs=(
            Output("vertical_frequency", "Natural frequency of vertical vibration.", "Hz", "f_nz"),
            Output("first_frequency", "Lower natural frequency of sliding with rocking.", "Hz", "f_n1"),
            Output("second_frequency", "Higher natural frequency of sliding with rocking.", "Hz", "f_n2"),
            Output("sliding_frequency", "Limiting frequency of sliding alone.", "Hz", "f_nx"),
            Output("rocking_frequency", "Limiting frequency of rocking alone.", "Hz", "f_nφ"),
            Output("inertia_ratio", "Ratio of the moments of inertia.", "1", "γ"),
            Output("joint_frequency_1", "Lowest natural frequency with the offset.", "Hz", "f_j1"),
            Output("joint_frequency_2", "Middle natural frequency with the offset.", "Hz", "f_j2"),
            Output("joint_frequency_3", "Highest natural frequency with the offset.", "Hz", "f_j3"),
            Output("vertical_amplitude", "Vertical vibration.", "um", "A_z"),
            Output("sliding_amplitude", "Horizontal vibration at the centre of gravity.", "um", "A_x"),
            Output("rocking_amplitude", "Rocking.", "rad", "A_φ"),
            Output("top_amplitude", "Horizontal vibration at the top edge.", "um", "A_t"),
            Output("utilization", "Largest vibration over the limit.", "percent", "η"),
        ),
        formulas=(
            "f_nz² = C_u·A/(4·π²·m), f_nx² = C_τ·A/(4·π²·m)",
            "f_nφ² = (C_φ·I − W·L)/(4·π²·M_mo), M_mo = M_m + m·L², W = m·g",
            "γ = M_m/M_mo, f_n1², f_n2² = ((f_nφ² + f_nx²) ∓ √((f_nφ² + f_nx²)² − 4·γ·f_nφ²·f_nx²))/(2·γ)",
            "A_z = P_z/√((k − m·ω²)² + C²·ω²), k = C_u·A, C = 2·ζ·√(k·m)",
            "Δ = 16·π⁴·m·M_m·(f_n1² − f²)·(f_n2² − f²)",
            "A_x = ((C_φ·I − W·L + C_τ·A·L² − M_m·ω²)·P_x + C_τ·A·L·M_i)/Δ",
            "A_φ = (C_τ·A·L·P_x + (C_τ·A − m·ω²)·M_i)/Δ",
            "A_t = A_x + h·A_φ",
            "offset: ε²·f_n² = i·(f_nz² − f_n²)·(f_n1² − f_n²)·(f_n2² − f_n²)/((f_nx² − f_n²)·f_nz²), i = M_m/m",
        ),
        assumptions=(
            "The block is rigid and stands on springs with no mass.",
            "Sliding and rocking have no damping, as in the standard. Force and moment are taken to add up in the worst sense.",
        ),
        limitations=(
            SCOPE,
            "Measure C_u with the test of IS 5249, on a plate of the right size and at the right pressure.",
            "The limit curves for more than 20 Hz are not in this calculation.",
            "The clause on frequency ratios prints a lower limit for the ratio of 0.4. It is read as the speed being at most 0.4 times the natural frequency.",
            "Bearing pressure and strength of the block are separate checks.",
        ),
        sources=(
            is2974_1(
                "5.2, 5.3 and Appendix B", "Frequency ratios, limits of vibration, natural frequencies and amplitudes."
            ),
        ),
        related=(
            "mechanical/C-8103",
            "mechanical/C-8101",
            "mechanical/C-8110",
            "mechanical/C-8007",
        ),
        formula=_formula,
    )
)
