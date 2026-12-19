"""mechanical/G-6407 — GB 50017 stiffness of unstiffened circular tube joints and rigid joint test."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6407"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="Annex H, H.0.1, expressions (H.0.1-1) to (H.0.1-5); H.0.3; 13.1.5",
    note="Stiffness of unstiffened directly welded circular tube joints. Plane T and Y joints: axial "
    "0.105·E·D·(sinθ)^-2.36·γ^-1.90·τ^-0.12·e^(2.44β); in-plane bending "
    "0.362·E·D³·(sinθ)^-1.47·γ^-1.79·τ^-0.08·β^2.29; for 30° ≤ θ ≤ 90°, 0.2 ≤ β ≤ 1.0, 5 ≤ γ ≤ 50, "
    "0.2 ≤ τ ≤ 1.0. Plane or slightly curved X joints: axial "
    "0.952·E·D·(sinθ)^-1.74·γ^(0.97β^2.58 − 2.65)·exp(1.16β) for 60° ≤ θ ≤ 90°, 0.5 ≤ β ≤ 0.9, "
    "5 ≤ γ ≤ 25, 0.5 ≤ τ ≤ 1.0; in-plane bending 0.303·E·D³·β^2.35·γ^(0.3β^13.62 − 1.75)·(sinθ)^(2.89β − 2.52); "
    "out-of-plane bending 2.083·E·D³·(sinθ)^-1.23·(cosφ')^6.85·γ^-2.44·β^2.27; for 30° ≤ θ ≤ 90°, "
    "0° ≤ φ' ≤ 30°, 0.2 ≤ β ≤ 0.9, 5 ≤ γ ≤ 50, 0.2 ≤ τ ≤ 0.8. β is the branch to chord diameter ratio, "
    "γ the chord radius to wall thickness ratio, τ the branch to chord wall thickness ratio. In a "
    "Vierendeel truss a joint whose in-plane stiffness divided by the line stiffness of the branch is at "
    "least 60/(1 + G) may be taken as rigid, G being the branch line stiffness divided by the chord line "
    "stiffness; otherwise it is semi-rigid. Method cited; text not reproduced. Checked against a public "
    "online copy of the text of GB 50017-2017 on 2026-12-19. The range printed after (H.0.1-5) is applied "
    "here to both X joint bending expressions.",
)

TYPES = ("t_or_y", "x")


def ty_axial(e, d, theta, beta, gamma, tau):
    return 0.105 * e * d * math.sin(theta) ** -2.36 * gamma**-1.90 * tau**-0.12 * math.exp(2.44 * beta)


def ty_in_plane(e, d, theta, beta, gamma, tau):
    return 0.362 * e * d**3 * math.sin(theta) ** -1.47 * gamma**-1.79 * tau**-0.08 * beta**2.29


def x_axial(e, d, theta, beta, gamma):
    return 0.952 * e * d * math.sin(theta) ** -1.74 * gamma ** (0.97 * beta**2.58 - 2.65) * math.exp(1.16 * beta)


def x_in_plane(e, d, theta, beta, gamma):
    return 0.303 * e * d**3 * beta**2.35 * gamma ** (0.3 * beta**13.62 - 1.75) * math.sin(theta) ** (2.89 * beta - 2.52)


def x_out_of_plane(e, d, theta, lift, beta, gamma):
    return 2.083 * e * d**3 * math.sin(theta) ** -1.23 * math.cos(lift) ** 6.85 * gamma**-2.44 * beta**2.27


def _inside(value, low, high):
    return low * (1.0 - 1e-9) <= value <= high * (1.0 + 1e-9)


def _formula(v, ctx):
    kind = v["joint_type"]
    big_d, big_t = v["chord_diameter"], v["chord_thickness"]
    beta = v["branch_diameter"] / big_d
    gamma = big_d / (2.0 * big_t)
    tau = v["branch_thickness"] / big_t
    angle, lift = v["angle"], v["lift_angle"]
    theta = math.radians(angle)
    e = v["elastic_modulus"]
    out = {"beta": beta, "gamma": gamma, "tau": tau}

    def scope(ok, text):
        if not ok:
            raise CalcError(
                "out_of_scope",
                f"Outside the range of the Annex H expressions: {text}.",
                hint="The expressions are fitted to tests and analyses within this range only.",
            )

    stiffness_given = [v[n] is not None for n in ("branch_line_stiffness", "chord_line_stiffness")]
    if kind == "t_or_y":
        if lift != 0.0:
            raise CalcError(
                "invalid_value",
                "The lift angle applies to X joints only.",
                hint="Leave lift_angle at 0 for a T or Y joint.",
            )
        scope(_inside(angle, 30.0, 90.0), "30° ≤ θ ≤ 90°")
        scope(_inside(beta, 0.2, 1.0), "0.2 ≤ β ≤ 1.0")
        scope(_inside(gamma, 5.0, 50.0), "5 ≤ γ ≤ 50")
        scope(_inside(tau, 0.2, 1.0), "0.2 ≤ τ ≤ 1.0")
        out["axial_stiffness"] = ty_axial(e, big_d, theta, beta, gamma, tau) * 1e-3
        out["in_plane_stiffness"] = ty_in_plane(e, big_d, theta, beta, gamma, tau) * 1e-6
        if any(stiffness_given):
            if not all(stiffness_given):
                raise CalcError(
                    "invalid_value",
                    "The rigid joint test needs both line stiffnesses.",
                    hint="Enter branch_line_stiffness and chord_line_stiffness together.",
                )
            ratio = v["branch_line_stiffness"] / v["chord_line_stiffness"]
            out["line_stiffness_ratio"] = ratio
            out["rigid_limit"] = 60.0 / (1.0 + ratio)
            out["stiffness_ratio"] = out["in_plane_stiffness"] / v["branch_line_stiffness"]
            if out["stiffness_ratio"] < out["rigid_limit"]:
                ctx.warn("semi_rigid", "The joint is below the rigid limit 60/(1 + G): model it as semi-rigid.")
    else:
        if any(stiffness_given):
            raise CalcError(
                "invalid_value",
                "The rigid joint test of H.0.3 is for the T joints of a Vierendeel truss.",
                hint="Leave the line stiffnesses out for an X joint.",
            )
        scope(_inside(angle, 30.0, 90.0), "30° ≤ θ ≤ 90°")
        scope(_inside(lift, 0.0, 30.0), "0° ≤ φ' ≤ 30°")
        scope(_inside(beta, 0.2, 0.9), "0.2 ≤ β ≤ 0.9")
        scope(_inside(gamma, 5.0, 50.0), "5 ≤ γ ≤ 50")
        scope(_inside(tau, 0.2, 0.8), "0.2 ≤ τ ≤ 0.8")
        out["in_plane_stiffness"] = x_in_plane(e, big_d, theta, beta, gamma) * 1e-6
        out["out_of_plane_stiffness"] = x_out_of_plane(e, big_d, theta, math.radians(lift), beta, gamma) * 1e-6
        axial_ok = (
            _inside(angle, 60.0, 90.0)
            and _inside(beta, 0.5, 0.9)
            and _inside(gamma, 5.0, 25.0)
            and _inside(tau, 0.5, 1.0)
        )
        if axial_ok:
            out["axial_stiffness"] = x_axial(e, big_d, theta, beta, gamma) * 1e-3
        else:
            ctx.warn(
                "axial_stiffness_out_of_range",
                "The axial expression for X joints needs 60° ≤ θ ≤ 90°, 0.5 ≤ β ≤ 0.9, 5 ≤ γ ≤ 25 and "
                "0.5 ≤ τ ≤ 1.0; no axial stiffness is given.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stiffness of unstiffened circular tube joints and rigid joint test (GB 50017)",
        version="1.0.0",
        summary=(
            "Axial and bending stiffness of unstiffened directly welded circular tube T, Y and X joints per "
            "GB 50017 Annex H, and the test of clause H.0.3 that tells whether a Vierendeel truss joint may "
            "be modelled as rigid."
        ),
        keywords=(
            "GB 50017 Annex H tube joint stiffness",
            "unstiffened CHS joint rotational stiffness",
            "Vierendeel truss joint rigid or semi-rigid",
            "circular hollow section T joint axial stiffness",
            "钢管节点刚度",
            "无加劲钢管直接焊接节点 刚度判别",
            "空腹桁架 节点 刚接 半刚接",
            "附录H 圆钢管节点",
        ),
        inputs=(
            Param(
                "joint_type", "Plane T or Y joint, or plane or slightly curved X joint.", kind="choice", choices=TYPES
            ),
            Param("chord_diameter", "Outside diameter of the chord.", unit="mm", symbol="D", **_POS),
            Param("chord_thickness", "Wall thickness of the chord.", unit="mm", symbol="T", **_POS),
            Param("branch_diameter", "Outside diameter of the branch.", unit="mm", symbol="d", **_POS),
            Param("branch_thickness", "Wall thickness of the branch.", unit="mm", symbol="t", **_POS),
            Param(
                "angle",
                "Angle between the branch and chord axes, not above 90°.",
                unit="deg",
                symbol="θ",
                **_POS,
                hard_max=90.0,
            ),
            Param(
                "lift_angle",
                "X joint: angle by which the branch axis is lifted out of the plane.",
                unit="deg",
                symbol="φ'",
                default=0.0,
                default_reason="A plane joint has no lift.",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="Value of Table 4.4.8 of GB 50017-2017.",
                **_POS,
            ),
            Param(
                "branch_line_stiffness",
                "Line stiffness E·I/l of the branch at the joint, for the rigid joint test.",
                unit="kN*m",
                symbol="i_b",
                required=False,
                **_POS,
            ),
            Param(
                "chord_line_stiffness",
                "Line stiffness E·I/l of the chord at the joint, for the rigid joint test.",
                unit="kN*m",
                symbol="i_c",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "in_plane_stiffness", "Joint stiffness for in-plane bending of the branch, per radian.", "kN*m", "K_m"
            ),
            Output("axial_stiffness", "Joint stiffness for axial force in the branch.", "kN/mm", "K_n"),
            Output(
                "out_of_plane_stiffness",
                "X joint stiffness for out-of-plane bending of the branch, per radian.",
                "kN*m",
                "K_mo",
            ),
            Output("stiffness_ratio", "In-plane stiffness divided by the branch line stiffness.", "1", "K_m/i_b"),
            Output("rigid_limit", "60/(1 + G).", "1", "60/(1+G)"),
            Output("line_stiffness_ratio", "G = i_b/i_c.", "1", "G"),
            Output("beta", "Branch to chord diameter ratio.", "1", "β", intermediate=True),
            Output("gamma", "Chord radius to wall thickness ratio.", "1", "γ", intermediate=True),
            Output("tau", "Branch to chord wall thickness ratio.", "1", "τ", intermediate=True),
        ),
        formulas=(
            "β = d/D, γ = D/(2T), τ = t/T",
            "T, Y: K_n = 0.105·E·D·(sinθ)^(−2.36)·γ^(−1.90)·τ^(−0.12)·e^(2.44β)",
            "T, Y: K_m = 0.362·E·D³·(sinθ)^(−1.47)·γ^(−1.79)·τ^(−0.08)·β^2.29",
            "X: K_n = 0.952·E·D·(sinθ)^(−1.74)·γ^(0.97β^2.58 − 2.65)·exp(1.16β)",
            "X: K_m = 0.303·E·D³·β^2.35·γ^(0.3β^13.62 − 1.75)·(sinθ)^(2.89β − 2.52)",
            "X: K_mo = 2.083·E·D³·(sinθ)^(−1.23)·(cosφ')^6.85·γ^(−2.44)·β^2.27",
            "rigid if K_m/i_b ≥ 60/(1 + G), G = i_b/i_c",
        ),
        assumptions=(
            "Bending stiffness is moment per radian of rotation of the branch relative to the chord.",
            "In a Vierendeel truss with an odd number of panels the test is made at the joints next to midspan.",
        ),
        limitations=(
            "Circular tubes only. The square and rectangular tube expressions of H.0.2 are not included.",
            "Empirical expressions: outside the stated ranges of θ, β, γ and τ the calculation is refused.",
            "Joint strength is a separate check under chapter 13.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-3609", "mechanical/G-6506"),
        formula=_formula,
    )
)
