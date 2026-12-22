"""mechanical/G-7112 — axial compression and bending of cold-formed members, IS 801:1975."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._is801 import KSC, POS, SP_6_5, E, column_stress, is_801, refuse, yield_param

CALC_ID = "mechanical/G-7112"


def _formula(v, ctx):
    fy, area = v["yield_strength"] / KSC, v["area"]
    axial = v["axial_force"] * 1e3 / area / KSC
    column = v["column_stress"] / KSC
    stub = column_stress(0.0, fy, v["form_factor"], v["thickness"])
    if column > stub * (1.0 + 1e-3):
        raise refuse(
            CALC_ID,
            "invalid_input",
            f"column_stress is above {stub * KSC:.1f} MPa, the allowable stress at zero length.",
            "Take the allowable stress from mechanical/G-7103.",
        )
    small = axial / column
    out = {"axial_stress": axial * KSC, "axial_ratio": small, "stub_stress": stub * KSC}
    member, simple, section = small, small, axial / stub
    for axis in ("x", "y"):
        moment = v[f"moment_{axis}"]
        if moment == 0.0:
            continue
        names = [f"section_modulus_{axis}", f"bending_stress_{axis}", f"slenderness_{axis}"]
        missing = [name for name in names if v[name] is None]
        if missing:
            raise refuse(
                CALC_ID,
                "missing_input",
                f"moment_{axis} needs {', '.join(missing)}.",
                "Enter the section modulus, the allowable bending stress and KL/r in the plane of bending.",
            )
        modulus, allowed, slenderness = (v[name] for name in names)
        allowed /= KSC
        basic = 0.6 * fy if v[f"braced_bending_stress_{axis}"] is None else v[f"braced_bending_stress_{axis}"] / KSC
        if max(allowed, basic) > 0.6 * fy * (1.0 + 1e-3):
            raise refuse(
                CALC_ID, "invalid_input", "an allowable bending stress is above 0.6 F_y.", "Check the bending stresses."
            )
        stress = moment * 1e6 / modulus / KSC
        euler = 12.0 * math.pi**2 * E / (23.0 * slenderness**2)
        if axial >= euler:
            raise refuse(
                CALC_ID,
                "out_of_scope",
                f"the axial stress reaches F'_e = {euler * KSC:.1f} MPa about {axis}, so the moment grows without limit.",
                "Use a stiffer section or a shorter length.",
            )
        member += v[f"moment_factor_{axis}"] * stress / ((1.0 - axial / euler) * allowed)
        simple += stress / allowed
        section += stress / basic
        out[f"bending_{axis}"] = stress * KSC
        out[f"euler_{axis}"] = euler * KSC
    out["member_utilization"] = member
    out["section_utilization"] = section
    if small <= 0.15:
        out["simplified_utilization"] = simple
        use = min(max(member, section), simple)
    else:
        use = max(member, section)
    if use > 1.0:
        ctx.warn("strength_exceeded", f"The combined utilization is {use:.2f}; the member is not strong enough.")
    return out | {"utilization": use}


def _axis(axis):
    plane = f"about {axis}"
    return (
        Param(
            f"moment_{axis}",
            f"Bending moment {plane}.",
            unit="kN*m",
            symbol=f"M_{axis}",
            default=0.0,
            default_reason="No such moment.",
            hard_min=0.0,
        ),
        Param(
            f"section_modulus_{axis}",
            f"Section modulus {plane} for the compression fibre, with effective widths.",
            unit="mm^3",
            symbol=f"S_{axis}",
            required=False,
            **POS,
        ),
        Param(
            f"bending_stress_{axis}",
            f"Allowable bending stress {plane} with lateral buckling and C_b = 1, from mechanical/G-7104.",
            unit="MPa",
            symbol=f"F_b{axis}",
            required=False,
            **POS,
        ),
        Param(
            f"braced_bending_stress_{axis}",
            f"Allowable bending stress {plane} without lateral buckling. Left out, 0.6 F_y is used.",
            unit="MPa",
            symbol=f"F_b1{axis}",
            required=False,
            **POS,
        ),
        Param(
            f"slenderness_{axis}",
            f"KL_b/r_b in the plane of bending {plane}.",
            symbol=f"λ_{axis}",
            required=False,
            hard_max=300.0,
            **POS,
        ),
        Param(
            f"moment_factor_{axis}",
            f"Coefficient C_m {plane}: 0.85 with sway; 0.6 − 0.4 M_1/M_2, at least 0.4, for a braced member with end "
            "moments only; with transverse load 0.85 for restrained and 1.0 for unrestrained ends.",
            symbol=f"C_m{axis}",
            default=1.0,
            default_reason="The largest value.",
            hard_min=0.4,
            hard_max=1.0,
        ),
    )


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed beam-column (IS 801)",
        version="1.0.0",
        summary=(
            "Combined axial compression and bending of a cold-formed member that does not fail by torsional-flexural "
            "buckling, by the interaction formulas of the Indian standard IS 801:1975, which follows the 1968 AISI "
            "specification."
        ),
        keywords=(
            "IS 801 combined axial and bending",
            "cold-formed beam-column interaction",
            "light gauge steel stud wind and axial",
            "truss chord cold-formed bending compression",
            "allowable stress interaction formula Cm",
            "冷弯型钢 压弯",
            "IS 801 轴压 弯曲 组合应力",
        ),
        inputs=(
            Param("axial_force", "Axial compression.", unit="kN", symbol="P", hard_min=0.0),
            Param("area", "Full cross-section area.", unit="mm^2", symbol="A", **POS),
            Param("thickness", "Base steel thickness.", unit="mm", symbol="t", **POS),
            yield_param(),
            Param("form_factor", "Factor Q for local buckling, 6.6.1.1.", symbol="Q", hard_max=1.0, **POS),
            Param(
                "column_stress",
                "Allowable stress F_a1 for axial load alone, from mechanical/G-7103.",
                unit="MPa",
                symbol="F_a1",
                **POS,
            ),
            *_axis("x"),
            *_axis("y"),
        ),
        outputs=(
            Output("utilization", "Governing utilization.", "1", "U"),
            Output("member_utilization", "Within the length, with the moment increased by the axial load.", "1", "U_m"),
            Output("section_utilization", "At a braced point.", "1", "U_s"),
            Output("simplified_utilization", "Simple sum, allowed for f_a/F_a1 up to 0.15.", "1", "U_0"),
            Output("axial_stress", "Axial stress.", "MPa", "f_a", intermediate=True),
            Output("axial_ratio", "Axial stress over allowable stress.", "1", "f_a/F_a1", intermediate=True),
            Output("stub_stress", "Allowable axial stress at zero length.", "MPa", "F_a0", intermediate=True),
            Output("bending_x", "Bending stress about x.", "MPa", "f_bx", intermediate=True),
            Output("bending_y", "Bending stress about y.", "MPa", "f_by", intermediate=True),
            Output("euler_x", "Euler stress over the safety factor, x.", "MPa", "F'_ex", intermediate=True),
            Output("euler_y", "Euler stress over the safety factor, y.", "MPa", "F'_ey", intermediate=True),
        ),
        formulas=(
            "U_m = f_a/F_a1 + Σ C_m·f_b/[(1 − f_a/F'_e)·F_b]",
            "U_s = f_a/F_a0 + Σ f_b/F_b1",
            "U_0 = f_a/F_a1 + Σ f_b/F_b",
            "F'_e = 12·π²·E/[23·(KL_b/r_b)²]",
            "f_b = M/S",
        ),
        assumptions=(
            "The sums run over the two axes of bending.",
            "The simple sum replaces the other two where f_a/F_a1 is at most 0.15.",
            "F_a0 is the column stress of 6.6.1.1 at zero length.",
            "The largest moments are used together with the axial force.",
            "No one-third increase for wind or earthquake is applied.",
        ),
        limitations=(
            "Open singly symmetric sections that can twist need the further checks of 6.7.2, which are not covered.",
            "Axial tension with bending is not covered.",
            "This is the allowable stress method of 1975, not the current AISI S100.",
        ),
        sources=(is_801("6.6.1.1, 6.7"), SP_6_5),
        related=("mechanical/G-7103", "mechanical/G-7104", "mechanical/G-7011"),
        formula=_formula,
    )
)
