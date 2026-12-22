"""mechanical/G-9102 — one floor of a multi-storey rigid frame under gravity load (substitute frame, floor by floor)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9102"

SLOPE_DEFLECTION = Source(
    title="Slope-deflection equations of one floor with the columns above and below it",
    license_status="own_derivation",
    note="Beam ends: M = 4kθ + 2kθ' ± wL²/12 with k = EI/L. A column whose far end turns by −r times the near end has "
    "the near moment 4k(1 − r/2)θ and the far moment 2k(1 − 2r)θ. So r = 0 is a fixed far end, r = 0.5 a pinned one, "
    "and r = 0.2 gives 0.9 times the fixed-end stiffness with a carry-over of 1/3.",
)


def column_factors(ratio: float) -> tuple[float, float]:
    """Near and far end moment over I·Eθ/h for a far end that turns by −ratio times the near end."""
    return 4.0 * (1.0 - ratio / 2.0), 2.0 * (1.0 - 2.0 * ratio)


def joint_rotations(bays: list[tuple[float, float, float]], columns: list[float]) -> list[float]:
    """Joint rotations times E from (span, I, load) of each bay and the column stiffness sum of each joint."""
    diagonal = list(columns)
    right = [0.0] * len(columns)
    off = []
    for i, (span, inertia, load) in enumerate(bays):
        k = inertia / span
        diagonal[i] += 4.0 * k
        diagonal[i + 1] += 4.0 * k
        off.append(2.0 * k)
        fixed_end = load * span**2 / 12.0
        right[i] += fixed_end
        right[i + 1] -= fixed_end
    # Tridiagonal elimination; the matrix is diagonally dominant
    for i, link in enumerate(off):
        ratio = link / diagonal[i]
        diagonal[i + 1] -= ratio * link
        right[i + 1] -= ratio * right[i]
    rotations = [0.0] * len(columns)
    rotations[-1] = right[-1] / diagonal[-1]
    for i in range(len(off) - 1, -1, -1):
        rotations[i] = (right[i] - off[i] * rotations[i + 1]) / diagonal[i]
    return rotations


def beam_forces(bay: tuple[float, float, float], left: float, right: float) -> dict[str, float]:
    """Hogging end moments, largest sagging moment and end shears of a bay from the joint rotations."""
    span, inertia, load = bay
    k = inertia / span
    fixed_end = load * span**2 / 12.0
    hog_left = fixed_end - 4.0 * k * left - 2.0 * k * right
    hog_right = fixed_end + 4.0 * k * right + 2.0 * k * left
    shear_left = load * span / 2.0 + (hog_left - hog_right) / span
    shear_right = load * span - shear_left
    sagging = max(-hog_left, -hog_right)
    if load > 0.0 and 0.0 < shear_left < load * span:
        sagging = shear_left**2 / (2.0 * load) - hog_left
    return {
        "beam_moment_left": hog_left,
        "beam_moment_right": hog_right,
        "beam_span_moment": sagging,
        "beam_shear_left": shear_left,
        "beam_shear_right": shear_right,
    }


def _formula(v, ctx):
    bays = [(row["span"], row["inertia"], row["load"]) for row in v["bays"]]
    columns = v["columns"]
    if len(columns) != len(bays) + 1:
        raise CalcError(
            "invalid_input",
            f"{len(bays)} bays need {len(bays) + 1} columns, but the columns table has {len(columns)} rows.",
            hint="Give one row for each column line from left to right.",
        )
    if all(load == 0.0 for _, _, load in bays):
        raise CalcError("invalid_input", "No bay carries a load.", hint="Give the line load of at least one beam.")
    lower_inertia = [row["lower_inertia"] for row in columns]
    upper_inertia = [row["upper_inertia"] for row in columns]
    if any(upper_inertia) and v["upper_height"] is None:
        raise CalcError(
            "invalid_input",
            "The columns above have a second moment of area, but upper_height is missing.",
            hint="Give the storey height above the floor, or set upper_inertia to 0 at the roof.",
        )
    report = 1 if v["report_bay"] is None else round(v["report_bay"])
    if report > len(bays):
        raise CalcError(
            "invalid_input",
            f"report_bay is {report}, but there are {len(bays)} bays.",
            hint="Give the row number of the bay in the bays table.",
        )
    lower_near, lower_far = column_factors(v["lower_far_end_ratio"])
    upper_near, upper_far = column_factors(v["upper_far_end_ratio"])
    lower = [inertia / v["lower_height"] for inertia in lower_inertia]
    upper = [inertia / v["upper_height"] if inertia else 0.0 for inertia in upper_inertia]
    stiffness = [lower_near * a + upper_near * b for a, b in zip(lower, upper, strict=True)]
    rotations = joint_rotations(bays, stiffness)
    forces = [beam_forces(bay, rotations[i], rotations[i + 1]) for i, bay in enumerate(bays)]

    out = dict(forces[report - 1])
    for side, joint in (("left", report - 1), ("right", report)):
        out[f"lower_column_top_{side}"] = lower_near * lower[joint] * rotations[joint]
        out[f"lower_column_base_{side}"] = lower_far * lower[joint] * rotations[joint]
        if any(upper_inertia):
            out[f"upper_column_base_{side}"] = upper_near * upper[joint] * rotations[joint]
    out["largest_support_moment"] = max(max(f["beam_moment_left"], f["beam_moment_right"]) for f in forces)
    out["largest_span_moment"] = max(f["beam_span_moment"] for f in forces)
    out["lower_stiffness_factor"] = lower_near / 4.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Floor of a rigid frame under gravity load (substitute frame, floor by floor)",
        version="1.0.0",
        summary=(
            "Beam and column moments of one floor in a multi-storey rigid frame under vertical line loads. The floor is cut out "
            "with the columns above and below it and solved by slope deflection. The far ends of the columns can be fixed, "
            "pinned or partly restrained. Returns end, span and column moments and shears for a chosen bay."
        ),
        keywords=(
            "substitute frame method",
            "frame gravity load moments",
            "approximate analysis of building frames vertical load",
            "floor by floor frame analysis",
            "continuous beam with columns moments",
            "slope deflection frame",
            "分层法",
            "多层框架竖向荷载近似计算",
            "框架梁端弯矩",
            "弯矩分配 框架",
        ),
        inputs=(
            Param(
                "bays",
                "Beams of the floor from left to right, one per row.",
                kind="table",
                max_rows=20,
                fields=(
                    Param("span", "Span between column centres.", unit="m", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "inertia",
                        "Second moment of area of the beam.",
                        unit="cm^4",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("load", "Line load on the beam, downwards.", unit="kN/m", hard_min=0.0),
                ),
            ),
            Param(
                "columns",
                "Column lines from left to right, one row more than the bays.",
                kind="table",
                max_rows=21,
                fields=(
                    Param(
                        "lower_inertia",
                        "Second moment of area of the column below the floor.",
                        unit="cm^4",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "upper_inertia",
                        "Second moment of area of the column above the floor; 0 at the roof.",
                        unit="cm^4",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "lower_height",
                "Storey height below the floor.",
                unit="m",
                symbol="h_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upper_height",
                "Storey height above the floor; leave it out at the roof.",
                unit="m",
                symbol="h_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lower_far_end_ratio",
                "Rotation of the lower column's far end against the near end: 0 fixed, 0.5 pinned.",
                symbol="r_l",
                default=0.0,
                default_reason="Far end fixed, as in the usual substitute frame.",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "upper_far_end_ratio",
                "The same for the column above; 0.2 gives the factor 0.9 and the carry-over 1/3.",
                symbol="r_u",
                default=0.0,
                default_reason="Far end fixed, as in the usual substitute frame.",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "report_bay",
                "Row number of the bay to report; the first bay when left out.",
                symbol="s",
                whole=True,
                required=False,
                hard_min=1,
            ),
        ),
        outputs=(
            Output("beam_moment_left", "Moment at the left end of the beam, hogging positive.", "kN*m", "M_L"),
            Output("beam_moment_right", "Moment at the right end of the beam, hogging positive.", "kN*m", "M_R"),
            Output("beam_span_moment", "Largest sagging moment in the beam.", "kN*m", "M_s"),
            Output("beam_shear_left", "Shear at the left end.", "kN", "V_L"),
            Output("beam_shear_right", "Shear at the right end.", "kN", "V_R"),
            Output("lower_column_top_left", "Top of the left column below, clockwise positive.", "kN*m", "M_l1"),
            Output("lower_column_base_left", "Base of the left column below.", "kN*m", "M_l2"),
            Output("upper_column_base_left", "Base of the left column above.", "kN*m", "M_u1"),
            Output("lower_column_top_right", "Top of the right column below, clockwise positive.", "kN*m", "M_r1"),
            Output("lower_column_base_right", "Base of the right column below.", "kN*m", "M_r2"),
            Output("upper_column_base_right", "Base of the right column above.", "kN*m", "M_u2"),
            Output("largest_support_moment", "Largest hogging moment at a beam end on the floor.", "kN*m", "M_h,max"),
            Output("largest_span_moment", "Largest sagging moment on the floor.", "kN*m", "M_s,max"),
            Output(
                "lower_stiffness_factor",
                "Stiffness of the lower columns against fixed far ends.",
                "1",
                "f_l",
                intermediate=True,
            ),
        ),
        formulas=(
            "Σ K_c·θ_i + Σ k_b·(4·θ_i + 2·θ_j) = Σ ±w·L²/12",
            "K_c = 4·(1 − r/2)·E·I_c/h",
            "M_far = 2·(1 − 2·r)·E·I_c·θ/h",
            "M_L = w·L²/12 − k_b·(4·θ_L + 2·θ_R)",
            "M_R = w·L²/12 + k_b·(4·θ_R + 2·θ_L)",
            "V_L = w·L/2 + (M_L − M_R)/L",
            "M_s = V_L²/(2·w) − M_L",
        ),
        assumptions=(
            "The floor does not sway, and loads on other floors do not change its moments.",
            "All beams and columns have the same elastic modulus and a constant section, with rigid joints.",
            "k_b = E·I_b/L. A joint rotation is positive clockwise.",
        ),
        limitations=(
            "This is an approximation. Frames with one-sided loads or uneven bays sway, and very flexible beams pass moment "
            "between floors; use a full frame analysis there.",
            "The moment in a column is the sum of its values from the floor above it and the floor below it. Add both runs.",
            "For the worst pattern of imposed load, run each pattern: loaded alternate bays, and adjacent bays.",
            "Lateral load is in G-9103; second-order effects are not included.",
        ),
        sources=(SLOPE_DEFLECTION,),
        related=("mechanical/G-9103", "mechanical/G-9101", "mechanical/G-3604"),
        formula=_formula,
    )
)
