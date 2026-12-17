"""mechanical/V-8008 — axial force between shell and tubes of a fixed-tubesheet exchanger from differential
thermal expansion."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-8008"

COMPATIBILITY = Source(
    title="Compatibility of two bars joined at both ends: thermal stress in a fixed-tubesheet exchanger "
    "without expansion joint (strength of materials)",
    license_status="public_domain",
    note="Shell and tube bundle are two parallel bars of length L joined by the tubesheets. Their free thermal "
    "strains ε_s = α_s·ΔT_s and ε_t = α_t·ΔT_t differ; equal final length and equilibrium give the force "
    "F = (ε_t − ε_s)/[1/(E_s·A_s) + 1/(E_t·A_t)], compressive in the part that wants to grow more. Elementary "
    "statically indeterminate bar problem found in every text on strength of materials.",
)


def _metal_area(outside: float, wall: float, what: str) -> float:
    if 2.0 * wall >= outside:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a wall of {wall:g} mm does not fit a {what} of {outside:g} mm outside diameter.",
            hint="Thicknesses are one wall.",
        )
    return math.pi / 4.0 * (outside**2 - (outside - 2.0 * wall) ** 2)


def _formula(v, ctx):
    a_s = _metal_area(v["shell_outside_diameter"], v["shell_thickness"], "shell")
    a_t = v["tube_count"] * _metal_area(v["tube_outside_diameter"], v["tube_wall_thickness"], "tube")
    reference = v["assembly_temperature"]
    strain_s = v["shell_expansion_coefficient"] * (v["shell_temperature"] - reference)
    strain_t = v["tube_expansion_coefficient"] * (v["tube_temperature"] - reference)
    e_s, e_t = v["shell_modulus"], v["tube_modulus"]
    force = (strain_t - strain_s) / (1.0 / (e_s * a_s) + 1.0 / (e_t * a_t))  # N, + = tubes compressed
    common = (strain_s * e_s * a_s + strain_t * e_t * a_t) / (e_s * a_s + e_t * a_t)
    length = v["tube_length"] * 1e3
    shell_stress = force / a_s
    tube_stress = 0.0 - force / a_t
    if tube_stress < 0.0:
        ctx.warn(
            "tubes_in_compression",
            f"The tubes are compressed to {abs(tube_stress):.4g} MPa: check them for buckling between the "
            "baffles and the tube-to-tubesheet joints for the load per tube.",
        )
    return {
        "axial_force": force / 1e3,
        "shell_stress": shell_stress,
        "tube_stress": tube_stress,
        "force_per_tube": abs(force) / v["tube_count"] / 1e3,
        "free_differential_expansion": (strain_t - strain_s) * length,
        "common_elongation": common * length,
        "shell_metal_area": a_s,
        "tube_metal_area": a_t,
    }


def _temp(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, hard_min=-273.15, hard_max=1500.0)


def _alpha(name: str, text: str, symbol: str) -> Param:
    return Param(
        name,
        text,
        unit="1/K",
        symbol=symbol,
        hard_min=0.0,
        hard_min_exclusive=True,
        soft_min=5.0e-6,
        soft_max=3.0e-5,
        range_reason="Mean expansion coefficients of metals lie between about 8e-6 and 24e-6 per kelvin.",
    )


def _modulus(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="MPa", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


def _mm(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Axial force from differential thermal expansion of shell and tubes (fixed tubesheets)",
        version="1.0.0",
        summary=(
            "Axial force, shell stress and tube stress in a fixed-tubesheet exchanger without expansion "
            "joint when shell and tubes run at different metal temperatures or are of different materials."
        ),
        keywords=(
            "differential thermal expansion",
            "fixed tubesheet",
            "shell and tube expansion",
            "thermal stress exchanger",
            "expansion joint needed",
            "tube axial stress",
            "热膨胀差",
            "固定管板",
            "温差应力",
            "膨胀节",
            "换热管轴向力",
            "管壳温差",
        ),
        inputs=(
            _mm("shell_outside_diameter", "Outside diameter of the shell.", "D_o"),
            _mm("shell_thickness", "Shell thickness.", "t_s"),
            _mm("tube_outside_diameter", "Outside diameter of the tubes.", "d_o"),
            _mm("tube_wall_thickness", "Wall thickness of the tubes.", "t_t"),
            Param("tube_count", "Number of tubes.", unit="1", symbol="N_t", whole=True, hard_min=1.0),
            Param(
                "tube_length",
                "Length of the tubes between the tubesheets.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _temp("shell_temperature", "Mean metal temperature of the shell.", "T_s"),
            _temp("tube_temperature", "Mean metal temperature of the tubes.", "T_t"),
            _temp("assembly_temperature", "Temperature at which the exchanger is free of stress.", "T_0"),
            _alpha("shell_expansion_coefficient", "Mean expansion coefficient of the shell material.", "α_s"),
            _alpha("tube_expansion_coefficient", "Mean expansion coefficient of the tube material.", "α_t"),
            _modulus("shell_modulus", "Modulus of elasticity of the shell material.", "E_s"),
            _modulus("tube_modulus", "Modulus of elasticity of the tube material.", "E_t"),
        ),
        outputs=(
            Output(
                "axial_force",
                "Force between shell and bundle; positive when the tubes are compressed and the shell is pulled.",
                "kN",
                "F",
            ),
            Output("shell_stress", "Axial stress in the shell (tension positive).", "MPa", "σ_s"),
            Output("tube_stress", "Axial stress in the tubes (tension positive).", "MPa", "σ_t"),
            Output("force_per_tube", "Load carried by each tube and its tubesheet joints.", "kN", "F_1"),
            Output(
                "free_differential_expansion",
                "Free growth of the tubes less that of the shell.",
                "mm",
                "Δ",
            ),
            Output("common_elongation", "Elongation both parts end up with.", "mm", "δ", intermediate=True),
            Output("shell_metal_area", "Metal cross section of the shell.", "mm**2", "A_s", intermediate=True),
            Output("tube_metal_area", "Metal cross section of all tubes.", "mm**2", "A_t", intermediate=True),
        ),
        formulas=(
            "F = [α_t·(T_t − T_0) − α_s·(T_s − T_0)]/[1/(E_s·A_s) + 1/(E_t·A_t)]",
            "σ_s = F/A_s, σ_t = −F/A_t",
            "A_s = π·(D_o² − (D_o − 2·t_s)²)/4, A_t = N_t·π·(d_o² − (d_o − 2·t_t)²)/4",
            "Δ = [α_t·(T_t − T_0) − α_s·(T_s − T_0)]·L",
        ),
        assumptions=(
            "Rigid tubesheets, so that shell and all tubes take the same elongation; elastic behaviour; "
            "uniform metal temperatures along the length.",
            "Thermal load only: the axial forces from shell-side and tube-side pressure are not included.",
        ),
        limitations=(
            "Real tubesheets bend, which relieves the outer tubes and loads them unevenly; the code "
            "tubesheet rules (ASME UHX, GB/T 151, EN 13445-3 chapter 13) account for this and for pressure.",
            "The result shows whether the thermal load is large enough to look at an expansion joint; it is "
            "not a code check.",
        ),
        sources=(COMPATIBILITY,),
        related=("mechanical/P-602", "mechanical/V-9012"),
        formula=_formula,
    )
)
