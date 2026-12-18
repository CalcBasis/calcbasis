"""mechanical/G-9105 — storey drift of a rigid frame: shear (racking) and overall bending components."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9105"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

DRIFT = Source(
    title="Approximate drift of rigid frames (Smith & Coull, Tall Building Structures: Analysis and Design; "
    "Taranath, Structural Analysis and Design of Tall Buildings)",
    license_status="public_domain",
    note="Racking of a typical storey with points of contraflexure at mid-height of columns and midspan of "
    "beams: δ = V·h²/(12·E)·(1/ΣK_c + 1/ΣK_b). Overall bending from column axial strain: the frame as a "
    "cantilever of second moment of area A·B²/2.",
)


def racking_drift(shear: float, height: float, modulus: float, column_sum: float, beam_sum: float):
    """Column-flexure and beam-flexure parts of the storey drift; N, mm, MPa, ΣI/h and ΣI/L in mm³."""
    factor = shear * height**2 / (12.0 * modulus)
    return factor / column_sum, factor / beam_sum


def _formula(v, ctx):
    h = v["storey_height"] * 1e3
    shear = v["storey_shear"] * 1e3
    modulus = v["elastic_modulus"]
    column_sum = v["column_inertia_sum"] / h
    beam_sum = v["beam_inertia_sum"] / (v["beam_span"] * 1e3)
    from_columns, from_beams = racking_drift(shear, h, modulus, column_sum, beam_sum)
    drift = from_columns + from_beams
    out = {
        "storey_drift": drift,
        "drift_from_columns": from_columns,
        "drift_from_beams": from_beams,
        "drift_ratio": h / drift,
        "drift_angle": drift / h,
        "beam_share": from_beams / drift,
        "storey_stiffness": shear / drift * 1e-3,
    }
    bending = (v["total_height"], v["total_load"], v["chord_area"], v["frame_width"])
    given = sum(x is not None for x in bending)
    if 0 < given < 4:
        raise CalcError(
            "missing_input",
            "The overall bending part needs total_height, total_load, chord_area and frame_width together.",
            hint="Give all four, or none of them to get the storey racking drift only.",
        )
    if given == 4:
        height, load, area, width = (
            v["total_height"] * 1e3,
            v["total_load"] * 1e3,
            v["chord_area"],
            v["frame_width"] * 1e3,
        )
        inertia = area * width**2 / 2.0
        top = load * height**3 / (8.0 * modulus * inertia)
        out["frame_inertia"] = inertia
        out["bending_top_deflection"] = top
        out["bending_top_ratio"] = height / top
    if h / drift < 200.0:
        ctx.warn(
            "large_drift",
            f"The storey drift is height/{h / drift:.0f}. Drift limits for wind are commonly in the range "
            "height/300 to height/500; check the limit of the governing standard.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Storey drift of a rigid frame",
        version="1.0.0",
        summary=(
            "Lateral drift of a typical storey of a rigid (moment) frame from the bending of its columns and "
            "beams, with the split between the two, the drift ratio and the storey stiffness. Optionally "
            "adds the top deflection from overall bending of the frame, caused by shortening and "
            "lengthening of the exterior columns, under a uniformly distributed lateral load."
        ),
        keywords=(
            "storey drift",
            "interstorey drift estimate",
            "frame lateral stiffness",
            "racking drift",
            "drift ratio",
            "cantilever bending of frame",
            "层间位移",
            "框架侧移",
            "剪切型变形",
            "弯曲型变形",
            "层间位移角",
        ),
        inputs=(
            Param("storey_shear", "Total shear in the storey.", unit="kN", symbol="V", **_POS),
            Param("storey_height", "Height of the storey.", unit="m", symbol="h", **_POS),
            Param(
                "column_inertia_sum",
                "Sum of the second moments of area of all columns in the storey.",
                unit="mm**4",
                symbol="ΣI_c",
                **_POS,
            ),
            Param(
                "beam_inertia_sum",
                "Sum of the second moments of area of all beams at one floor of the frame. If the floors "
                "above and below differ, use their mean.",
                unit="mm**4",
                symbol="ΣI_b",
                **_POS,
            ),
            Param("beam_span", "Span of the beams.", unit="m", symbol="L", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. No default, because the value differs between standards.",
                unit="MPa",
                symbol="E",
                **_POS,
            ),
            Param(
                "total_height",
                "Total height of the frame, for the overall bending part.",
                unit="m",
                symbol="H",
                required=False,
                **_POS,
            ),
            Param(
                "total_load",
                "Total lateral load on the frame, uniformly distributed over its height.",
                unit="kN",
                symbol="W",
                required=False,
                **_POS,
            ),
            Param("chord_area", "Area of each exterior column.", unit="mm**2", symbol="A_c", required=False, **_POS),
            Param(
                "frame_width", "Distance between the exterior columns.", unit="m", symbol="B", required=False, **_POS
            ),
        ),
        outputs=(
            Output("storey_drift", "Racking drift of the storey.", "mm", "δ"),
            Output("drift_ratio", "Storey height divided by the drift.", "1", "h/δ"),
            Output("drift_from_columns", "Part of the drift from bending of the columns.", "mm", "δ_c"),
            Output("drift_from_beams", "Part of the drift from bending of the beams.", "mm", "δ_b"),
            Output("beam_share", "Fraction of the drift caused by beam bending.", "1", "δ_b/δ"),
            Output("storey_stiffness", "Lateral stiffness of the storey.", "kN/mm", "K_s"),
            Output(
                "bending_top_deflection",
                "Top deflection from overall bending of the frame (when the four optional inputs are given).",
                "mm",
                "Δ_f",
            ),
            Output(
                "bending_top_ratio", "Total height divided by the top deflection from overall bending.", "1", "H/Δ_f"
            ),
            Output("drift_angle", "Drift divided by storey height.", "1", "θ", intermediate=True),
            Output(
                "frame_inertia",
                "Second moment of area of the exterior columns about the frame centre.",
                "mm**4",
                "I_g",
                intermediate=True,
            ),
        ),
        formulas=(
            "δ_c = V·h²/(12·E·Σ(I_c/h))",
            "δ_b = V·h²/(12·E·Σ(I_b/L))",
            "δ = δ_c + δ_b",
            "I_g = A_c·B²/2",
            "Δ_f = W·H³/(8·E·I_g)",
        ),
        assumptions=(
            "Points of contraflexure at mid-height of the columns and at midspan of the beams, as in a "
            "regular intermediate storey with similar storeys above and below.",
            "All beams have the same span; with unequal spans enter beam_inertia_sum and beam_span so that "
            "their quotient equals Σ(I_b/L).",
            "Overall bending counts only the two exterior columns, which is slightly conservative, and takes "
            "the lateral load as uniform over the height.",
        ),
        limitations=(
            "The bottom storey behaves differently (fixed bases reduce the drift, pinned bases increase it) "
            "and the top storey has only half the beam restraint; this formula is for the storeys between.",
            "Joint panel deformation, shear deformation of members and second-order effects are not included.",
        ),
        sources=(DRIFT,),
        related=("mechanical/G-9103", "mechanical/G-9101", "mechanical/G-4302", "mechanical/G-4305"),
        formula=_formula,
    )
)
