"""mechanical/G-7128 — cold-formed member under axial force with bending, or bending with torsion, AISI S100-16 H1, H4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import basis_param, s100

CALC_ID = "mechanical/G-7128"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _need(v, *names):
    for name in names:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for this action. No result is returned.",
                hint=f"Enter {name}.",
            )


def _pair(v, low, high):
    """Moment ratios about x and y with the named strengths."""
    ratios = []
    for axis in ("x", "y"):
        moment = v[f"moment_{axis}"]
        if moment > 0.0:
            _need(v, f"{low}_{axis}")
        ratios.append(moment / v[f"{low}_{axis}"] if moment > 0.0 else 0.0)
    return ratios


def _compression(v, ctx):
    _need(v, "axial_force", "axial_strength")
    alpha = 1.6 if v["design_basis"] == "ASD" else 1.0
    x, y = _pair(v, "moment_strength", None)
    factors = []
    for axis in ("x", "y"):
        load = v[f"buckling_load_{axis}"]
        if load is None:
            factors.append(1.0)
            if v[f"moment_{axis}"] > 0.0:
                ctx.warn(
                    f"first_order_{axis}",
                    f"No buckling load about {axis} is given, so moment_{axis} must already be a second-order moment.",
                )
            continue
        ratio = alpha * v["axial_force"] / load
        if ratio >= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the axial force reaches the elastic buckling load about {axis}. No result is returned.",
                hint="Use a stiffer section or a shorter member.",
            )
        factors.append(max(v[f"moment_coefficient_{axis}"] / (1.0 - ratio), 1.0))
    axial = v["axial_force"] / v["axial_strength"]
    bx, by = factors
    return {
        "axial_ratio": axial,
        "bending_ratio_x": bx * x,
        "bending_ratio_y": by * y,
        "amplifier_x": bx,
        "amplifier_y": by,
        "utilisation": axial + bx * x + by * y,
    }


def _tension(v, ctx):
    _need(v, "axial_force", "axial_strength")
    x, y = _pair(v, "moment_strength", None)
    xt, yt = _pair(v, "tension_moment_strength", None)
    axial = v["axial_force"] / v["axial_strength"]
    tension_side, compression_side = xt + yt + axial, x + y - axial
    return {
        "axial_ratio": axial,
        "bending_ratio_x": x,
        "bending_ratio_y": y,
        "tension_side": tension_side,
        "compression_side": compression_side,
        "utilisation": max(tension_side, compression_side, axial),
    }


def _torsion(v, ctx):
    _need(v, "bending_stress_extreme", "bending_stress_local", "torsion_stress", "moment_strength_x")
    reduction = min(v["bending_stress_extreme"] / (v["bending_stress_local"] + v["torsion_stress"]), 1.0)
    if v["at_web_flange_corner"] == "yes":
        reduction = min(1.15 * reduction, 1.0)
    strength = reduction * v["moment_strength_x"]
    return {
        "torsion_reduction": reduction,
        "reduced_moment_strength": strength,
        "utilisation": v["moment_x"] / strength,
    }


def _formula(v, ctx):
    out = {"compression": _compression, "tension": _tension, "torsion": _torsion}[v["action"]](v, ctx)
    use = out["utilisation"]
    if use > 1.0 and not math.isclose(use, 1.0, rel_tol=1e-9):
        ctx.warn("strength_exceeded", f"The utilisation is {use:.2f}. The member does not pass.")
    return out


def _opt(name, text, unit, symbol):
    return Param(name, text, unit=unit, symbol=symbol, required=False, **_POS)


def _moment(axis):
    return Param(
        f"moment_{axis}",
        f"Required moment about the {axis} axis.",
        unit="kN*m",
        symbol=f"M_{axis}",
        default=0.0,
        default_reason="No moment about this axis.",
        hard_min=0.0,
    )


def _coefficient(axis):
    return Param(
        f"moment_coefficient_{axis}",
        f"C_m about {axis}: 0.6 − 0.4·M_1/M_2 with end moments only, 1.0 with loads between the supports.",
        symbol=f"C_m{axis}",
        default=1.0,
        default_reason="On the safe side, and right for loads between the supports.",
        hard_min=0.2,
        hard_max=1.0,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed steel member under combined forces (AISI S100)",
        version="1.0.0",
        summary=(
            "Interaction checks for a cold-formed steel member: compression with bending about two axes, tension with "
            "bending, and bending with torsion."
        ),
        keywords=(
            "cold-formed steel beam-column interaction",
            "AISI S100 H1.2 combined compression and bending",
            "tension and bending purlin strut",
            "bending and torsion reduction factor H4",
            "B1 amplifier Cm cold-formed",
            "美标冷弯型钢 压弯构件 AISI S100",
            "冷弯型钢 拉弯 组合验算",
            "冷弯型钢 弯扭 折减系数",
        ),
        inputs=(
            basis_param(),
            Param(
                "action",
                "Compression with bending, tension with bending, or bending with torsion.",
                kind="choice",
                choices=("compression", "tension", "torsion"),
            ),
            _opt("axial_force", "Required axial force.", "kN", "P"),
            _opt("axial_strength", "Available strength for this axial force.", "kN", "P_a"),
            _moment("x"),
            _moment("y"),
            _opt(
                "moment_strength_x",
                "Available moment strength about x. For torsion, that at F_n = F_y.",
                "kN*m",
                "M_ax",
            ),
            _opt("moment_strength_y", "Available moment strength about y.", "kN*m", "M_ay"),
            _opt(
                "tension_moment_strength_x",
                "φ_b·S_ft·F_y or S_ft·F_y/Ω_b about x, for the tension fibre.",
                "kN*m",
                "M_axt",
            ),
            _opt("tension_moment_strength_y", "The same about y.", "kN*m", "M_ayt"),
            _opt("buckling_load_x", "π²·E·I_x/(K_1·L)², to amplify a first-order moment.", "kN", "P_ex"),
            _opt("buckling_load_y", "π²·E·I_y/(K_1·L)², to amplify a first-order moment.", "kN", "P_ey"),
            _coefficient("x"),
            _coefficient("y"),
            _opt("bending_stress_extreme", "Bending stress at the extreme fibre.", "MPa", "f_bmax"),
            Param(
                "bending_stress_local",
                "Bending stress where the sum with the torsional warping stress is largest.",
                unit="MPa",
                symbol="f_b",
                required=False,
                hard_min=0.0,
            ),
            _opt("torsion_stress", "Torsional warping stress at the same point.", "MPa", "f_t"),
            Param(
                "at_web_flange_corner",
                "Whether that point is the junction of web and flange of a C-section with edge-stiffened flanges.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="No increase of 15 %.",
            ),
        ),
        outputs=(
            Output("utilisation", "Largest interaction value.", "1", "U"),
            Output("axial_ratio", "Axial force over its strength.", "1", "U_p"),
            Output("bending_ratio_x", "Moment about x over its strength, amplified.", "1", "U_x"),
            Output("bending_ratio_y", "Moment about y over its strength, amplified.", "1", "U_y"),
            Output("tension_side", "Interaction at the tension fibre.", "1", "U_t"),
            Output("compression_side", "Interaction for buckling of the compression side.", "1", "U_c"),
            Output("torsion_reduction", "Reduction of the moment strength for torsion.", "1", "R"),
            Output("reduced_moment_strength", "Available moment strength with torsion.", "kN*m", "M_aR"),
            Output("amplifier_x", "Amplifier of the moment about x.", "1", "B_1x", intermediate=True),
            Output("amplifier_y", "Amplifier of the moment about y.", "1", "B_1y", intermediate=True),
        ),
        formulas=(
            "P/P_a + B_1x·M_x/M_ax + B_1y·M_y/M_ay ≤ 1 (compression)",
            "B_1 = C_m/(1 − α·P/P_e) ≥ 1, α = 1.0 (LRFD, LSD), 1.6 (ASD)",
            "M_x/M_axt + M_y/M_ayt + P/P_a ≤ 1 (tension)",
            "M_x/M_ax + M_y/M_ay − P/P_a ≤ 1 (tension)",
            "R = f_bmax/(f_b + f_t) ≤ 1, times 1.15 at the web-flange corner, still ≤ 1",
            "M_aR = R·M_ax ≥ M_x",
        ),
        assumptions=(
            "In tension, φ_b = 0.90 or Ω_b = 1.67 for the strengths of the tension fibre.",
            "The amplifier is that for a member whose ends do not move sideways. Use 0.9·E·I in P_e if the member is "
            "part of the system that resists sway.",
            "For torsion, the stresses are those of the full section, on the same side of the neutral axis.",
        ),
        limitations=(
            "Slender angles in compression need an extra moment P·L/1000, to add to M_y.",
            "The torsion rule holds for sections with an axis of symmetry that bend about it, without a second moment.",
            "Sway of the frame (amplifier B_2) must already be in the forces.",
        ),
        sources=(s100("H1.1, H1.2, H4, C1.1.1.3, C1.2.1.1"),),
        related=("mechanical/G-7118", "mechanical/G-7119", "mechanical/G-7114", "mechanical/G-7115"),
        formula=_formula,
    )
)
