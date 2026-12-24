"""mechanical/C-6806 — Prestressed pipe pile in bending, shear and tension (JGJ/T 406)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, gb50010
from ._gb import jgj406, not_negative, positive, zero
from ._pile_body import PIPE_CONCRETE, ring_area
from ._pile_body import PIPE_SCOPE as SCOPE

CALC_ID = "mechanical/C-6806"
_PIPE = {"C60": (0.98, 2.0, 0.93), "C80": (0.94, 1.9, 0.8)}


def _moment(v, area, radii, decomp, stress, pulled):
    """Moment in N*mm of 5.2.12, or of 5.2.13 with ordinary bars, for a concrete stress and the strengths of the steel."""
    wires, ring = v["prestress_area"], v["bar_circle"] / 2.0
    press, (strength, yielding) = v["prestress_compression"], pulled
    bars = v["steel_area"]
    if bars > 0.0:
        share = (strength * wires + yielding * bars) / (
            stress * area + press * wires + 1.5 * (strength - decomp) * wires + 2.5 * yielding * bars
        )
        tensile = max(1.0 - 1.5 * share, 0.0)
    else:
        share = (
            (0.55 * decomp + 0.45 * strength)
            * wires
            / (stress * area + press * wires + 0.45 * (strength - decomp) * wires)
        )
        tensile = 0.45 * (1.0 - share)
    up, down = math.sin(math.pi * share) / math.pi, math.sin(math.pi * tensile) / math.pi
    total = (
        stress * area * sum(radii) * up / 2.0 + press * wires * ring * up + (strength - decomp) * wires * ring * down
    )
    return total + yielding * bars * ring * (up + down), share


def _formula(v, ctx):
    outer, wall, wires = v["pile_diameter"], v["wall"], v["prestress_area"]
    inner = outer - 2.0 * wall
    if inner < 0.5 * outer * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the inner diameter is less than half the outer one.",
            hint="The formulas for ring sections need a wall of at most a quarter of the diameter (GB/T 50010, E.0.3).",
        )
    if not inner < v["bar_circle"] < outer:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the bars do not lie in the wall.",
            hint="bar_circle must lie between the inner and the outer diameter, in mm.",
        )
    grade = v["concrete"]
    fc, ft, ftk = CONCRETE[grade]
    fck, modulus = PIPE_CONCRETE[grade]
    block, plastic, limit_factor = _PIPE[grade]
    area = ring_area(outer, inner, CALC_ID)
    more = v["steel_modulus"] / modulus - 1.0
    whole = area + more * wires
    inertia = math.pi * (outer**4 - inner**4) / 64.0
    resistance = 2.0 * (inertia + more * wires * v["bar_circle"] ** 2 / 8.0) / outer
    prestress = v["concrete_prestress"]
    decomp = prestress * whole / wires
    if decomp >= v["prestress_strength"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the prestress in the concrete needs a steel stress of {decomp:.4g} MPa, above its design strength.",
            hint="Check concrete_prestress and prestress_area.",
        )
    axial = v["axial_load"] * 1000.0 / whole
    cracking = (prestress + axial + plastic * ftk) * resistance
    radii = (inner / 2.0, outer / 2.0)
    design, share = _moment(v, area, radii, decomp, block * fc, (v["prestress_strength"], v["steel_strength"]))
    ultimate, _ = _moment(v, area, radii, decomp, block * fck, (v["prestress_ultimate"], v["steel_yield"]))
    if v["steel_area"] > 0.0:
        ultimate *= 0.95
    result, kept = {}, 1.0
    if v.get("cut_distance") is not None:
        if v.get("wire_diameter") is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a cut pile needs wire_diameter.",
                hint="Give the diameter of one prestressing bar.",
            )
        reach = 0.14 * (decomp - (more + 1.0) * prestress) / ftk * v["wire_diameter"]
        kept = min(v["cut_distance"] / reach, 1.0)
        result = {"transfer_length": reach, "transfer_factor": kept}
    press = kept * prestress + axial
    concrete = 0.7 * wall * inertia / ((outer**3 - inner**3) / 12.0) * math.sqrt((press + 2.0 * ft) ** 2 - press**2)
    circle = math.pi * v["bar_circle"]
    slope = circle / math.hypot(circle, v["tie_spacing"])
    ties = math.pi / 2.0 * v["tie_strength"] * math.pi * v["tie_diameter"] ** 2 / 4.0 * slope * outer / v["tie_spacing"]
    core = 0.3 * v["core_tensile_strength"] * inner**2
    shear_limit = 0.12 * limit_factor * fc * (outer**2 - inner**2) / 1000.0
    shear = min((concrete + ties + core) / 1000.0, shear_limit)
    tension = 0.85 * v["prestress_strength"] * wires / 1000.0
    for name, load, strength in (
        ("moment", v.get("moment"), design / 1e6),
        ("shear", v.get("shear"), shear),
        ("tension", v.get("tension"), tension),
    ):
        if load is not None:
            result[f"{name}_use"] = use = 100.0 * load / strength
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn("overloaded", f"The {name} is {use:.4g} % of what the pile can take.")
    return {
        "design_moment": design / 1e6,
        "cracking_moment": cracking / 1e6,
        "ultimate_moment": ultimate / 1e6,
        "shear_strength": shear,
        "tension_strength": tension,
        "tension_without_cracks": prestress * whole / 1000.0,
        **result,
        "shear_limit": shear_limit,
        "concrete_shear": concrete / 1000.0,
        "tie_shear": ties / 1000.0,
        "core_shear": core / 1000.0,
        "compressed_share": share,
        "area": area,
        "transformed_area": whole,
        "transformed_modulus": resistance / 1e9,
        "decompression_stress": decomp,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed pipe pile in bending, shear and tension (JGJ/T 406)",
        version="1.0.0",
        summary="Cracking moment, design and ultimate moment, shear and tension strength of a prestressed concrete pipe pile, also near a cut end and with a filled core, to JGJ/T 406-2017, 5.2.10 to 5.2.17.",
        keywords=(
            "pipe pile",
            "PHC pile",
            "spun pile",
            "prestressed pile",
            "cracking moment",
            "bending strength",
            "shear strength",
            "tension strength",
            "transfer length",
            "管桩",
            "PHC 管桩",
            "PC 管桩",
            "PRC 管桩",
            "管桩抗弯",
            "管桩抗剪",
            "管桩抗拉",
            "开裂弯矩",
            "极限弯矩",
            "桩身力学性能",
            "JGJ/T 406",
        ),
        inputs=(
            positive("pile_diameter", "Outer diameter of the pile.", "mm", "d"),
            positive("wall", "Thickness of the wall.", "mm", "t"),
            Param(
                "concrete",
                "Concrete grade: C80 for PHC and PRC piles, C60 for PC piles.",
                kind="choice",
                choices=("C60", "C80"),
                default="C80",
                default_reason="PHC piles",
            ),
            positive("prestress_area", "Area of all prestressing bars.", "mm**2", "A_py"),
            positive("bar_circle", "Diameter of the circle through the centres of the bars.", "mm", "D_p"),
            positive(
                "concrete_prestress",
                "Pressure in the concrete from the prestress, after all losses. About 4 MPa for type A, 6 for AB, 8 for B and 10 for C.",
                "MPa",
                "σ_pc",
            ),
            positive(
                "prestress_strength",
                "Design strength of the prestressing bars.",
                "MPa",
                "f_py",
                default=1000.0,
                default_reason="value behind Table A.0.5",
            ),
            positive(
                "prestress_ultimate",
                "Characteristic strength of the prestressing bars.",
                "MPa",
                "f_ptk",
                default=1420.0,
                default_reason="value behind Table A.0.5",
            ),
            positive(
                "prestress_compression",
                "Design strength of the prestressing bars in compression.",
                "MPa",
                "f_pc",
                default=400.0,
                default_reason="GB/T 50010, Table 4.2.3-2",
            ),
            positive(
                "steel_modulus",
                "Elastic modulus of the prestressing bars.",
                "MPa",
                "E_s",
                default=200000.0,
                default_reason="value behind Table A.0.4",
            ),
            zero(
                "steel_area",
                "Area of ordinary bars on the same circle (PRC piles).",
                "mm**2",
                "A_s",
                "PHC and PC piles have none",
            ),
            positive(
                "steel_strength",
                "Design strength of the ordinary bars.",
                "MPa",
                "f_y",
                default=360.0,
                default_reason="HRB400",
            ),
            positive(
                "steel_yield",
                "Characteristic strength of the ordinary bars.",
                "MPa",
                "f_yk",
                default=400.0,
                default_reason="HRB400",
            ),
            positive("tie_diameter", "Diameter of the spiral.", "mm", "d_v"),
            positive("tie_spacing", "Pitch of the spiral where the shear acts.", "mm", "s_v"),
            positive(
                "tie_strength",
                "Design strength of the spiral.",
                "MPa",
                "f_yv",
                default=270.0,
                default_reason="HPB300; the wire of real piles is often stronger",
            ),
            zero(
                "axial_load",
                "Compression that acts with the moment and the shear.",
                "kN",
                "N",
                "no help from compression",
            ),
            not_negative(
                "cut_distance", "Distance from the cut end to the section, for a pile that was cut.", "mm", "m", False
            ),
            positive("wire_diameter", "Diameter of one prestressing bar, for a cut pile.", "mm", "d_e", False),
            zero(
                "core_tensile_strength",
                "Design tensile strength of the concrete that fills the pile at this section.",
                "MPa",
                "f_t1",
                "an empty pile",
            ),
            positive("moment", "Design moment, for a check.", "kN*m", "M", False),
            positive("shear", "Design shear, for a check.", "kN", "V", False),
            positive("tension", "Design tension, for a check.", "kN", "N_t", False),
        ),
        outputs=(
            Output("design_moment", "Design strength in bending.", "kN*m", "M_R"),
            Output("cracking_moment", "Moment at the first crack.", "kN*m", "M_cr"),
            Output("ultimate_moment", "Moment at failure.", "kN*m", "M_u"),
            Output("shear_strength", "Design strength in shear.", "kN", "R_v"),
            Output("tension_strength", "Design strength in tension, from the prestressing bars.", "kN", "N_R"),
            Output("tension_without_cracks", "Tension that takes away the prestress.", "kN", "N_0"),
            Output("moment_use", "Moment over strength.", "percent", "η_M"),
            Output("shear_use", "Shear over strength.", "percent", "η_V"),
            Output("tension_use", "Tension over strength.", "percent", "η_N"),
            Output("transfer_length", "Length from the cut end to the full prestress.", "mm", "l_tr"),
            Output("transfer_factor", "Share of the prestress at the section.", "1", "μ"),
            Output("shear_limit", "Upper limit of the shear.", "kN", "V_max"),
            Output("concrete_shear", "Part of the concrete.", "kN", "V_c"),
            Output("tie_shear", "Part of the spiral.", "kN", "V_s"),
            Output("core_shear", "Part of the core.", "kN", "V_1"),
            Output("compressed_share", "Share of the section in compression.", "1", "α"),
            Output("area", "Area of the concrete section.", "mm**2", "A"),
            Output("transformed_area", "Area with the prestressing steel.", "mm**2", "A_0"),
            Output("transformed_modulus", "Section modulus with the prestressing steel.", "m**3", "W_0"),
            Output(
                "decompression_stress", "Stress in the prestressing steel when the concrete has none.", "MPa", "σ_p0"
            ),
        ),
        formulas=(
            "M_R = (α_1·f_c·A·(r_1 + r_2)/2 + f_pc·A_py·r_p)·S + (f_py − σ_p0)·A_py·r_p·S_t",
            "S = sin(π·α)/π, S_t = sin(π·α_t)/π, α_t = 0.45·(1 − α)",
            "α = (0.55·σ_p0 + 0.45·f_py)·A_py/(α_1·f_c·A + f_pc·A_py + 0.45·(f_py − σ_p0)·A_py)",
            "M_u: the same with f_ck and f_ptk",
            "M_cr = (σ_pc + N/A_0 + γ·f_tk)·W_0, W_0 = 2·I_0/d",
            "I_0 = π/64·(d⁴ − d_1⁴) + (E_s/E_c − 1)·A_py·r_p²/2",
            "R_v = min(V_c + V_s + V_1, V_max), V_max = 0.12·β_c·f_c·(d² − d_1²)",
            "V_c = 0.7·t·I/s_0·√((σ + 2·f_t)² − σ²), σ = μ·σ_pc + N/A_0",
            "I = π/64·(d⁴ − d_1⁴), s_0 = (d³ − d_1³)/12",
            "V_s = π/2·f_yv·A_sv·sin(θ)·d/s_v, V_1 = 0.3·f_t1·d_1²",
            "μ = m/l_tr ≤ 1, l_tr = 0.14·σ_pe/f_tk·d_e, σ_pe = σ_p0 − E_s/E_c·σ_pc",
            "N_R = 0.85·f_py·A_py, N_0 = σ_pc·A_0, σ_p0 = σ_pc·A_0/A_py",
            "A_0 = A + (E_s/E_c − 1)·A_py",
        ),
        assumptions=(
            "Equation 5.2.14-3 prints π/4 with the diameters. The right factor is π/64; with it W_0 agrees with Table A.0.4.",
            "Equation 5.2.17-6 prints the stress of the concrete. The transfer length needs the stress of the steel, as GB/T 50010, 10.1.9, says; with it l_tr agrees with Table A.0.4-1.",
            "With ordinary bars the formulas of 5.2.13 count: α_t = 1 − 1.5·α, and M_u gets the factor 0.95.",
            "The steel stress σ_p0 follows from the prestress of the concrete by balance of forces.",
            "The factors for C60 and C80 are α_1 = 0.98 and 0.94, γ = 2.0 and 1.9, β_c = 0.93 and 0.8.",
        ),
        limitations=(
            SCOPE,
            "The moments of Table A.0.5 are met within 1.5 %.",
            "Only the pile itself. Check the end plates, the welds between the pieces and the head as well (C-6807).",
            "For a moment together with a large compression the code has its own formulas (5.2.7). The axial load here only helps against cracks and in shear.",
            "For compression alone see C-6801.",
        ),
        sources=(
            jgj406("5.2.10, 5.2.12 to 5.2.17", "Strength in tension, bending and shear, and the cracking moment."),
            jgj406("Tables A.0.4 and A.0.5", "Values of standard piles, used to check the formulas."),
            gb50010("10.1.9, E.0.3", "Transfer length, and limits of the ring formulas."),
        ),
        related=(
            "mechanical/C-6807",
            "mechanical/C-6801",
            "mechanical/C-6809",
            "mechanical/C-6111",
        ),
        formula=_formula,
    )
)
