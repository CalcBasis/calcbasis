"""mechanical/W-15 — weld metal cross-section, volume and mass."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._group import OWN_GEOMETRY

_NEEDS = {
    "fillet": ("leg_size",),
    "square_butt": ("plate_thickness", "root_gap"),
    "single_v": ("plate_thickness", "root_gap", "included_angle"),
    "double_v": ("plate_thickness", "root_gap", "included_angle"),
}


def _formula(v, ctx):
    joint = v["joint_type"]
    missing = [name for name in _NEEDS[joint] if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"A {joint} joint needs: {', '.join(missing)}.",
            hint=f"Add {', '.join(missing)} for joint_type {joint}.",
            details={"missing": missing},
        )
    if joint == "fillet":
        section = v["leg_size"] ** 2 / 2.0
    else:
        t, gap, face = v["plate_thickness"], v["root_gap"], v["root_face"]
        section = gap * t
        if joint != "square_butt":
            if face >= t:
                raise CalcError(
                    "out_of_scope",
                    "mechanical/W-15 does not apply to these inputs: the root face is as large as the plate "
                    "thickness. No result is returned.",
                    hint="Use joint_type square_butt for a joint without bevel, or reduce root_face.",
                    details={"violations": ["root_face >= plate_thickness"]},
                )
            half = math.tan(math.radians(v["included_angle"]) / 2.0)
            depth = t - face
            # Single V: one triangle of height depth. Double V: two triangles of height depth / 2.
            section += depth**2 * half if joint == "single_v" else depth**2 * half / 2.0
    section *= v["excess_factor"]
    volume = section * v["weld_length"]  # mm³
    mass = volume * v["density"] * 1.0e-9  # kg, with density in kg/m³
    out = {
        "cross_section": section,
        "volume": volume,
        "mass_per_length": section * v["density"] * 1.0e-6,  # kg/m
        "deposited_mass": mass,
    }
    if v["deposition_efficiency"] is not None:
        out["filler_mass"] = mass / v["deposition_efficiency"]
    return out


register(
    Calculation(
        id="mechanical/W-15",
        name="Weld metal cross-section, volume and mass",
        version="1.0.0",
        summary=(
            "Amount of weld metal in a joint, for estimating filler consumption and cost: cross-section of the "
            "weld from the joint preparation (fillet, square butt, single-V or double-V), volume and deposited "
            "mass over the weld length, and the filler mass to buy when a deposition efficiency is given."
        ),
        keywords=(
            "weld metal",
            "weld volume",
            "filler consumption",
            "deposited metal",
            "electrode consumption",
            "weld cost",
            "焊缝金属量",
            "焊材消耗",
            "熔敷金属",
            "焊丝用量",
        ),  # fmt: skip
        inputs=(
            Param(
                "joint_type",
                "Shape of the joint preparation. No default.",
                kind="choice",
                choices=("fillet", "square_butt", "single_v", "double_v"),
            ),
            Param("weld_length", "Total length of weld.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "leg_size",
                "Leg size of an equal-leg fillet (fillet only).",
                unit="mm",
                symbol="z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "plate_thickness",
                "Plate thickness (butt joints).",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
            ),
            Param(
                "root_gap",
                "Gap between the plates at the root (butt joints); 0 for a closed joint.",
                unit="mm",
                symbol="g",
                required=False,
                hard_min=0.0,
                hard_max=50.0,
            ),
            Param(
                "included_angle",
                "Included angle of the V between the two bevels (V joints).",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=10.0,
                hard_max=120.0,
            ),
            Param(
                "root_face",
                "Unbevelled height at the root (V joints).",
                unit="mm",
                symbol="c",
                default=0.0,
                default_reason="Sharp bevel edge, no root face.",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "excess_factor",
                "Multiplier on the theoretical cross-section for the weld cap and convexity.",
                default=1.0,
                default_reason="Theoretical cross-section without excess weld metal. Real welds carry about "
                "10 % to 20 % more; set 1.1 to 1.2 for an estimate.",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "density",
                "Density of the weld metal.",
                unit="kg/m**3",
                symbol="ρ",
                default=7850.0,
                default_reason="Carbon and low-alloy steel. Use about 7900 to 8000 for austenitic stainless "
                "steel and 2700 for aluminium.",
                hard_min=1000.0,
                hard_max=20000.0,
            ),
            Param(
                "deposition_efficiency",
                "Share of the filler that ends up in the weld (the rest is slag, spatter and stub ends). "
                "Optional and without default: it depends on the process and the consumable.",
                required=False,
                hard_min=0.2,
                hard_max=1.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("deposited_mass", "Mass of weld metal in the joint.", "kg"),
            Output("mass_per_length", "Mass of weld metal per metre of weld.", "kg/m"),
            Output("cross_section", "Cross-section of the weld metal, including the excess factor.", "mm**2", "A"),
            Output("volume", "Volume of weld metal.", "mm**3", "V"),
            Output("filler_mass", "Filler to supply, deposited_mass / deposition_efficiency (when it is given).", "kg"),
        ),
        formulas=(
            "fillet: A = z² / 2",
            "square butt: A = g · t",
            "single V: A = g · t + (t − c)² · tan(α / 2)",
            "double V (symmetric): A = g · t + (t − c)² · tan(α / 2) / 2",
            "V = A · L · excess factor,   m = ρ · V",
        ),
        assumptions=(
            "Flat-faced equal-leg fillet between faces at 90°.",
            "Symmetric bevels; a double V is bevelled equally from both sides.",
        ),
        limitations=(
            "U, J and single-bevel preparations, backing runs and back-gouging are not covered.",
            "Welding time and cost are not computed.",
        ),
        sources=(OWN_GEOMETRY,),
        related=("mechanical/W-01", "mechanical/W-22"),
        formula=_formula,
    )
)
