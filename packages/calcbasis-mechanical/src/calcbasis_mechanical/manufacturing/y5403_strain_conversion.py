"""mechanical/Y-5403 — engineering and true strain, thickness and effective strain."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import PLASTICITY

CALC_ID = "mechanical/Y-5403"


def _formula(v, ctx):
    given = v["strain_kind"]
    first, second = v["major_strain"] / 100.0, v["minor_strain"]
    major = math.log1p(first) if given == "engineering" else first
    if second is None:
        minor = -0.5 * major
    else:
        minor = math.log1p(second / 100.0) if given == "engineering" else second / 100.0
        if minor > major + 1e-12:
            ctx.warn("order", "The minor strain is larger than the major one: exchange them.")
    through = -(major + minor)
    out = {
        "true_major": major,
        "true_minor": minor,
        "true_thickness": through,
        "engineering_major": 100.0 * math.expm1(major),
        "engineering_minor": 100.0 * math.expm1(minor),
        "thinning": -100.0 * math.expm1(through),
        "effective_strain": 2.0 / math.sqrt(3.0) * math.sqrt(major**2 + major * minor + minor**2),
    }
    if v["thickness"] is not None:
        out["final_thickness"] = v["thickness"] * math.exp(through)
    if v["engineering_stress"] is not None:
        if second is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the stress is only converted for uniaxial tension.",
                hint="Leave out the minor strain or the stress.",
            )
        out["true_stress"] = v["engineering_stress"] * math.exp(major)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Engineering and true strain, thickness and effective strain",
        version="1.0.0",
        summary="Converts the two strains in the plane of a sheet between engineering and true values and gives thickness strain, final thickness, effective strain and, for tension, the true stress.",
        keywords=(
            "true strain",
            "engineering strain",
            "thickness strain",
            "effective strain",
            "真应变",
            "工程应变",
            "厚向应变",
            "等效应变",
        ),
        inputs=(
            Param("strain_kind", "Kind of the strains given.", kind="choice", choices=("engineering", "true")),
            Param(
                "major_strain",
                "Larger strain in the plane of the sheet.",
                unit="percent",
                symbol="x_1",
                hard_max=1000.0,
                hard_min=-99.0,
            ),
            Param(
                "minor_strain",
                "Strain across it; leave out for uniaxial tension.",
                unit="percent",
                symbol="x_2",
                required=False,
                hard_max=1000.0,
                hard_min=-99.0,
            ),
            Param(
                "thickness",
                "Thickness before forming.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "engineering_stress",
                "Engineering stress along the major strain.",
                unit="MPa",
                symbol="s",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("true_major", "Major true strain.", "1", "ε_1"),
            Output("true_minor", "Minor true strain.", "1", "ε_2"),
            Output("true_thickness", "True thickness strain.", "1", "ε_3"),
            Output("engineering_major", "Major engineering strain.", "percent", "e_1"),
            Output("engineering_minor", "Minor engineering strain.", "percent", "e_2"),
            Output("thinning", "Loss of thickness.", "percent", "r_t"),
            Output("effective_strain", "Effective strain after von Mises.", "1", "ε_v"),
            Output("final_thickness", "Thickness after forming.", "mm", "t_1"),
            Output("true_stress", "True stress.", "MPa", "σ"),
        ),
        formulas=(
            "ε = ln(1 + e)",
            "ε_1 + ε_2 + ε_3 = 0",
            "t_1 = t·exp(ε_3), r_t = 1 − exp(ε_3)",
            "ε_v = 2/√3·√(ε_1² + ε_1·ε_2 + ε_2²)",
            "σ = s·(1 + e_1)",
        ),
        assumptions=(
            "The volume of the metal does not change; elastic strains are neglected.",
            "The effective strain holds for a straight strain path and isotropic sheet.",
        ),
        limitations=(
            "In a tensile test the conversion ends where the neck begins.",
            "For anisotropic sheet the minor strain in uniaxial tension is −r/(1 + r) times the major one, not half of it.",
        ),
        sources=(PLASTICITY,),
        related=(
            "mechanical/Y-5404",
            "mechanical/Y-5401",
            "mechanical/Y-5402",
        ),
        formula=_formula,
    )
)
