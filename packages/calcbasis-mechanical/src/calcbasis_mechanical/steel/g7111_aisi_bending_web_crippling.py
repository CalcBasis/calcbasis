"""mechanical/G-7111 — bending together with web crippling in cold-formed members, AISI S100-16 H3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import available, basis_param, s100

CALC_ID = "mechanical/G-7111"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
# coefficient on P/P_n, limit, factors φ (LRFD), Ω (ASD), φ (LSD)
SHAPES = {
    "single_web": (0.91, 1.33, (0.90, 1.70, 0.75)),
    "back_to_back": (0.88, 1.46, (0.90, 1.70, 0.75)),
    "nested_z": (0.86, 1.65, (0.90, 1.70, 0.80)),
}
BENDING = (0.90, 1.67, 0.90)


def _formula(v, ctx):
    shape, basis = v["shape"], v["design_basis"]
    coefficient, limit, factors = SHAPES[shape]
    ratio_p = v["concentrated_load"] / v["nominal_web_strength"]
    ratio_m = v["bending_moment"] / v["nominal_moment"]
    total = coefficient * ratio_p + ratio_m
    allowed = available(limit, basis, factors)
    moment = available(v["nominal_moment"], basis, BENDING)
    out = {
        "interaction_sum": total,
        "interaction_limit": allowed,
        "interaction_utilisation": total / allowed,
        "available_moment": moment,
        "bending_utilisation": v["bending_moment"] / moment,
        "load_ratio": ratio_p,
        "moment_ratio": ratio_m,
        "load_with_moment": max(0.0, (allowed - ratio_m) / coefficient * v["nominal_web_strength"]),
    }
    use = max(out["interaction_utilisation"], out["bending_utilisation"])
    if v["available_web_strength"] is not None:
        if v["available_web_strength"] > v["nominal_web_strength"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the available web strength is larger than the nominal one. No result is returned.",
                hint="P_a is φ_w·P_n for LRFD and LSD or P_n/Ω_w for ASD.",
            )
        out["web_utilisation"] = v["concentrated_load"] / v["available_web_strength"]
        use = max(use, out["web_utilisation"])
    else:
        ctx.warn(
            "web_alone_not_checked",
            "P ≤ P_a was not checked, because available_web_strength was not given. The code requires it too.",
        )
    if shape == "nested_z":
        ctx.warn(
            "nested_z_limits",
            "The rule for nested Z-shapes needs h/t ≤ 150, N/t ≤ 140, F_y ≤ 483 MPa, R/t ≤ 5.5, webs in contact, a ratio of "
            "the thicknesses up to 1.3, and two 12.7 mm bolts in the web at each end and in the flanges at the support.",
        )
    out["utilisation"] = use
    if use > 1.0 and not math.isclose(use, 1.0, rel_tol=1e-9):
        ctx.warn(
            "strength_exceeded",
            f"The largest utilisation is {use:.2f}. The web needs a stiffener or a thicker section.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cold-formed beam: bending together with web crippling (AISI S100)",
        version="1.0.0",
        summary=(
            "Interaction of a bending moment with a concentrated load or reaction on the unreinforced web of a cold-formed "
            "steel beam by AISI S100-16 section H3, for LRFD, ASD and LSD."
        ),
        keywords=(
            "combined bending and web crippling",
            "AISI S100 H3",
            "cold-formed web crippling interaction",
            "nested Z purlin support check",
            "back-to-back C-section web crippling",
            "purlin interior support reaction",
            "冷弯薄壁 弯曲与腹板压屈",
            "美标冷弯型钢 腹板压屈 相互作用",
            "AISI 腹板局部压屈 弯矩",
        ),
        inputs=(
            Param(
                "shape",
                "single_web: C, Z, hat and similar. back_to_back: I-section of two C-sections. nested_z: two nested Z-shapes.",
                kind="choice",
                choices=tuple(SHAPES),
            ),
            basis_param(),
            Param(
                "concentrated_load",
                "Required strength for the concentrated load or reaction.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
            ),
            Param(
                "bending_moment",
                "Required moment at or next to the load, without its sign.",
                unit="kN*m",
                symbol="M",
                hard_min=0.0,
            ),
            Param(
                "nominal_web_strength",
                "Nominal web crippling strength without moment, all webs, by section G5.",
                unit="kN",
                symbol="P_n",
                **_POS,
            ),
            Param(
                "nominal_moment",
                "Nominal moment strength for local buckling at yield, by section F3.",
                unit="kN*m",
                symbol="M_no",
                **_POS,
            ),
            Param(
                "available_web_strength",
                "Available web crippling strength, φ_w·P_n or P_n/Ω_w, to check the load alone.",
                unit="kN",
                symbol="P_a",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("utilisation", "Largest utilisation of the checks made.", "1", "U"),
            Output("interaction_utilisation", "Interaction sum over its limit.", "1", "U_i"),
            Output("interaction_sum", "Interaction sum.", "1", "S"),
            Output("interaction_limit", "Limit of the interaction sum.", "1", "S_a"),
            Output("bending_utilisation", "Moment over the available moment.", "1", "U_m"),
            Output("web_utilisation", "Load over the available web strength.", "1", "U_p"),
            Output("available_moment", "Available moment strength.", "kN*m", "M_ao"),
            Output("load_with_moment", "Largest load that the interaction allows with this moment.", "kN", "P_M"),
            Output("load_ratio", "Load over the nominal web strength.", "1", "ρ_P", intermediate=True),
            Output("moment_ratio", "Moment over the nominal moment strength.", "1", "ρ_M", intermediate=True),
        ),
        formulas=(
            "0.91·P/P_n + M/M_no ≤ 1.33·φ (single web)",
            "0.88·P/P_n + M/M_no ≤ 1.46·φ (back to back)",
            "0.86·P/P_n + M/M_no ≤ 1.65·φ (nested Z)",
            "φ = 0.90 (LRFD), 1/Ω = 1/1.70 (ASD)",
            "M ≤ M_ao = φ_b·M_no, φ_b = 0.90 or 1/1.67; P ≤ P_a",
        ),
        assumptions=(
            "LSD (Canada) uses φ = 0.75, and 0.80 for nested Z-shapes.",
            "Without web stiffeners at the load. P_n and M_no are found before, for example M_no with mechanical/G-7106.",
        ),
        limitations=(
            "Decks and beams with two or more single webs need no interaction check at interior supports when adjacent webs "
            "are braced and at most 254 mm apart. The result is then on the safe side.",
            "Deflection, shear and lateral buckling are not checked.",
        ),
        sources=(s100("H3 (H3-1 to H3-3), F3"),),
        related=("mechanical/G-7106", "mechanical/G-7109", "mechanical/G-7009", "mechanical/G-7115"),
        formula=_formula,
    )
)
