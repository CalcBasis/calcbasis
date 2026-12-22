"""mechanical/M-3409 — bore of a bush after it is pressed into a housing."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._press_fit import _modulus, _poisson

CALC_ID = "mechanical/M-3409"
LAME = Source(
    title="Bush pressed into a housing (Lamé equations, plane stress)",
    license_status="own_derivation",
    note="Two thick-walled rings share the interference. Under the outside pressure p the bore of the bush shrinks by "
    "2·p·d·D²/(E·(D² − d²)). Heating changes the interference by (α_b − α_h)·ΔT·D and moves the free bore by α_b·ΔT·d.",
)


def _formula(v, ctx):
    bore, joint, outer = v["bore"], v["bush_diameter"], v["housing_diameter"]
    if not bore < joint < outer:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the diameters must rise from the bore over the bush to the housing.",
            hint="Give bore below bush_diameter and housing_diameter above it.",
        )
    if (v["temperature_change"] != 0.0) and (v["bush_expansion"] is None or v["housing_expansion"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the thermal expansion of both parts is needed for a temperature change.",
            hint="Give bush_expansion and housing_expansion, or leave temperature_change at 0.",
        )
    heat = v["temperature_change"]
    own = (v["bush_expansion"] or 0.0) * heat
    other = (v["housing_expansion"] or 0.0) * heat
    interference = v["interference"] / 1e3 + (own - other) * joint
    inside, outside = (bore / joint) ** 2, (joint / outer) ** 2
    soft_bush = ((1.0 + inside) / (1.0 - inside) - v["bush_poisson_ratio"]) / v["bush_modulus"]
    soft_housing = ((1.0 + outside) / (1.0 - outside) + v["housing_poisson_ratio"]) / v["housing_modulus"]
    if interference <= 0.0:
        ctx.warn("loose_bush", "No interference is left at this temperature; the bush sits loose in the housing.")
    pressure = max(interference, 0.0) / (joint * (soft_bush + soft_housing))
    shrink = 2.0 * pressure * bore / (v["bush_modulus"] * (1.0 - inside))
    after = bore + own * bore - shrink
    out = {
        "bore_shrink": shrink * 1e3,
        "bore_after": after,
        "shrink_ratio": shrink * 1e3 / v["interference"],
        "joint_pressure": pressure,
        "bush_stress": 2.0 * pressure / (1.0 - inside),
        "housing_stress": pressure * (1.0 + outside) / (1.0 - outside),
    }
    if v["shaft_diameter"] is not None:
        shaft = v["shaft_diameter"] * (1.0 + (v["shaft_expansion"] or 0.0) * heat)
        out["running_clearance"] = (after - shaft) * 1e3
        if out["running_clearance"] <= 0.0:
            ctx.warn("no_clearance", "The shaft has no clearance left in the pressed bush.")
    if v["bush_yield"] is not None:
        out["bush_utilization"] = out["bush_stress"] / v["bush_yield"]
        if out["bush_utilization"] > 1.0 + 1e-9:
            ctx.warn(
                "bush_yields", "The bush yields at its bore; the real shrink and pressure differ from this result."
            )
    return out


def _size(name: str, text: str, symbol: str) -> Param:
    return positive(name, text, "mm", symbol)


def _expansion(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="1/K", symbol=symbol, required=False, hard_min=0.0)


register(
    Calculation(
        id=CALC_ID,
        name="Bush bore after pressing in",
        version="1.0.0",
        summary="How much the bore of a bush closes when it is pressed into its housing, with the bore and running clearance that "
        "are left, the joint pressure, the stresses and the effect of temperature.",
        keywords=(
            "bushing bore shrinkage",
            "bush press fit",
            "bore close-in",
            "press-fit bushing clearance",
            "衬套压入",
            "衬套内径收缩",
            "轴套压装",
        ),
        inputs=(
            positive("interference", "Outside diameter of the bush minus bore of the housing.", "um", "δ"),
            _size("bore", "Bore of the bush before pressing in.", "d"),
            _size("bush_diameter", "Outside diameter of the bush.", "D"),
            _size("housing_diameter", "Outside diameter of the housing around the bush.", "D_h"),
            Param(
                "bush_modulus",
                "Modulus of elasticity of the bush.",
                unit="MPa",
                symbol="E_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bush_poisson_ratio",
                "Poisson's ratio of the bush.",
                symbol="ν_b",
                hard_min=0.0,
                hard_max=0.5,
                range_reason="Poisson's ratio of solids lies between 0 and 0.5",
            ),
            _modulus("housing_modulus", "Modulus of elasticity of the housing.", "E_h"),
            _poisson("housing_poisson_ratio", "Poisson's ratio of the housing.", "ν_h"),
            positive(
                "shaft_diameter", "Diameter of the shaft, for the running clearance.", "mm", "d_s", required=False
            ),
            Param(
                "temperature_change",
                "Temperature in service minus temperature at assembly.",
                unit="delta_degC",
                symbol="ΔT",
                default=0.0,
                default_reason="check at the temperature of assembly",
            ),
            _expansion("bush_expansion", "Thermal expansion of the bush.", "α_b"),
            _expansion("housing_expansion", "Thermal expansion of the housing.", "α_h"),
            _expansion("shaft_expansion", "Thermal expansion of the shaft; 0 if left out.", "α_s"),
            positive("bush_yield", "Yield strength of the bush.", "MPa", "R_e", required=False),
        ),
        outputs=(
            Output("bore_shrink", "Shrink of the bore diameter by the press fit.", "um", "Δd"),
            Output("bore_after", "Bore of the pressed bush.", "mm", "d_1"),
            Output("shrink_ratio", "Shrink over interference.", "1", "κ"),
            Output("running_clearance", "Clearance on the diameter of the shaft.", "um", "s"),
            Output("joint_pressure", "Pressure between bush and housing.", "MPa", "p"),
            Output("bush_stress", "Compressive hoop stress at the bore of the bush.", "MPa", "σ_b"),
            Output("housing_stress", "Tensile hoop stress at the bore of the housing.", "MPa", "σ_h"),
            Output("bush_utilization", "Bush stress over yield strength.", "1", "u"),
        ),
        formulas=(
            "δ_T = δ + (α_b − α_h)·ΔT·D, q = d/D, Q = D/D_h",
            "p = δ_T/(D·[((1 + q²)/(1 − q²) − ν_b)/E_b + ((1 + Q²)/(1 − Q²) + ν_h)/E_h])",
            "Δd = 2·p·d/(E_b·(1 − q²)), κ = Δd/δ",
            "d_1 = d·(1 + α_b·ΔT) − Δd, s = d_1 − d_s·(1 + α_s·ΔT)",
            "σ_b = 2·p/(1 − q²), σ_h = p·(1 + Q²)/(1 − Q²), u = σ_b/R_e",
        ),
        assumptions=(
            "Bush and housing are round, stay elastic and have the same length.",
            "All parts have the same temperature.",
        ),
        limitations=(
            "Replace a housing that is not round by a ring with its smallest wall.",
            "Rolled bushes with a joint and plastic bushes close differently; use the data of the maker.",
            "Roughness that is pressed flat makes the interference smaller; take it off before.",
        ),
        sources=(LAME,),
        related=("mechanical/M-2401", "mechanical/M-3404", "mechanical/M-3301"),
        formula=_formula,
    )
)
