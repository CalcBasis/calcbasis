"""mechanical/V-3301 — allowable longitudinal compressive stress of a cylinder (ASME VIII-1 UG-23(b))."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v3003_sphere_external_pressure import E_MOD, FACTOR_B, THICKNESS

CALC_ID = "mechanical/V-3301"

UG23B = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UG-23(b): maximum allowable "
    "longitudinal compressive stress",
    license_status="method_cited",
    note="The allowable longitudinal compressive stress of a cylinder is the smaller of the allowable tensile "
    "stress S and factor B, found with A = 0.125/(R_o/t) from the external pressure chart of the material; in "
    "the elastic range B = A·E/2 = 0.0625·E·t/R_o. The code text was not read; the rule is restated from "
    "memory. The classical buckling stress of a perfect cylinder in axial compression, 0.605·E·t/R for "
    "ν = 0.3, is about ten times the elastic B. The material chart is not included: B is an input, and "
    "without it the elastic value is used and a note says so.",
)


def _formula(v, ctx):
    radius, t = v["outside_radius"], v["thickness"]
    if t >= radius:
        raise CalcError(
            "invalid_value",
            f"The thickness ({t:g} mm) is not less than the outside radius ({radius:g} mm): no such cylinder "
            "exists. No result is returned.",
            hint="Check the units, and whether a diameter was given as the radius.",
        )
    ratio = radius / t
    factor_a = 0.125 / ratio
    elastic = factor_a * v["elastic_modulus"] / 2.0
    factor_b = v["factor_b"]
    if factor_b is None:
        factor_b = elastic
        ctx.warn(
            "elastic_range_assumed",
            f"No factor B was given, so B = A·E/2 is used. It is valid only where A = {factor_a:.3g} lies on the "
            "elastic part of the material chart; for thicker shells read B from the chart, which is lower.",
        )
    elif factor_b > elastic * (1.0 + 1.0e-6):
        ctx.warn(
            "factor_b_above_elastic_line",
            f"B = {factor_b:.1f} MPa is above A·E/2 = {elastic:.1f} MPa, the elastic line that bounds every "
            "material chart: check the chart reading or the modulus.",
        )
    allowable = min(v["allowable_stress"], factor_b)
    out = {
        "allowable_compressive_stress": allowable,
        "factor_a": factor_a,
        "factor_b_used": factor_b,
        "buckling_governs": 1.0 if factor_b < v["allowable_stress"] else 0.0,
        "radius_thickness_ratio": ratio,
    }
    stress = v["compressive_stress"]
    if stress is not None:
        out["utilisation"] = stress / allowable
        if stress > allowable * (1.0 + 1.0e-9):
            ctx.warn(
                "compression_above_allowable",
                f"The compressive stress ({stress:.1f} MPa) exceeds the allowable ({allowable:.1f} MPa).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Allowable axial compressive stress of a cylinder (ASME VIII-1 UG-23(b))",
        version="1.1.0",
        summary=(
            "Maximum allowable longitudinal compressive stress of a cylindrical shell or skirt: the smaller of "
            "the allowable tensile stress and factor B at A = 0.125/(R_o/t), with the elastic value "
            "0.0625·E·t/R_o when no chart reading is given."
        ),
        keywords=(
            "allowable compressive stress",
            "axial compression",
            "UG-23",
            "factor B",
            "skirt buckling",
            "许用轴向压应力",
            "轴向压缩",
            "B值法",
            "裙座稳定",
        ),
        inputs=(
            Param(
                "outside_radius",
                "Outside radius of the cylinder.",
                unit="mm",
                symbol="R_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            THICKNESS,
            E_MOD,
            Param(
                "allowable_stress",
                "Allowable tensile stress of the material at the design temperature. A code value; no default.",
                unit="MPa",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            FACTOR_B,
            Param(
                "compressive_stress",
                "Longitudinal compressive stress to check (optional), for example from V-2011 or V-6101.",
                unit="MPa",
                symbol="σ_c",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("allowable_compressive_stress", "Smaller of S and B.", "MPa", "S_c"),
            Output("utilisation", "Compressive stress over the allowable.", "1", "σ_c/S_c"),
            Output("factor_a", "Factor A for the material chart.", "1", "A"),
            Output("factor_b_used", "Factor B used (input or elastic).", "MPa", "B", intermediate=True),
            Output("buckling_governs", "1 if B is below S, else 0.", "1", "i_B", intermediate=True),
            Output("radius_thickness_ratio", "R_o/t.", "1", "R_o/t", intermediate=True),
        ),
        formulas=(
            "A = 0.125/(R_o/t)",
            "B from the material chart at A; B = A·E/2 in the elastic range",
            "S_c = min(S, B)",
        ),
        assumptions=("Cylinder within the code's fabrication tolerances; stress uniform or from bending as a beam.",),
        limitations=(
            "The material charts are not included; B is an input.",
            "Occasional load increases (wind, earthquake) allowed by the code are not applied here.",
        ),
        sources=(UG23B,),
        related=("mechanical/V-3305", "mechanical/V-6101", "mechanical/V-2011", "mechanical/V-3003"),
        formula=_formula,
    )
)
