"""mechanical/J-6503 — mechanically jointed timber beam, gamma method (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, en1995, missing

CALC_ID = "mechanical/J-6503"


def _formula(v, ctx):
    third = [v[key] for key in ("width_3", "depth_3", "modulus_3", "spacing_3", "slip_3")]
    if any(value is not None for value in third) and any(value is None for value in third):
        raise missing(CALC_ID, "a bottom part needs its width, depth, modulus, spacing and slip.", "Give all five.")
    reach = 1000.0 * v["span"] * {"simple": 1.0, "continuous": 0.8, "cantilever": 2.0}[v["support"]]

    def joined(stiffness, spacing, slip):
        return 1.0 / (1.0 + math.pi**2 * stiffness * spacing / (slip * reach**2))

    tall_1, tall_2, tall_3 = v["depth_1"], v["depth_2"], third[1] or 0.0
    axial_1 = v["modulus_1"] * v["width_1"] * tall_1
    axial_2 = v["modulus_2"] * v["width_2"] * tall_2
    axial_3 = 0.0 if third[0] is None else third[2] * third[0] * tall_3
    gamma_1 = joined(axial_1, v["spacing_1"], v["slip_1"])
    gamma_3 = 0.0 if third[0] is None else joined(axial_3, third[3], third[4])
    pull_1, pull_3 = gamma_1 * axial_1, gamma_3 * axial_3
    shift = (pull_1 * (tall_1 + tall_2) - pull_3 * (tall_2 + tall_3)) / (2.0 * (pull_1 + axial_2 + pull_3))
    arm_1, arm_3 = (tall_1 + tall_2) / 2.0 - shift, (tall_2 + tall_3) / 2.0 + shift
    stiffness = (axial_1 * tall_1**2 + axial_2 * tall_2**2 + axial_3 * tall_3**2) / 12.0
    stiffness += pull_1 * arm_1**2 + axial_2 * shift**2 + pull_3 * arm_3**2
    curve, slope = 1e6 * v["moment"] / stiffness, 1000.0 * v["shear"] / stiffness
    below = min(max(tall_2 / 2.0 + shift, 0.0), tall_2)  # web below the neutral axis
    static = pull_3 * arm_3 + v["modulus_2"] * v["width_2"] * below * (tall_2 / 2.0 + shift - below / 2.0)
    modulus_3 = third[2] or 0.0
    return {
        "effective_stiffness": stiffness / 1e9,
        "gamma_1": gamma_1,
        "gamma_3": gamma_3,
        "axis_shift": shift,
        "axial_stress_1": gamma_1 * v["modulus_1"] * arm_1 * curve,
        "bending_stress_1": 0.5 * v["modulus_1"] * tall_1 * curve,
        "axial_stress_2": v["modulus_2"] * abs(shift) * curve,
        "bending_stress_2": 0.5 * v["modulus_2"] * tall_2 * curve,
        "axial_stress_3": gamma_3 * modulus_3 * arm_3 * curve,
        "bending_stress_3": 0.5 * modulus_3 * tall_3 * curve,
        "shear_stress": static * slope / v["width_2"],
        "fastener_force_1": pull_1 * arm_1 * v["spacing_1"] * slope / 1000.0,
        "fastener_force_3": pull_3 * arm_3 * (third[3] or 0.0) * slope / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mechanically jointed timber beam, gamma method (Eurocode 5)",
        version="1.0.0",
        summary="Effective bending stiffness, stresses and fastener forces of a T, I or box beam whose timber parts are nailed, screwed or doweled together.",
        keywords=(
            "gamma method",
            "mechanically jointed beam",
            "composite timber beam",
            "slip",
            "effective stiffness",
            "γ法",
            "组合梁",
            "有效抗弯刚度",
            "滑移",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param("width_1", "Width of the top part.", unit="mm", symbol="b_1", hard_min=0.0, hard_min_exclusive=True),
            Param("depth_1", "Depth of the top part.", unit="mm", symbol="h_1", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "modulus_1",
                "Mean modulus of elasticity of the top part.",
                unit="MPa",
                symbol="E_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width_2",
                "Width of the web, for a box the sum of both webs.",
                unit="mm",
                symbol="b_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("depth_2", "Depth of the web.", unit="mm", symbol="h_2", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "modulus_2",
                "Mean modulus of elasticity of the web.",
                unit="MPa",
                symbol="E_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width_3",
                "Width of the bottom part. Leave out for a T section.",
                unit="mm",
                symbol="b_3",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth_3",
                "Depth of the bottom part.",
                unit="mm",
                symbol="h_3",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus_3",
                "Mean modulus of elasticity of the bottom part.",
                unit="MPa",
                symbol="E_3",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing_1",
                "Spacing of the fasteners in the top joint. For several rows the spacing of all of them put in one row.",
                unit="mm",
                symbol="s_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slip_1",
                "Slip modulus of one fastener in the top joint: K_ser for deflection, K_u for strength, from mechanical/J-7213.",
                unit="N/mm",
                symbol="K_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing_3",
                "The same spacing in the bottom joint.",
                unit="mm",
                symbol="s_3",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slip_3",
                "The same slip modulus in the bottom joint.",
                unit="N/mm",
                symbol="K_3",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("span", "Span of the beam.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "support",
                "simple: one span. continuous: 0.8 of the span counts. cantilever: twice its length counts.",
                kind="choice",
                choices=("simple", "continuous", "cantilever"),
                required=False,
                default="simple",
                default_reason="one span",
            ),
            Param(
                "moment",
                "Bending moment.",
                unit="kN*m",
                symbol="M",
                required=False,
                default=0.0,
                default_reason="only the stiffness is wanted",
                hard_min=0.0,
            ),
            Param(
                "shear",
                "Shear force.",
                unit="kN",
                symbol="V",
                required=False,
                default=0.0,
                default_reason="only the stiffness is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("effective_stiffness", "Effective bending stiffness.", "kN*m**2", "EI_ef"),
            Output("gamma_1", "Share of the full composite action of the top part.", "1", "γ_1"),
            Output("gamma_3", "The same of the bottom part, 0 without one.", "1", "γ_3"),
            Output("axis_shift", "Distance of the neutral axis above the middle of the web.", "mm", "a"),
            Output("axial_stress_1", "Stress in the middle of the top part.", "MPa", "σ_1"),
            Output("bending_stress_1", "Bending part at the edge of the top part.", "MPa", "σ_m1"),
            Output("axial_stress_2", "Stress in the middle of the web.", "MPa", "σ_2"),
            Output("bending_stress_2", "Bending part at the edge of the web.", "MPa", "σ_m2"),
            Output("axial_stress_3", "Stress in the middle of the bottom part.", "MPa", "σ_3"),
            Output("bending_stress_3", "Bending part at the edge of the bottom part.", "MPa", "σ_m3"),
            Output("shear_stress", "Largest shear stress in the web.", "MPa", "τ_2"),
            Output("fastener_force_1", "Force on one fastener in the top joint.", "kN", "F_1"),
            Output("fastener_force_3", "Force on one fastener in the bottom joint.", "kN", "F_3"),
        ),
        formulas=(
            "EI_ef = Σ(E_i·I_i + γ_i·E_i·A_i·a_i²), γ_2 = 1",
            "γ_i = 1/(1 + π²·E_i·A_i·s_i/(K_i·l²)), i = 1 and 3",
            "a = (γ_1·E_1·A_1·(h_1 + h_2) - γ_3·E_3·A_3·(h_2 + h_3))/(2·Σ(γ_i·E_i·A_i))",
            "σ_i = γ_i·E_i·a_i·M/EI_ef, σ_mi = 0.5·E_i·h_i·M/EI_ef",
            "τ_2 = (γ_3·E_3·A_3·a_3 + 0.5·E_2·b_2·h²)·V/(b_2·EI_ef), h = h_2/2 + a",
            "F_i = γ_i·E_i·A_i·a_i·s_i·V/EI_ef",
        ),
        assumptions=(
            "The parts lie on top of each other, run the full length or have glued joints, and stay elastic.",
            "The moment follows a sine or a parabola along the span.",
            "The spacing of the fasteners is even. If it follows the shear force, use a mean value, with the widest at most 4 times the closest.",
        ),
        limitations=(
            EC5_SCOPE,
            "Equation B.9 prints h_2 for the depth of the web in the shear stress. Equilibrium and Figure B.1 ask for h, the part of the web below the neutral axis, and that is what is used here.",
            "For the final state divide each modulus by 1 + k_def and take the slip modulus after creep (mechanical/J-7213).",
            "Check the sum of the axial and bending stresses of each part with mechanical/J-6405.",
        ),
        sources=(en1995("9.1.3, Annex B", "Equations B.1 to B.10."),),
        related=(
            "mechanical/J-7213",
            "mechanical/J-6405",
            "mechanical/J-5103",
        ),
        formula=_formula,
    )
)
