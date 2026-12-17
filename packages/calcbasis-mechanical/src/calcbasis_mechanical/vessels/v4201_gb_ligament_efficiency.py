"""mechanical/V-4201 — ligament efficiency of rows of holes in a cylinder, GB/T 150.3-2024 clause 8.4.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-4201"

GB_842 = Source(
    title="GB/T 150.3-2024 Pressure vessels, Part 3: Design, clause 8.4.2 (rows of holes), figures 8-5 to 8-10",
    license_status="method_cited",
    note="Read on 2026-12-17 in the 2024 edition and restated here in our own words. Where a cylinder has rows "
    "of holes, the ligament efficiency takes the place of the joint efficiency in the cylinder formula. Holes "
    "at one pitch along the axis: v1 = (S1 − d_op)/S1 (8-13); unequal pitches repeating over a length S2 with "
    "n holes: v1 = (S2 − n·d_op)/S2 (8-14). For several regular rows or a diagonal pattern the equivalent "
    "longitudinal efficiency v2 (figure 8-9, from the angle θ between the diagonal and the axis and S3/d_op) "
    "and the diagonal efficiency v3 (figure 8-10, from S3/S1 and v1) are also checked and the least of v1, v2 "
    "and v3 governs. The formulas printed under the two figures are used here in place of reading the "
    "curves; the standard allows the v2 formula only inside the range of its chart (θ from 0° to 90°, "
    "S3/d_op from 1.2 to 20) and the v3 formula also outside its chart. A single row that is not along the "
    "axis is rated by v2. For irregular rows the least efficiency of any length equal to the inside diameter "
    "(at most 1500 mm) is used, or 1.25 times the least efficiency of any length equal to the inside radius "
    "(at most 750 mm). For a staggered pattern cos θ = S1/(2·S3), and with that angle the v2 formula and the "
    "v3 formula are algebraically the same expression; the unit tests check this identity and the two end "
    "values v2(0°) = 1 − d_op/S3 and v2(90°) = 2(1 − d_op/S3). ASME VIII-1 UG-53, which the same charts "
    "appear to come from, was not read. The 2011 edition was not read.",
)

ARRANGEMENTS = ("longitudinal_uniform", "longitudinal_group", "diagonal_row", "staggered")
BASES = ("regular", "inside_diameter_length", "inside_radius_length")


def equivalent_longitudinal(angle_rad: float, pitch_ratio: float) -> float:
    """v2 of figure 8-9; the 90° limit is taken analytically."""
    c = math.cos(angle_rad)
    if c < 1.0e-12:
        return 2.0 * (1.0 - 1.0 / pitch_ratio)
    sec = 1.0 / c
    return (sec**2 + 1.0 - (sec / pitch_ratio) * math.sqrt(3.0 + sec**2)) / (1.5 + 0.5 * sec**2)


def diagonal(v1: float, diagonal_pitch: float, longitudinal_pitch: float) -> float:
    """v3 of figure 8-10, note 1."""
    j = (diagonal_pitch / longitudinal_pitch) ** 2
    return (j + 0.25 - (1.0 - v1) * math.sqrt(0.75 + j)) / (0.375 + 0.5 * j)


def _need(v, name: str, arrangement: str) -> float:
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: arrangement {arrangement} needs {name}.", hint=f"Give {name}.")
    return v[name]


def _formula(v, ctx):
    d = v["hole_diameter"]
    kind = v["arrangement"]
    basis = v["irregular_basis"] or "regular"
    out = {}
    if kind == "longitudinal_uniform":
        s1 = _need(v, "longitudinal_pitch", kind)
        if s1 <= d:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pitch must be larger than the hole diameter.",
                hint="Check the pitch and the hole diameter.",
            )
        out["longitudinal_efficiency"] = least = (s1 - d) / s1
    elif kind == "longitudinal_group":
        s2 = _need(v, "group_length", kind)
        n = _need(v, "hole_count", kind)
        if abs(n - round(n)) > 1.0e-9:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: hole_count must be a whole number.", hint="Give a whole number."
            )
        if n * d >= s2:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the holes take up the whole length; no ligament is left.",
                hint="Check group_length, hole_count and hole_diameter.",
            )
        out["longitudinal_efficiency"] = least = (s2 - n * d) / s2
    elif kind == "diagonal_row":
        s3 = _need(v, "diagonal_pitch", kind)
        theta = _need(v, "diagonal_angle", kind)
        ratio = s3 / d
        if ratio < 1.2 - 1.0e-9 or ratio > 20.0 + 1.0e-9:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: S3/d_op = {ratio:.3g} is outside 1.2 to 20, the range of figure 8-9.",
                hint="The standard does not allow the formula outside the chart.",
            )
        raw = equivalent_longitudinal(math.radians(theta), ratio)
        if raw > 1.0:
            ctx.warn("row_not_governing", f"The formula gives {raw:.3f}; the efficiency is limited to 1.")
        out["diagonal_efficiency"] = least = min(raw, 1.0)
    else:
        s1 = _need(v, "longitudinal_pitch", kind)
        s3 = _need(v, "diagonal_pitch", kind)
        if s1 <= d or s3 <= d:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: both pitches must be larger than the hole diameter.",
                hint="Check the pitches and the hole diameter.",
            )
        if s3 < 0.5 * s1 * (1.0 - 1.0e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a diagonal pitch below half the longitudinal pitch is not a staggered pattern.",
                hint="S3 is the centre distance between a hole and its diagonal neighbour.",
            )
        v1 = (s1 - d) / s1
        v3 = min(diagonal(v1, s3, s1), 1.0)
        out["longitudinal_efficiency"] = v1
        out["diagonal_efficiency"] = v3
        out["diagonal_angle_used"] = math.degrees(math.acos(min(1.0, s1 / (2.0 * s3))))
        least = min(v1, v3)
        if v3 < v1:
            ctx.warn("diagonal_ligament_governs", "The diagonal ligament is weaker than the longitudinal one.")
    if basis == "inside_radius_length":
        least = min(1.25 * least, 1.0)
    out["ligament_efficiency"] = least
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ligament efficiency of rows of holes in a cylinder (GB/T 150.3)",
        version="1.0.0",
        summary=(
            "Gives the ligament efficiency of a cylinder drilled with rows of holes by GB/T 150.3-2024 clause "
            "8.4.2: longitudinal rows at one pitch or in repeating groups, a single diagonal or circumferential "
            "row, and staggered patterns. The result replaces the joint efficiency in the cylinder formula."
        ),
        keywords=(
            "ligament efficiency",
            "tube holes",
            "row of holes",
            "diagonal ligament",
            "drum",
            "header",
            "GB/T 150.3 8.4.2",
            "排孔削弱系数",
            "孔桥效率",
            "孔桥减弱系数",
            "排孔",
            "对角向排孔",
        ),
        inputs=(
            Param("arrangement", "How the holes are arranged.", kind="choice", choices=ARRANGEMENTS),
            Param(
                "hole_diameter",
                "Opening diameter d_op of the holes.",
                unit="mm",
                symbol="d_op",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "longitudinal_pitch",
                "Pitch S1 along the cylinder axis (longitudinal_uniform, staggered).",
                unit="mm",
                symbol="S_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "group_length",
                "Length S2 over which the unequal pitches repeat, or the length rated for an irregular row "
                "(longitudinal_group).",
                unit="mm",
                symbol="S_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hole_count",
                "Number n of holes within the length S2 (longitudinal_group).",
                unit="1",
                symbol="n",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "diagonal_pitch",
                "Centre distance S3 of neighbouring holes along the diagonal (diagonal_row, staggered).",
                unit="mm",
                symbol="S_3",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diagonal_angle",
                "Angle θ between the row and the cylinder axis; 90° is a circumferential row (diagonal_row).",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "irregular_basis",
                "For an irregular row: whether the rated length equals the inside diameter (at most 1500 mm) "
                "or the inside radius (at most 750 mm, result times 1.25). Leave out for regular rows.",
                kind="choice",
                choices=BASES,
                required=False,
            ),
        ),
        outputs=(
            Output("ligament_efficiency", "Governing ligament efficiency, used in place of φ.", "1", "v"),
            Output("longitudinal_efficiency", "Longitudinal ligament efficiency v1.", "1", "v_1", intermediate=True),
            Output(
                "diagonal_efficiency",
                "Equivalent longitudinal efficiency of the diagonal ligament (v2 or v3), limited to 1.",
                "1",
                "v_d",
                intermediate=True,
            ),
            Output(
                "diagonal_angle_used",
                "Angle of the diagonal to the axis in a staggered pattern.",
                "deg",
                "θ_s",
                intermediate=True,
            ),
        ),
        formulas=(
            "v1 = (S1 − d_op)/S1, or (S2 − n·d_op)/S2 for a repeating group",
            "v2 = [sec²θ + 1 − (sec θ/(S3/d_op))·√(3 + sec²θ)]/(1.5 + 0.5·sec²θ)",
            "v3 = [J + 0.25 − (1 − v1)·√(0.75 + J)]/(0.375 + 0.5·J), J = (S3/S1)²",
            "v = least of the applicable values; 1.25 times it when rated over a length of one inside radius",
        ),
        assumptions=(
            "All holes in the pattern have the same diameter.",
            "In a staggered pattern the rows are offset by half the longitudinal pitch.",
        ),
        limitations=(
            "The check that the axial stress between holes of a circumferential row stays within half the hoop "
            "stress between holes (clause 8.4.2 e) is not made.",
            "Choosing the worst length of an irregular row is left to the user.",
        ),
        sources=(GB_842,),
        related=("mechanical/V-2007", "mechanical/V-4012", "mechanical/V-4001"),
        formula=_formula,
    )
)
