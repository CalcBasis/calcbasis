"""mechanical/G-3506 — torsional characteristic length a = √(E·C_w/(G·J)) of an open section."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3506"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

THEORY = Source(
    title="Non-uniform torsion of thin-walled open sections (Vlasov theory; Timoshenko and Gere, Theory of "
    "Elastic Stability)",
    license_status="public_domain",
    note="The governing equation G·J·φ′ − E·C_w·φ‴ = T has the characteristic length a = √(E·C_w/(G·J)). The "
    "ratio L/a tells how the torque is shared: warping restraint dominates in short members, St Venant shear in "
    "long ones. The same length is used in AISC Design Guide 9 (method cited).",
)


def _formula(v, ctx):
    a = math.sqrt(v["elastic_modulus"] * v["warping_constant"] / (v["shear_modulus"] * v["torsion_constant"]))
    out = {"characteristic_length": a}
    if v["length"] is not None:
        out["length_ratio"] = v["length"] / a
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsional characteristic length of an open section",
        version="1.0.0",
        summary=(
            "The length a = √(E·C_w/(G·J)) that characterises how an open section such as an I-beam or channel "
            "resists torque. A member much shorter than a carries torque mainly by flange bending (warping), "
            "a member much longer mainly by St Venant shear. With the member length it returns L/a, the "
            "parameter of the torsion charts and formulae."
        ),
        keywords=(
            "torsion",
            "warping",
            "characteristic length",
            "L/a",
            "open section torsion",
            "warping constant",
            "St Venant",
            "Design Guide 9",
            "扭转特征长度",
            "约束扭转",
            "翘曲",
            "开口截面扭转",
        ),
        inputs=(
            Param("warping_constant", "Warping constant of the section.", unit="mm**6", symbol="C_w", **_POS),
            Param("torsion_constant", "St Venant torsion constant.", unit="mm**4", symbol="J", **_POS),
            Param(
                "length",
                "Member length between torsional supports. Optional.",
                unit="mm",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="a round value for steel; standards give 200,000 to 210,000 MPa, and only the "
                "ratio E/G matters here",
                **_POS,
            ),
            Param(
                "shear_modulus",
                "Shear modulus of steel.",
                unit="MPa",
                symbol="G",
                default=77000.0,
                default_reason="E/(2·(1 + 0.3)) for the default E",
                **_POS,
            ),
        ),
        outputs=(
            Output("characteristic_length", "a = √(E·C_w/(G·J)).", "mm", "a"),
            Output(
                "length_ratio",
                "L/a (when the length is given). Below about 0.5 warping carries nearly all the torque; above "
                "about 6 St Venant torsion does, away from the supports and loads.",
                "1",
                "L/a",
            ),
        ),
        formulas=("a = √(E·C_w/(G·J))", "L/a"),
        assumptions=("Thin-walled open section of constant shape along the member.",),
        limitations=(
            "Closed sections have negligible warping; use G-3509 for them.",
            "The twist, bimoment and stresses themselves need the solution for the load and support case, which "
            "is not given here.",
        ),
        sources=(THEORY,),
        related=("mechanical/G-3509", "mechanical/G-3301", "mechanical/G-1201"),
        formula=_formula,
    )
)
