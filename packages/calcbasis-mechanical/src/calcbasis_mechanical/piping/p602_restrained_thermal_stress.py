"""mechanical/P-602 — thermal stress and anchor force of a fully restrained pipe."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p601_thermal_expansion import ALPHA, INSTALLATION_TEMPERATURE, OPERATING_TEMPERATURE
from .p603_pressure_stresses import section

CALC_ID = "mechanical/P-602"

RESTRAINED = Source(
    title="Thermal stress in a bar restrained against expansion, σ = E·α·ΔT",
    license_status="public_domain",
    note="Elementary mechanics of materials; the force on the restraints is σ times the metal area.",
)

ELASTIC_MODULUS = Param(
    "elastic_modulus",
    "Young's modulus of the pipe material: about 200 GPa for carbon steel and 195 GPa for austenitic stainless "
    "steel at ambient temperature, lower when hot. No default.",
    unit="GPa",
    symbol="E",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def _formula(v, ctx):
    dt = v["operating_temperature"] - v["installation_temperature"]
    stress = v["elastic_modulus"] * 1e3 * v["mean_expansion_coefficient"] * dt  # MPa, compressive when heated
    out = {"thermal_stress": stress, "temperature_change": dt}
    od, wall = v["outside_diameter"], v["wall_thickness"]
    if (od is None) != (wall is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: outside_diameter and wall_thickness must be given together.",
            hint="Both are needed for the metal area and the anchor force; leave both out for the stress alone.",
        )
    if od is not None:
        out["anchor_force"] = stress * section(od, wall, CALC_ID)["metal_area"] / 1e3
    if v["yield_strength"] is not None and abs(stress) > v["yield_strength"]:
        ctx.warn(
            "above_yield",
            f"The restrained thermal stress ({abs(stress):.0f} MPa) exceeds the yield strength "
            f"({v['yield_strength']:.0f} MPa): the pipe yields or, in compression, buckles sideways before this "
            "elastic value is reached.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal stress and anchor force of a restrained pipe",
        version="1.0.0",
        summary=(
            "Axial stress in a straight pipe held between two anchors so that it cannot expand, σ = E·α·ΔT, and "
            "the force it puts on the anchors, σ times the metal area. It shows why straight runs between "
            "anchors need a loop, an offset or an expansion joint."
        ),
        keywords=(
            "restrained thermal stress",
            "anchor force thermal",
            "thermal load on anchors",
            "locked-in expansion",
            "热应力",
            "固定点推力",
            "受约束热膨胀",
        ),
        inputs=(
            ELASTIC_MODULUS,
            ALPHA,
            OPERATING_TEMPERATURE,
            INSTALLATION_TEMPERATURE,
            Param(
                "outside_diameter",
                "Outside diameter, with wall_thickness, to get the anchor force. Optional.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Wall thickness. Optional.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "yield_strength",
                "Yield strength at operating temperature, to flag stresses beyond it. Optional.",
                unit="MPa",
                symbol="S_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "thermal_stress",
                "Axial stress of the fully restrained pipe: compressive when the result is positive (heated), "
                "tensile when negative (cooled).",
                "MPa",
                "σ_T",
            ),
            Output("anchor_force", "Force on each anchor, same sign convention.", "kN", "F"),
            Output(
                "temperature_change", "Operating minus installation temperature.", "delta_degC", "ΔT", intermediate=True
            ),
        ),
        formulas=("σ_T = E·α·ΔT", "F = σ_T·A"),
        assumptions=(
            "Straight pipe, fully restrained at both ends by rigid anchors, elastic and without buckling.",
            "E and α are constant over the temperature range (use mean values).",
        ),
        limitations=(
            "Real anchors and supports give a little; the force is an upper bound.",
            "Pressure adds its own axial effect in a restrained line (Poisson contraction and end thrust), not "
            "included here.",
            "A long compressed run buckles laterally at a much lower force.",
        ),
        sources=(RESTRAINED,),
        related=("mechanical/P-601", "mechanical/P-603", "mechanical/P-613"),
        formula=_formula,
    )
)
