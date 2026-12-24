"""mechanical/V-1019 — shell fabrication tolerances: misalignment, peaking, out-of-roundness (GB/T 150.4)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1019"

GB1504 = Source(
    title="GB/T 150.4-2024 压力容器 第4部分：制造、检验和验收, 6.5 圆筒与壳体",
    license_status="method_cited",
    note="Clauses 6.5.1 (misalignment of category A and B joints, Table 1, and of clad plates), 6.5.2 (peaking), "
    "6.5.4 (straightness) and 6.5.10 (difference of diameters) were read on 2026-12-24 in the official online "
    "reading copy at openstd.samr.gov.cn. The separate, tighter limits that the 2011 edition had for forged-and-welded "
    "vessels are not in this edition. Out-of-roundness of vessels under external pressure (6.5.11) is read from a "
    "chart and is not included. The ASME (UG-80, UW-33) and EN 13445-4 tolerances were not read and are not included.",
)

JOINTS = ("A", "B")


def misalignment_limit(thickness: float, joint: str, cladding: float | None = None) -> float:
    """Table 1 of GB/T 150.4, mm, and for clad plate not more than half the cladding or 2 mm."""
    if cladding is not None:
        return min(misalignment_limit(thickness, joint), 0.5 * cladding, 2.0)
    if joint == "A":
        if thickness <= 12.0:
            return thickness / 4.0
        return 3.0 if thickness <= 50.0 else min(thickness / 16.0, 10.0)
    if thickness <= 20.0:
        return thickness / 4.0
    if thickness <= 40.0:
        return 5.0
    return thickness / 8.0 if thickness <= 50.0 else min(thickness / 8.0, 20.0)


def _formula(v, ctx):
    t, di = v["plate_thickness"], v["inside_diameter"]
    out = {
        "misalignment_limit": misalignment_limit(t, v["joint_category"], v["cladding_thickness"]),
        "peaking_limit": min(t / 10.0 + 2.0, 5.0),
        "template_chord": max(di / 6.0, 300.0),
    }
    roundness = 0.01 * di
    opening, distance = v["opening_diameter"], v["distance_to_opening"]
    if (opening is None) != (distance is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give opening_diameter and distance_to_opening together, or neither.",
            hint="They widen the roundness limit of a section close to an opening.",
        )
    if opening is not None and distance < opening:
        roundness += 0.02 * opening
    out["roundness_limit"] = min(roundness, 25.0)
    length = v["shell_length"]
    if length is not None:
        tall = v["orientation"] == "vertical" and length > 30000.0
        out["straightness_limit"] = 0.5 * length / 1000.0 + 15.0 if tall else length / 1000.0
    for name, limit, what in (
        ("measured_misalignment", "misalignment_limit", "misalignment"),
        ("measured_peaking", "peaking_limit", "peaking"),
        ("measured_diameter_difference", "roundness_limit", "difference of diameters"),
    ):
        if v[name] is not None and v[name] > out[limit] * (1.0 + 1.0e-9):
            ctx.warn(
                f"{name.removeprefix('measured_')}_exceeds_limit",
                f"The measured {what} of {v[name]:g} mm is above the limit of {out[limit]:.2f} mm.",
            )
    return out


def _mm(name: str, text: str, symbol: str, required: bool = True, zero: bool = False) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=not zero)


register(
    Calculation(
        id=CALC_ID,
        name="Shell fabrication tolerances: misalignment, peaking and out-of-roundness (GB/T 150.4)",
        version="2.0.0",
        summary=(
            "Limits of GB/T 150.4 for a welded shell: offset at category A and B joints, peaking at "
            "welded joints, difference between largest and smallest inside diameter (also near an "
            "opening) and straightness, with a check of measured values."
        ),
        keywords=(
            "weld misalignment",
            "joint offset",
            "peaking",
            "out-of-roundness",
            "ovality tolerance",
            "shell straightness",
            "对口错边量",
            "棱角度",
            "圆度",
            "直线度",
            "制造公差",
        ),
        inputs=(
            _mm("plate_thickness", "Thickness of the plate at the joint (the thinner one if they differ).", "δ_s"),
            Param(
                "joint_category",
                "Joint category: A (longitudinal) or B (circumferential). Choose B for the joint between a "
                "hemispherical head and the shell and for butt-welded inset nozzles.",
                kind="choice",
                choices=JOINTS,
            ),
            _mm("inside_diameter", "Inside diameter of the shell at the section.", "D_i"),
            _mm(
                "cladding_thickness",
                "Thickness of the cladding, for clad plate only (optional).",
                "δ_c",
                required=False,
            ),
            _mm("opening_diameter", "Diameter of a nearby opening (optional).", "d", required=False),
            _mm(
                "distance_to_opening",
                "Distance from the checked section to the centre of that opening.",
                "x",
                required=False,
                zero=True,
            ),
            _mm("shell_length", "Length of the shell, for the straightness limit (optional).", "L", required=False),
            Param(
                "orientation",
                "Vertical or horizontal vessel (matters for the straightness of shells longer than 30 m).",
                kind="choice",
                choices=("vertical", "horizontal"),
                default="horizontal",
                default_reason="the two differ only for vertical shells longer than 30 m",
            ),
            _mm("measured_misalignment", "Measured offset at the joint (optional).", "b", required=False, zero=True),
            _mm("measured_peaking", "Measured peaking (optional).", "E", required=False, zero=True),
            _mm(
                "measured_diameter_difference",
                "Measured largest minus smallest inside diameter at the section (optional).",
                "e",
                required=False,
                zero=True,
            ),
        ),
        outputs=(
            Output("misalignment_limit", "Largest offset at the joint.", "mm", "b_max"),
            Output("peaking_limit", "Largest peaking at a longitudinal or circumferential joint.", "mm", "E_max"),
            Output("roundness_limit", "Largest difference of inside diameters at one section.", "mm", "e_max"),
            Output("straightness_limit", "Straightness tolerance of the shell.", "mm", "ΔL_max"),
            Output("template_chord", "Chord of the template for the peaking check.", "mm", "l_t", intermediate=True),
        ),
        formulas=(
            "A joints: b ≤ δ_s/4 (δ_s ≤ 12), 3 mm (12 < δ_s ≤ 50), min(δ_s/16, 10 mm) (δ_s > 50)",
            "B joints: b ≤ δ_s/4 (δ_s ≤ 20), 5 mm (20 < δ_s ≤ 40), δ_s/8 (40 < δ_s ≤ 50), min(δ_s/8, 20 mm) (δ_s > 50)",
            "Clad plate: also b ≤ min(δ_c/2, 2 mm)",
            "E ≤ min(δ_s/10 + 2 mm, 5 mm), template chord max(D_i/6, 300 mm)",
            "e ≤ min(1 %·D_i + 2 %·d within one opening diameter, 25 mm)",
            "ΔL ≤ L/1000; vertical shells over 30 m: 0.5·L/1000 + 15 mm",
        ),
        assumptions=("Internal pressure vessel; where plates differ in thickness the offset excludes the difference.",),
        limitations=(
            "Out-of-roundness of vessels under external pressure follows a chart of the standard and is not covered.",
            "GB/T 150.4-2024 only; ASME and EN fabrication tolerances are not included.",
        ),
        sources=(GB1504,),
        related=("mechanical/V-2013", "mechanical/V-1005", "mechanical/V-2007"),
        formula=_formula,
    )
)
