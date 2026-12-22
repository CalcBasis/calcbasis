"""mechanical/V-2508 — axial force and stress from the temperature difference between shell and jacket."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-2508"

COMPATIBILITY = Source(
    title="Two concentric cylinders joined at both ends: force equilibrium and equal change of length",
    license_status="public_domain_theory",
    note="Joined at both ends the two cylinders change length by the same amount, and the axial forces in "
    "them are equal and opposite: α_i·ΔT_i − F/(E_i·A_i) = α_o·ΔT_o + F/(E_o·A_o), so "
    "F = (α_i·ΔT_i − α_o·ΔT_o)/(1/(E_i·A_i) + 1/(E_o·A_o)). Strength of materials; the same compatibility as "
    "for the shell and tubes of a fixed tubesheet exchanger.",
)


def _area(outside: float, wall: float, what: str) -> float:
    if 2.0 * wall >= outside:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the {what} wall ({wall:g} mm) leaves no bore in a diameter of {outside:g} mm.",
            hint="Give the outside diameter and the wall thickness.",
        )
    return math.pi * (outside - wall) * wall


def _formula(v, ctx):
    a_i = _area(v["shell_outside_diameter"], v["shell_thickness"], "inner shell")
    a_o = _area(v["jacket_outside_diameter"], v["jacket_thickness"], "jacket")
    if v["jacket_outside_diameter"] - 2.0 * v["jacket_thickness"] <= v["shell_outside_diameter"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the jacket bore must be larger than the outside diameter of the inner shell.",
            hint="Check the two diameters and the jacket thickness.",
        )
    ref = v["assembly_temperature"]
    free_i = v["shell_expansion_coefficient"] * (v["shell_temperature"] - ref)
    free_o = v["jacket_expansion_coefficient"] * (v["jacket_temperature"] - ref)
    flexibility = 1.0 / (v["shell_modulus"] * a_i) + 1.0 / (v["jacket_modulus"] * a_o)
    force = (free_i - free_o) / flexibility  # N, positive compresses the inner shell
    return {
        "axial_force": abs(force) / 1000.0,
        "shell_stress": -force / a_i,
        "jacket_stress": force / a_o,
        "free_expansion_difference": (free_i - free_o) * v["length"],
        "common_expansion": (free_i - force / (v["shell_modulus"] * a_i)) * v["length"],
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


def _positive(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Jacketed shell: axial force and stress from differential expansion",
        version="1.0.0",
        summary=(
            "Axial force locked between an inner shell and its jacket when they run at different temperatures "
            "or are made of different materials, with the stress in each and the difference in free expansion."
        ),
        keywords=(
            "jacketed vessel",
            "differential expansion",
            "jacket thermal stress",
            "axial thermal force",
            "double wall",
            "夹套容器",
            "夹套温差应力",
            "热膨胀差",
            "温差轴向力",
            "内外筒",
        ),
        inputs=(
            _positive("shell_outside_diameter", "Outside diameter of the inner shell.", "mm", "D_i"),
            _positive("shell_thickness", "Wall thickness of the inner shell.", "mm", "t_i"),
            _positive("jacket_outside_diameter", "Outside diameter of the jacket.", "mm", "D_o"),
            _positive("jacket_thickness", "Wall thickness of the jacket.", "mm", "t_o"),
            _positive("length", "Length between the two jacket closures.", "mm", "L"),
            _temp("shell_temperature", "Mean metal temperature of the inner shell.", "T_i"),
            _temp("jacket_temperature", "Mean metal temperature of the jacket.", "T_o"),
            _temp("assembly_temperature", "Temperature at which the two were joined free of stress.", "T_0"),
            _alpha(
                "shell_expansion_coefficient",
                "Mean thermal expansion coefficient of the inner shell between the assembly and the operating "
                "temperature (mechanical/P-111).",
                "α_i",
            ),
            _alpha("jacket_expansion_coefficient", "Mean thermal expansion coefficient of the jacket.", "α_o"),
            _positive("shell_modulus", "Elastic modulus of the inner shell at temperature.", "MPa", "E_i"),
            _positive("jacket_modulus", "Elastic modulus of the jacket at temperature.", "MPa", "E_o"),
        ),
        outputs=(
            Output(
                "axial_force",
                "Size of the axial force in each cylinder (equal and opposite; the signs are in the two stresses).",
                "kN",
                "|F|",
            ),
            Output("shell_stress", "Axial stress in the inner shell (negative is compression).", "MPa", "σ_i"),
            Output("jacket_stress", "Axial stress in the jacket (negative is compression).", "MPa", "σ_o"),
            Output("free_expansion_difference", "Inner shell minus jacket free expansion.", "mm", "Δ_f"),
            Output("common_expansion", "Change of length of the joined assembly.", "mm", "Δ", intermediate=True),
        ),
        formulas=(
            "F = (α_i·(T_i − T_0) − α_o·(T_o − T_0))/(1/(E_i·A_i) + 1/(E_o·A_o))",
            "σ_i = −F/A_i, σ_o = F/A_o, A = π·(D − t)·t; F > 0 compresses the inner shell, the output is |F|",
            "Δ_f = (α_i·(T_i − T_0) − α_o·(T_o − T_0))·L",
        ),
        assumptions=("Elastic; rigid closures; each cylinder at a uniform temperature; pressure loads not included.",),
        limitations=(
            "Thermal load only: add the axial stresses from the vessel and jacket pressures (they act on the "
            "closures too), and check the compressed cylinder for buckling (mechanical/V-3305).",
            "The bending of the closure members and the local stress at their welds are not covered; flexible "
            "closures carry less force than this.",
        ),
        sources=(COMPATIBILITY,),
        related=("mechanical/V-8008", "mechanical/P-111", "mechanical/V-3305", "mechanical/V-2011"),
        formula=_formula,
    )
)
