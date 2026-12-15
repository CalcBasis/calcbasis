"""mechanical/P-716 — buckling of a buried flexible pipe under external pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p713_buried_pipe_soil_load import COVER_DEPTH, OUTSIDE_DIAMETER

CALC_ID = "mechanical/P-716"
WATER_WEIGHT = 9806.65  # N/m³

AWWA_M11_BUCKLING = Source(
    title="AWWA Manual M11, Steel Pipe: A Guide for Design and Installation: buckling of buried pipe",
    license_status="method_cited",
    note="q_a = (1/FS)·√(32·R_w·B′·E′·E·I/D³), R_w = 1 − 0.33·h_w/H, B′ = 1/(1 + 4·e^(−0.065·H)) with H in "
    "feet (0.213 per metre), and the check γ_w·h_w + R_w·W_c/D + P_v ≤ q_a. Not checked against the manual: "
    "no readable public copy was found, and the equations are quoted from memory of its fourth edition, "
    "which also gives FS = 2.5 for H/D ≥ 2 and 3.0 for H/D < 2. The safety factor is therefore an input "
    "without a default.",
)


def _formula(v, ctx):
    d = v["outside_diameter"] * 1e-3
    t = v["wall_thickness"] * 1e-3
    cover = v["cover_depth"]
    water = v["water_height"]
    if water > cover:
        raise CalcError(
            "invalid_value",
            "The water height above the pipe cannot exceed the cover depth.",
            hint="For a pipe under standing water, use the cover depth and add the water above ground as load.",
        )
    stiffness = v["elastic_modulus"] * 1e9 * t**3 / 12.0
    r_w = 1.0 - 0.33 * water / cover
    b = 1.0 / (1.0 + 4.0 * math.exp(-0.213 * cover))
    allowable = math.sqrt(32.0 * r_w * b * v["soil_modulus"] * 1e3 * stiffness / d**3) / v["safety_factor"]
    applied = WATER_WEIGHT * water + r_w * v["soil_load"] * 1e3 / d + v["internal_vacuum"] * 1e3
    ratio = applied / allowable
    if ratio > 1.0:
        ctx.warn(
            "buckling_check_fails",
            f"The external pressure is {ratio:.2f} times the allowable buckling pressure. Thicken the wall, "
            "improve the embedment (higher E′) or reduce the vacuum.",
        )
    if cover / d < 2.0 and v["safety_factor"] < 3.0:
        ctx.warn(
            "shallow_cover_safety_factor",
            f"The cover is {cover / d:.2f} diameters. The manual is remembered to ask for a safety factor of "
            "3.0 below two diameters of cover, and 2.5 otherwise.",
        )
    return {
        "allowable_buckling_pressure": allowable / 1e3,
        "applied_pressure": applied / 1e3,
        "utilisation": ratio,
        "water_buoyancy_factor": r_w,
        "elastic_support_coefficient": b,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Buried pipe buckling",
        version="1.0.0",
        summary=(
            "Allowable external pressure against buckling of a buried flexible steel pipe supported by the "
            "soil, by the AWWA M11 relation, compared with groundwater, soil load and internal vacuum."
        ),
        keywords=(
            "buried pipe buckling",
            "allowable buckling pressure",
            "AWWA M11 buckling",
            "external pressure buried steel pipe",
            "vacuum in buried pipeline",
            "soil modulus E'",
            "埋地管屈曲",
            "埋地管失稳",
            "外压稳定",
            "真空工况",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            Param(
                "wall_thickness",
                "Steel wall thickness, without lining or coating.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the pipe wall. No default.",
                unit="GPa",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=60.0,
                soft_max=215.0,
                range_reason="Steel is near 200 to 210 GPa, ductile iron about 165 GPa.",
            ),
            Param(
                "soil_modulus",
                "Modulus of soil reaction E′ of the embedment, from the soil type and compaction. No default.",
                unit="kPa",
                symbol="E′",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=1000.0,
                soft_max=21000.0,
                range_reason="Published E′ values run from about 1.4 MPa for lightly compacted fine soil to "
                "20 MPa for well compacted crushed rock.",
            ),
            COVER_DEPTH,
            Param(
                "water_height",
                "Height of the groundwater table above the top of the pipe; 0 if the pipe is above it.",
                unit="m",
                symbol="h_w",
                hard_min=0.0,
            ),
            Param(
                "soil_load",
                "Earth load on the pipe per unit length (mechanical/P-713), with any live load to be combined.",
                unit="kN/m",
                symbol="W_c",
                hard_min=0.0,
            ),
            Param(
                "internal_vacuum",
                "Internal vacuum, as pressure below atmospheric; 0 if none. A full vacuum is about 101 kPa.",
                unit="kPa",
                symbol="P_v",
                hard_min=0.0,
                hard_max=101.325,
            ),
            Param(
                "safety_factor",
                "Design factor against buckling. No default.",
                symbol="FS",
                hard_min=1.0,
                soft_min=2.0,
                soft_max=4.0,
                range_reason="Buried pipe manuals use factors of 2.5 to 3.",
            ),
        ),
        outputs=(
            Output("allowable_buckling_pressure", "Allowable external pressure.", "kPa", "q_a"),
            Output("applied_pressure", "Groundwater, soil and vacuum pressure acting together.", "kPa", "q"),
            Output("utilisation", "Applied pressure divided by the allowable.", "", "q/q_a"),
            Output("water_buoyancy_factor", "Reduction of soil support by groundwater.", "", "R_w", intermediate=True),
            Output(
                "elastic_support_coefficient",
                "Empirical coefficient of elastic support.",
                "",
                "B'",
                intermediate=True,
            ),
        ),
        formulas=(
            "R_w = 1 − 0.33·h_w/H",
            "B′ = 1/(1 + 4·e^(−0.213·H)), H in m",
            "q_a = (1/FS)·√(32·R_w·B′·E′·E·I/D³), I = t³/12",
            "q = γ_w·h_w + R_w·W_c/D + P_v",
        ),
        assumptions=(
            "A flexible pipe in a trench or embankment with uniform embedment all round.",
            "Only the steel wall contributes stiffness; mortar lining and coating are neglected.",
            "Water weighs 9.807 kN/m³.",
        ),
        limitations=(
            "Live load and vacuum are not normally combined; run the check once with each.",
            "Not for pipe under standing water with no soil cover, for rigid pipe, or for unburied pipe "
            "under vacuum (mechanical/P-220).",
            "Ring deflection is a separate check (mechanical/P-715).",
        ),
        sources=(AWWA_M11_BUCKLING,),
        related=("mechanical/P-713", "mechanical/P-714", "mechanical/P-715", "mechanical/P-220", "mechanical/P-242"),
        formula=_formula,
    )
)
