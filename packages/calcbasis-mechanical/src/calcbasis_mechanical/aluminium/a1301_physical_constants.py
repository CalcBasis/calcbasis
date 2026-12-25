"""mechanical/A-1301 — physical constants of aluminium alloys (GB 50429, EN 1999-1-1, IS 8147)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._en1999 import choice, en1999, positive
from ._gb50429 import gb50429

CALC_ID = "mechanical/A-1301"
VALUES = {  # E, G, Poisson ratio, expansion, density
    "gb50429": (70000.0, 27000.0, 0.3, 23.0e-6, 2700.0),
    "en1999": (70000.0, 27000.0, 0.3, 23.0e-6, 2700.0),
    "is8147_64430": (68900.0, 0.38 * 68900.0, None, 23.0e-6, 2710.0),
    "is8147_65032": (68900.0, 0.38 * 68900.0, None, 24.0e-6, 2710.0),
    "is8147_63400": (65500.0, 0.38 * 65500.0, None, 23.0e-6, 2710.0),
    "is8147_54300": (68900.0, 0.38 * 68900.0, None, 24.5e-6, 2660.0),
}


def _formula(v, ctx):
    young, shear, poisson, expansion, density = VALUES[v["standard"]]
    out = {"elastic_modulus": young, "shear_modulus": shear, "density": density, "expansion": expansion}
    if poisson is None:
        poisson = young / (2.0 * shear) - 1.0
        ctx.warn("derived_poisson", "IS 8147 gives no Poisson ratio in this table. The value follows from E and G.")
    out["poisson_ratio"] = poisson
    out["unit_weight"] = density * 9.80665e-3
    out["steel_stiffness_ratio"] = v["steel_modulus"] / young
    out["free_strain"] = expansion * v["temperature_change"]
    out["held_stress"] = young * out["free_strain"]
    if v["length"] is not None:
        out["free_movement"] = out["free_strain"] * v["length"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Physical constants of aluminium alloys by standard",
        version="1.0.0",
        summary=(
            "Elastic modulus, shear modulus, Poisson ratio, density and thermal expansion of structural "
            "aluminium alloys in GB 50429, EN 1999-1-1 and IS 8147, with the thermal strain for a change of "
            "temperature."
        ),
        keywords=(
            "aluminium elastic modulus 70000",
            "aluminum density thermal expansion coefficient",
            "shear modulus Poisson ratio aluminium",
            "IS 8147 aluminium properties",
            "铝合金 弹性模量 剪变模量 泊松比",
            "铝合金 密度 线膨胀系数",
        ),
        inputs=(
            choice(
                "standard",
                (
                    "Standard, for IS 8147 with the alloy. 64430, 65032, 63400 and 54300 are the older numbers H30, "
                    "H20, H9 and N8."
                ),
                "gb50429",
                "en1999",
                "is8147_64430",
                "is8147_65032",
                "is8147_63400",
                "is8147_54300",
            ),
            Param(
                "temperature_change",
                "Change of temperature for the thermal strain.",
                unit="delta_degC",
                symbol="ΔT",
                hard_min=-200.0,
                hard_max=200.0,
                default=50.0,
                default_reason="An example; enter your own change.",
            ),
            positive("length", "Length that can move freely.", "mm", "L", required=False),
            positive(
                "steel_modulus",
                "Elastic modulus of steel for the comparison.",
                "MPa",
                "E_s",
                default=206000.0,
                default_reason="Structural steel; EN 1993 uses 210000 MPa.",
            ),
        ),
        outputs=(
            Output("elastic_modulus", "Elastic modulus.", "MPa", "E"),
            Output("shear_modulus", "Shear modulus.", "MPa", "G"),
            Output("poisson_ratio", "Poisson ratio.", "1", "ν"),
            Output("density", "Density.", "kg/m**3", "ρ"),
            Output("unit_weight", "Weight per volume.", "kN/m**3", "γ"),
            Output("expansion", "Coefficient of linear expansion.", "1/K", "α"),
            Output("free_strain", "Thermal strain for the change of temperature.", "1", "ε_T"),
            Output("free_movement", "Movement of a free part.", "mm", "ΔL"),
            Output("held_stress", "Stress if the part is held.", "MPa", "σ_T"),
            Output("steel_stiffness_ratio", "Elastic modulus of steel over aluminium.", "1", "E_s/E"),
        ),
        formulas=(
            "GB, EN: E = 70000 MPa, G = 27000 MPa, ν = 0.3, α = 23·10⁻⁶ 1/K, ρ = 2700 kg/m³",
            "IS 8147: E = 65500 or 68900 MPa, G = 0.38·E, ν = E/(2·G) − 1",
            "ε_T = α·ΔT, ΔL = ε_T·L, σ_T = E·ε_T",
            "γ = ρ·g, g = 9.80665 m/s²",
        ),
        assumptions=("Values for service temperatures; IS 8147 states its expansion for 20 to 100 °C.",),
        limitations=(
            (
                "Values of GB 50429 and EN 1999 are design values for all wrought alloys, not measured values "
                "of one alloy."
            ),
            (
                "IS 8147 prints 23·10⁻⁵ for the expansion of alloy 63400. This is a slip of the exponent; "
                "23·10⁻⁶ is used."
            ),
            "In fire the stiffness falls: see mechanical/A-8001.",
        ),
        sources=(
            gb50429("Table 4.3.7", "Physical constants of aluminium alloys."),
            en1999("3.2.5", "Design values of material constants."),
            Source(
                title="IS 8147:1976 (reaffirmed 2021), Code of practice for use of aluminium alloys in structures",
                publisher="Bureau of Indian Standards",
                license_status="method_cited",
                section="Table 1",
                note="Constants of the principal alloys. Method cited; text not reproduced. Read from the public copy at law.resource.org on 2026-12-23; the Bureau lists the standard as reaffirmed in January 2021.",
            ),
        ),
        related=(
            "mechanical/A-9701",
            "mechanical/A-9010",
            "mechanical/A-1501",
            "mechanical/A-8001",
        ),
        formula=_formula,
    )
)
