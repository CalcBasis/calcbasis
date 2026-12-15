"""mechanical/P-708 — intermediate guide spacing for a line with an axial expansion joint."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-708"

MOVEMENTS = ("compression", "extension")

EULER = Source(
    title="Euler buckling of the pipe between guides under the expansion joint end load",
    license_status="own_derivation",
    note="A pin-ended column buckles at F_cr = π²·E·I/L². With a factor of safety n on the load, the longest "
    "spacing is L = π·√(E·I/(n·F)). The end load is the pressure thrust p·A_e plus the bellows spring force "
    "when the joint is compressed, minus it when extended.",
)
EJMA = Source(
    title="Standards of the Expansion Joint Manufacturers Association (EJMA), pipe guide spacing",
    license_status="method_cited",
    note="EJMA gives L_max = 0.131·√(E·I/(p·A_e ± f·e_x)) in feet with inch and pound units, which is the "
    "Euler formula above with n = 4, and asks for the first guide within 4 pipe diameters of the joint and "
    "the second within 14 diameters of the first. Quoted from general knowledge of the standard, not read.",
)


def _formula(v, ctx):
    od, wall = v["outside_diameter"], v["wall_thickness"]
    if wall >= od / 2.0:
        raise CalcError("invalid_value", "The wall thickness must be less than half the outside diameter.")
    inertia = math.pi / 64.0 * (od**4 - (od - 2.0 * wall) ** 4)  # mm⁴
    thrust = v["pressure"] * v["effective_area"] / 10.0  # kPa·cm² → N
    rate, move = v["axial_spring_rate"], v["axial_movement"]
    if (rate is None) != (move is None):
        raise CalcError(
            "missing_input",
            "axial_spring_rate and axial_movement must be given together.",
            hint="Give both for the spring force, or neither for the pressure thrust alone.",
        )
    spring = 0.0 if rate is None else rate * move
    force = thrust + spring if v["movement"] == "compression" else thrust - spring
    if force <= 0.0:
        raise CalcError(
            "out_of_scope",
            "There is no compressive end load on the pipe, so column buckling does not set the guide spacing.",
            hint="Space the guides by the ordinary support span, mechanical/P-701.",
        )
    length = math.pi * math.sqrt(v["elastic_modulus"] * 1e3 * inertia / (v["safety_factor"] * force))  # mm
    return {
        "maximum_guide_spacing": length / 1e3,
        "axial_force": force / 1e3,
        "first_guide_distance": 4.0 * od,
        "second_guide_distance": 14.0 * od,
        "moment_of_inertia": inertia / 1e4,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Guide spacing for a line with an expansion joint",
        version="1.0.0",
        summary=(
            "Longest spacing of intermediate guides on a pipe loaded in compression by an untied axial "
            "expansion joint, from Euler column buckling with a factor of safety (4 reproduces the EJMA "
            "formula), plus the customary 4 D and 14 D positions of the first two guides."
        ),
        keywords=(
            "expansion joint guide spacing",
            "pipe guide spacing",
            "column buckling of pipe",
            "EJMA guide spacing",
            "bellows pipe alignment guide",
            "膨胀节导向间距",
            "导向支架间距",
            "管道柱失稳",
        ),
        inputs=(
            Param(
                "pressure",
                "Gauge pressure for the thrust: use the test pressure if the joint is tested in the line.",
                unit="kPa",
                symbol="p",
                hard_min=0.0,
            ),
            Param(
                "effective_area",
                "Effective (thrust) area of the bellows from the data sheet (mechanical/P-617).",
                unit="cm**2",
                symbol="A_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outside_diameter",
                "Outside diameter of the pipe.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Wall thickness of the pipe, less corrosion allowance if the line will corrode.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the pipe at the operating temperature (mechanical/P-110). No default.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "movement",
                "Whether the bellows is compressed or extended in the condition checked. Compression adds the "
                "spring force to the thrust; extension subtracts it. No default.",
                kind="choice",
                choices=MOVEMENTS,
            ),
            Param(
                "axial_spring_rate",
                "Axial spring rate of the whole bellows. Optional, with axial_movement.",
                unit="N/mm",
                symbol="k",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "axial_movement",
                "Axial movement the bellows takes up, as a positive length.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "safety_factor",
                "Factor of safety on the Euler buckling load.",
                symbol="n",
                default=4.0,
                default_reason="4 reproduces the constant 0.131 in the EJMA guide spacing formula",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("maximum_guide_spacing", "Longest spacing between intermediate guides.", "m", "L_max"),
            Output("axial_force", "Compressive end load on the pipe.", "kN", "F"),
            Output("first_guide_distance", "Largest distance from the joint to the first guide, 4 D.", "mm", "L_1"),
            Output("second_guide_distance", "Largest distance from the first to the second guide, 14 D.", "mm", "L_2"),
            Output("moment_of_inertia", "Second moment of area of the pipe wall.", "cm**4", "I", intermediate=True),
        ),
        formulas=(
            "I = π·(D⁴ − (D − 2·t)⁴)/64",
            "F = p·A_e ± k·x",
            "L_max = π·√(E·I/(n·F))",
            "L_1 = 4·D,  L_2 = 14·D",
        ),
        assumptions=(
            "The pipe between two guides acts as a pin-ended column; the guides stop lateral movement but "
            "not rotation.",
            "The joint is untied, so the full pressure thrust acts on the pipe as compression.",
            "The pipe is straight and the load is axial.",
        ),
        limitations=(
            "The spacing must also satisfy the ordinary weight span of mechanical/P-701; use the shorter.",
            "Guide clearance, initial bow and lateral loads reduce the buckling load; the factor of safety "
            "is meant to cover ordinary amounts only.",
            "Tied, hinged and gimbal joints put no pressure thrust on the pipe and are not governed by this check.",
            "The strength of the guides and anchors is not checked (mechanical/P-617 gives the anchor load).",
        ),
        sources=(EULER, EJMA),
        related=("mechanical/P-617", "mechanical/P-701", "mechanical/P-110"),
        formula=_formula,
    )
)
