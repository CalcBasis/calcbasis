"""mechanical/V-7110 — thermal stress in a clad plate or shell from different expansion of the two layers."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-7110"

THERMOELASTICITY = Source(
    title="Thermoelasticity of two bonded layers held flat (equal biaxial strain, zero net force)",
    license_status="public_domain_theory",
    note="Two bonded layers that cannot bend, as in a shell of revolution, share the same in-plane strain. "
    "With equal biaxial stress in each layer, σ·(1 − ν)/E + α·ΔT is the same in both and the forces balance, "
    "σ_c·t_c + σ_b·t_b = 0, which gives σ_c = (α_b − α_c)·ΔT/((1 − ν_c)/E_c + (t_c/t_b)·(1 − ν_b)/E_b). For a "
    "thin cladding this tends to E_c·(α_b − α_c)·ΔT/(1 − ν_c). Derived from Hooke's law; standard result.",
)


def _formula(v, ctx):
    dt = v["temperature"] - v["stress_free_temperature"]
    comp_c = (1.0 - v["clad_poisson"]) / v["clad_modulus"]
    comp_b = (1.0 - v["base_poisson"]) / v["base_modulus"]
    mismatch = (v["base_expansion_coefficient"] - v["clad_expansion_coefficient"]) * dt
    ratio = v["clad_thickness"] / v["base_thickness"]
    clad = mismatch / (comp_c + ratio * comp_b)
    out = {
        "clad_stress": clad,
        "base_stress": -clad * ratio,
        "thin_clad_stress": mismatch / comp_c,
        "strain_mismatch": mismatch,
    }
    limit = v["clad_yield_strength"]
    if limit is not None:
        out["clad_utilisation"] = abs(clad) / limit
        if abs(clad) > limit:
            ctx.warn(
                "clad_yields",
                f"The elastic cladding stress ({clad:.0f} MPa) exceeds its yield strength ({limit:g} MPa): the "
                "cladding yields and cycles plastically on each temperature change.",
            )
    return out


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


def _positive(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


def _poisson(name: str, text: str, symbol: str) -> Param:
    return Param(name, text + " No default.", unit="1", symbol=symbol, hard_min=0.0, hard_max=0.5)


register(
    Calculation(
        id=CALC_ID,
        name="Thermal stress in clad plate from differential expansion",
        version="1.0.0",
        summary=(
            "Biaxial stress in the cladding (or weld overlay) and in the base metal of a clad shell when the "
            "temperature changes from the stress-free state, from the different thermal expansion of the two "
            "materials."
        ),
        keywords=(
            "clad plate thermal stress",
            "cladding stress",
            "weld overlay",
            "dissimilar metals",
            "bimetal",
            "differential expansion",
            "复合板热应力",
            "复合层",
            "堆焊层应力",
            "异种材料",
            "线膨胀系数差",
        ),
        inputs=(
            _positive("clad_thickness", "Thickness of the cladding or overlay.", "mm", "t_c"),
            _positive("base_thickness", "Thickness of the base metal.", "mm", "t_b"),
            _positive("clad_modulus", "Elastic modulus of the cladding at temperature.", "MPa", "E_c"),
            _positive("base_modulus", "Elastic modulus of the base metal at temperature.", "MPa", "E_b"),
            _poisson("clad_poisson", "Poisson's ratio of the cladding (about 0.3 for steels).", "ν_c"),
            _poisson("base_poisson", "Poisson's ratio of the base metal (about 0.3 for steels).", "ν_b"),
            _alpha(
                "clad_expansion_coefficient",
                "Mean thermal expansion coefficient of the cladding between the two temperatures (mechanical/P-111).",
                "α_c",
            ),
            _alpha("base_expansion_coefficient", "Mean thermal expansion coefficient of the base metal.", "α_b"),
            Param(
                "temperature",
                "Metal temperature considered.",
                unit="degC",
                symbol="T",
                hard_min=-273.15,
                hard_max=1500.0,
            ),
            Param(
                "stress_free_temperature",
                "Temperature at which the two layers are free of stress (after heat treatment this is not the "
                "ambient temperature; state the assumption). No default.",
                unit="degC",
                symbol="T_0",
                hard_min=-273.15,
                hard_max=1500.0,
            ),
            Param(
                "clad_yield_strength",
                "Yield strength of the cladding at temperature (optional, for comparison).",
                unit="MPa",
                symbol="S_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("clad_stress", "Biaxial stress in the cladding (negative is compression).", "MPa", "σ_c"),
            Output("base_stress", "Biaxial stress in the base metal.", "MPa", "σ_b"),
            Output("clad_utilisation", "Cladding stress over its yield strength (with it).", "1", "|σ_c|/S_y"),
            Output("thin_clad_stress", "Cladding stress for a very thick base.", "MPa", "σ_c0", intermediate=True),
            Output("strain_mismatch", "Free strain of the base minus the cladding.", "1", "Δε", intermediate=True),
        ),
        formulas=(
            "Δε = (α_b − α_c)·(T − T_0)",
            "σ_c = Δε/((1 − ν_c)/E_c + (t_c/t_b)·(1 − ν_b)/E_b)",
            "σ_b = −σ_c·t_c/t_b",
        ),
        assumptions=(
            "Both layers elastic and at the same uniform temperature; no bending (a closed shell keeps its "
            "curvature); equal stress in the two in-plane directions.",
        ),
        limitations=(
            "A flat free bimetal strip bends and relieves part of this stress; that case is not covered.",
            "Pressure stress, temperature gradients through the wall (mechanical/V-2016) and the stress "
            "concentration at the end of the cladding are not included.",
        ),
        sources=(THERMOELASTICITY,),
        related=("mechanical/V-2016", "mechanical/V-7013", "mechanical/P-111", "mechanical/V-8008"),
        formula=_formula,
    )
)
