"""mechanical/C-5002 — Modulus of subgrade reaction from the elastic modulus of the soil (IS 2950, UFC 3-220-20)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import ufc_mechanics
from ._gb import positive
from ._raft import SPRINGS, is2950

CALC_ID = "mechanical/C-5002"
SCOPE = "For one layer of soil that is alike below the footing, with one elastic modulus and one Poisson's ratio."


def _formula(v, ctx):
    es, nu, b = v["soil_modulus"], v["poisson"], v["width"]
    plate = es / (1.0 - nu**2)
    given = [v["concrete_modulus"], v["thickness"], v["moment_of_inertia"]]
    result = {}
    if v["rule"] == "beam_stiffness":
        if given[0] is None or (given[1] is None) == (given[2] is None):
            raise CalcError(
                "missing_input" if given[0] is None or given[1] is given[2] else "invalid_value",
                f"{CALC_ID}: beam_stiffness needs concrete_modulus and either thickness or moment_of_inertia.",
                hint="thickness stands for a rectangular section of the given width.",
            )
        inertia = b * (v["thickness"] / 1000.0) ** 3 / 12.0 if given[2] is None else given[2] / 1e12
        ratio = es * b**4 / (given[0] * inertia)
        k = 0.65 * ratio ** (1.0 / 12.0) * plate / b
        result = {"stiffness_ratio": ratio, "factor": 0.65 * ratio ** (1.0 / 12.0)}
    else:
        if any(x is not None for x in given):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: settlement uses no stiffness of the beam.",
                hint="Leave out concrete_modulus, thickness and moment_of_inertia, or choose beam_stiffness.",
            )
        k = plate / (b * v["influence_factor"])
        result = {"factor": 1.0 / v["influence_factor"]}
    return {"subgrade_modulus": k, "line_modulus": k * b, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Modulus of subgrade reaction from the elastic modulus of the soil (IS 2950, UFC 3-220-20)",
        version="1.0.0",
        summary="Modulus of subgrade reaction of a beam or a raft from the elastic modulus of the soil, with the twelfth-root formula of IS 2950 that goes back to Vesic, or from the elastic settlement.",
        keywords=(
            "modulus of subgrade reaction",
            "coefficient of subgrade reaction",
            "Vesic formula",
            "elastic modulus of soil",
            "raft foundation",
            "beam on elastic foundation",
            "基床系数",
            "弹性模量",
            "Vesic 公式",
            "文克勒地基",
            "筏形基础",
            "IS 2950",
        ),
        inputs=(
            Param(
                "rule",
                "beam_stiffness: formula of IS 2950 with the stiffness of the beam or raft. settlement: pressure over the elastic settlement.",
                kind="choice",
                choices=("beam_stiffness", "settlement"),
            ),
            positive("soil_modulus", "Elastic modulus of the soil.", "MPa", "E_s"),
            Param(
                "poisson",
                "Poisson's ratio of the soil.",
                unit="1",
                symbol="μ",
                default=0.3,
                default_reason="usual value for sand and for drained clay; use 0.5 for saturated clay under a quick load",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive("width", "Width of the beam or raft.", "m", "B"),
            positive("concrete_modulus", "Elastic modulus of the beam or raft, for beam_stiffness.", "MPa", "E", False),
            positive("thickness", "Thickness of a beam or raft with a rectangular section.", "mm", "t", False),
            positive(
                "moment_of_inertia",
                "Second moment of area of the whole section, in place of thickness.",
                "mm**4",
                "I",
                False,
            ),
            positive(
                "influence_factor",
                "Influence factor of the settlement, for the rule settlement.",
                "1",
                "I_w",
                False,
                default=0.82,
                default_reason="a stiff square footing, from IS 2950; mechanical/C-3101 lists other shapes",
            ),
        ),
        outputs=(
            Output("subgrade_modulus", "Modulus of subgrade reaction.", "MPa/m", "k_s"),
            Output("line_modulus", "Modulus per metre of beam: pressure times width over settlement.", "MPa", "k_B"),
            Output("factor", "Factor in front of the plate modulus over the width.", "1", "C_k"),
            Output("stiffness_ratio", "Stiffness of the soil over that of the beam.", "1", "R_E"),
        ),
        formulas=(
            "k_s = C_k·E_s/((1 − μ²)·B)",
            "beam_stiffness: C_k = 0.65·R_E^(1/12), R_E = E_s·B⁴/(E·I)",
            "I = B·t³/12 for a rectangular section",
            "settlement: C_k = 1/I_w",
            "k_B = k_s·B",
        ),
        assumptions=(
            SPRINGS,
            "The soil reaches down without a hard layer near the base. A hard layer makes the ground stiffer.",
        ),
        limitations=(
            SCOPE,
            "The modulus is no property of the soil alone. It falls with the width of the footing, and it is higher near the edges of a raft.",
            "Both formulas give quick settlement only. Add slow settlement of clay with mechanical/C-5003.",
        ),
        sources=(
            is2950(
                "Appendix A, A-2.1, and Appendix B, B-3.3",
                "Influence factor of a square plate and the twelfth-root formula.",
            ),
            ufc_mechanics("5-4.5.2", "Modulus from the elastic settlement."),
        ),
        related=(
            "mechanical/C-5001",
            "mechanical/C-5003",
            "mechanical/C-5004",
            "mechanical/C-3101",
        ),
        formula=_formula,
    )
)
