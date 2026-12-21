"""mechanical/G-8509 — capacity-design forces of the performance-based seismic design of GB 50017 chapter 17: beam
and column shear at plastic hinges, axial force in the beam of a brace system and the unbalanced vertical force on
the beam of a chevron or V brace."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2302_gb_axial_stability import COEFFICIENTS, stability_factor

CALC_ID = "mechanical/G-8509"
ROOF_FACTOR = 0.5

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="17.2.4, expressions (17.2.4-1) to (17.2.4-6), and 17.2.5, expression (17.2.5-5)",
    note="Beam shear at the plastic hinges of a frame: V_pb = V_Gb + (W_Eb,A·f_y + W_Eb,B·f_y)/l_n; column shear "
    "V_pc = V_Gc + (W_Ec,A·f_y + W_Ec,B·f_y)/h_n; W_E by table 17.2.2-2. Beam of a brace system as a beam-column with "
    "N = A_br1·f_y·cos α_1 − η·φ·A_br2·f_y·cos α_2; residual factor of the compression brace η = 0.65 + "
    "0.35·tanh(4 − 10.5λ_n,br), λ_n,br = (λ_br/π)·√(f_y/E). Chevron and V braces: vertical unbalanced force "
    "V = η_red·(1 − η·φ)·A_br·f_y·sin α, η_red = 1.25 − 0.75·V_P,F/V_br,k within 0.3 to 1.0; 50 % for the top storey "
    "and roof rooms. Method cited; text not reproduced. Formula images checked against a public online copy of "
    "GB 50017-2017 on 2026-12-21.",
)
GB_50017_D = Source(
    title="GB 50017-2017, Standard for design of steel structures",
    publisher="MOHURD",
    license_status="method_cited",
    section="7.2.1 and appendix D",
    note="Stability factor φ of section classes a to d from the normalised slenderness, as in G-2302.",
)


def residual_factor(lam_n: float) -> float:
    """η of expression (17.2.4-3)."""
    return 0.65 + 0.35 * math.tanh(4.0 - 10.5 * lam_n)


def _formula(v, ctx):
    member = v["member"]
    out = {}
    if member in ("frame_beam", "column"):
        need = ("modulus_end_a", "modulus_end_b", "clear_length")
        if any(v[k] is None for k in need):
            raise CalcError(
                "missing_input",
                "The plastic-hinge shear needs W_E at both ends and the clear length.",
                hint="Enter modulus_end_a, modulus_end_b and clear_length.",
            )
        fy = v["yield_strength"]
        moments = (v["modulus_end_a"] + v["modulus_end_b"]) * fy / 1e6
        out["end_moment_sum"] = moments
        out["hinge_shear"] = v["gravity_shear"] + moments / (v["clear_length"] / 1e3)
        return out

    fy, e = v["yield_strength"], v["elastic_modulus"]
    if v["slenderness"] is None or v["section_class"] is None:
        raise CalcError(
            "missing_input",
            "The brace system needs the brace slenderness and its section class for φ.",
            hint="Enter slenderness and section_class.",
        )
    lam_n = v["slenderness"] / math.pi * math.sqrt(fy / e)
    eta = residual_factor(lam_n)
    phi = stability_factor(lam_n, v["section_class"])
    out.update(normalised_slenderness=lam_n, residual_factor=eta, stability_factor=phi)
    if v["upper_brace_area"] is not None:
        if v["lower_brace_area"] is None:
            raise CalcError(
                "missing_input",
                "N of (17.2.4-2) needs the areas of both the upper and the lower braces.",
                hint="Enter lower_brace_area (0 if there is none).",
            )
        a1, a2 = math.radians(v["upper_brace_angle"]), math.radians(v["lower_brace_angle"])
        out["beam_axial_force"] = (
            v["upper_brace_area"] * fy * math.cos(a1) - eta * phi * v["lower_brace_area"] * fy * math.cos(a2)
        ) / 1e3
    if member == "chevron_beam":
        if v["brace_area"] is None:
            raise CalcError(
                "missing_input",
                "The unbalanced force needs the brace area.",
                hint="Enter brace_area.",
            )
        if v["frame_mechanism_strength"] is not None and v["brace_lateral_strength"] is not None:
            red = 1.25 - 0.75 * v["frame_mechanism_strength"] / v["brace_lateral_strength"]
            red = min(1.0, max(0.3, red))
        else:
            red = 1.0
            ctx.warn(
                "no_reduction",
                "η_red is taken as 1.0; enter V_P,F and V_br,k to use the reduction of (17.2.4-6).",
            )
        force = red * (1.0 - eta * phi) * v["brace_area"] * fy * math.sin(math.radians(v["brace_angle"])) / 1e3
        if v["top_storey"] == "yes":
            force *= ROOF_FACTOR
        out["reduction_factor"] = red
        out["unbalanced_force"] = force
    elif "beam_axial_force" not in out:
        raise CalcError(
            "missing_input",
            "The beam of a brace system needs the upper and lower brace areas.",
            hint="Enter upper_brace_area and lower_brace_area.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic capacity-design forces of beams, columns and brace beams (GB 50017 ch. 17)",
        version="1.0.0",
        summary=(
            "Capacity-design forces of the performance-based seismic design of GB 50017 chapter 17: the shear at "
            "the plastic hinges of a frame beam (17.2.4-1) or column (17.2.5-5), the axial force in the beam of a "
            "brace system from the tension brace and the residual capacity of the compression brace (17.2.4-2 to "
            "-4), and the vertical unbalanced force on the beam of a chevron or V brace (17.2.4-5, -6)."
        ),
        keywords=(
            "plastic hinge beam shear capacity design",
            "column shear plastic hinge",
            "compression brace residual capacity",
            "chevron brace unbalanced force GB 50017",
            "能力设计 梁端剪力",
            "性能化设计 柱端剪力",
            "受压支撑剩余承载力系数",
            "人字形支撑 竖向不平衡力 性能化",
        ),
        inputs=(
            Param(
                "member",
                "What to find: frame_beam (17.2.4-1), column (17.2.5-5), brace_beam (17.2.4-2) or chevron_beam "
                "(17.2.4-5 and, if the brace areas are given, 17.2.4-2).",
                kind="choice",
                choices=("frame_beam", "column", "brace_beam", "chevron_beam"),
            ),
            Param("yield_strength", "Yield strength of the steel.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "modulus_end_a",
                "W_E at end A of the beam or column (table 17.2.2-2).",
                unit="mm**3",
                symbol="W_E,A",
                required=False,
                **_POS,
            ),
            Param(
                "modulus_end_b",
                "W_E at end B of the beam or column.",
                unit="mm**3",
                symbol="W_E,B",
                required=False,
                **_POS,
            ),
            Param(
                "clear_length",
                "Clear span l_n of the beam or clear height h_n of the column.",
                unit="mm",
                symbol="l_n",
                required=False,
                **_POS,
            ),
            Param(
                "gravity_shear",
                "Shear V_Gb or V_Gc from the representative gravity load.",
                unit="kN",
                symbol="V_G",
                default=0.0,
                default_reason="none unless entered",
                hard_min=0.0,
            ),
            Param("slenderness", "Least slenderness λ_br of the braces.", symbol="λ_br", required=False, **_POS),
            Param(
                "section_class",
                "GB 50017 section class of the braces for φ.",
                kind="choice",
                choices=tuple(COEFFICIENTS),
                required=False,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of steel.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="the value of GB 50017 table 4.4.8",
                **_POS,
            ),
            Param(
                "upper_brace_area",
                "Area A_br1 of the brace in tension (upper storey) at the beam.",
                unit="mm**2",
                symbol="A_br1",
                required=False,
                **_POS,
            ),
            Param(
                "lower_brace_area",
                "Area A_br2 of the brace in compression (lower storey) at the beam.",
                unit="mm**2",
                symbol="A_br2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "upper_brace_angle",
                "Angle α_1 between the upper brace and the beam.",
                unit="deg",
                symbol="α_1",
                default=45.0,
                default_reason="a common layout; enter the actual angle",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "lower_brace_angle",
                "Angle α_2 between the lower brace and the beam.",
                unit="deg",
                symbol="α_2",
                default=45.0,
                default_reason="a common layout; enter the actual angle",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "brace_area",
                "Area A_br of each chevron or V brace.",
                unit="mm**2",
                symbol="A_br",
                required=False,
                **_POS,
            ),
            Param(
                "brace_angle",
                "Angle α between the chevron braces and the beam.",
                unit="deg",
                symbol="α",
                default=45.0,
                default_reason="a common layout; enter the actual angle",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "frame_mechanism_strength",
                "V_P,F, lateral strength of the frame forming its own sway mechanism.",
                unit="kN",
                symbol="V_P,F",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "brace_lateral_strength",
                "V_br,k, lateral strength provided by the chevron braces when they buckle.",
                unit="kN",
                symbol="V_br,k",
                required=False,
                **_POS,
            ),
            Param(
                "top_storey",
                "Beam of the top storey or of a roof room (50 % of the unbalanced force): yes or no.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an intermediate storey",
            ),
        ),  # fmt: skip
        outputs=(
            Output("hinge_shear", "V_pb or V_pc at the plastic hinges.", "kN", "V_p"),
            Output("beam_axial_force", "N in the beam of the brace system.", "kN", "N"),
            Output("unbalanced_force", "Vertical unbalanced force V on the chevron or V brace beam.", "kN", "V"),
            Output("end_moment_sum", "(W_E,A + W_E,B)·f_y.", "kN*m", intermediate=True),
            Output("reduction_factor", "η_red.", "1", "η_red", intermediate=True),
            Output("residual_factor", "η of the compression brace.", "1", "η", intermediate=True),
            Output("stability_factor", "φ of the brace.", "1", "φ", intermediate=True),
            Output("normalised_slenderness", "λ_n,br.", "1", "λ_n,br", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "V_pb = V_Gb + (W_Eb,A·f_y + W_Eb,B·f_y)/l_n",
            "V_pc = V_Gc + (W_Ec,A·f_y + W_Ec,B·f_y)/h_n",
            "N = A_br1·f_y·cos α_1 − η·φ·A_br2·f_y·cos α_2",
            "η = 0.65 + 0.35·tanh(4 − 10.5λ_n,br),   λ_n,br = (λ_br/π)·√(f_y/E)",
            "V = η_red·(1 − η·φ)·A_br·f_y·sin α,   × 0.5 for the top storey",
            "η_red = 1.25 − 0.75·V_P,F/V_br,k,   0.3 ≤ η_red ≤ 1.0",
        ),
        assumptions=(
            "φ of the compression brace is found from the same least slenderness λ_br as η.",
            "Without V_P,F and V_br,k, η_red is taken as its upper limit 1.0.",
            "A_br1 is the brace in tension and A_br2 the brace in compression at the beam.",
        ),
        limitations=(
            "Buckling-restrained braces (17.2.4-4 item 3) and the beam-column check itself are not covered.",
            "The strong-column checks (17.2.5-1 to -4) are not covered; see G-8502 for GB 50011.",
        ),
        sources=(GB_50017, GB_50017_D),
        related=("mechanical/G-8510", "mechanical/G-8505", "mechanical/G-2302"),
        formula=_formula,
    )
)
