"""mechanical/L-6203 — reliability factor for redundancy, ASCE 7-02 9.5.2.4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import FT, asce7_02, warn_edition

CALC_ID = "mechanical/L-6203"


def _formula(v, ctx):
    warn_edition(ctx)
    ratio = v["element_shear"] / v["storey_shear"]
    if ratio > 1.0 + 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the element shear exceeds the storey shear.",
            hint="Give the share of one element (two adjacent columns for a moment frame) in the storey shear.",
        )
    if v["element"] == "shear_wall":
        if v["wall_length"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a shear wall needs its length.", hint="Give wall_length.")
        factor = 10.0 * FT / v["wall_length"]
        ratio *= min(factor, 1.0) if v["light_frame"] == "yes" else factor
    raw = 2.0 - 20.0 * FT / (ratio * v["floor_area"] ** 0.5)
    rho = raw * (0.8 if v["dual_system"] == "yes" else 1.0)
    rho = min(max(rho, 1.0), 1.5)
    if v["design_category"] in ("A", "B", "C"):
        rho = 1.0
    elif v["special_moment_frames_only"] == "yes":
        limit = 1.25 if v["design_category"] == "D" else 1.1
        if rho > limit * (1.0 + 1e-9):
            ctx.warn("too_few_frames", f"Special moment frames alone need a layout with a factor of at most {limit:g}.")
    return {"redundancy_factor": rho, "element_ratio": ratio, "calculated_value": raw}


register(
    Calculation(
        id=CALC_ID,
        name="Redundancy (reliability) factor ρ (ASCE 7-02)",
        version="1.0.0",
        summary="Reliability factor ρ for structural redundancy to ASCE 7-02 from the share of the most loaded element in the storey shear and the floor area, for one storey.",
        keywords=(
            "ASCE 7-02",
            "redundancy factor rho",
            "reliability factor",
            "r max",
            "20 / sqrt A",
            "special moment frame redundancy",
            "美标地震",
            "冗余度系数",
            "可靠度系数",
        ),
        inputs=(
            Param(
                "design_category",
                "Seismic design category (mechanical/L-6008).",
                kind="choice",
                choices=("A", "B", "C", "D", "E", "F"),
            ),
            Param(
                "element",
                "Most heavily loaded element of the storey.",
                kind="choice",
                choices=("brace", "moment_frame_columns", "shear_wall"),
            ),
            Param(
                "element_shear",
                "Its shear: horizontal force of the brace, sum of two adjacent columns, or shear of the wall.",
                unit="kN",
                symbol="V_el",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "storey_shear",
                "Total design storey shear.",
                unit="kN",
                symbol="V_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_area",
                "Area of the diaphragm just above the storey.",
                unit="m^2",
                symbol="A_x",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_length",
                "Length of the wall or wall pier.",
                unit="m",
                symbol="l_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "light_frame",
                "Light-frame construction.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The general rule.",
            ),
            Param(
                "dual_system",
                "Dual system.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The general rule.",
            ),
            Param(
                "special_moment_frames_only",
                "Lateral system of special moment frames only.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The general rule.",
            ),
        ),
        outputs=(
            Output("redundancy_factor", "Reliability factor of the storey.", "1", "ρ_x"),
            Output("element_ratio", "Element-storey shear ratio, with the wall factor.", "1", "r_max"),
            Output("calculated_value", "Value of the equation before the limits.", "1", "ρ_calc"),
        ),
        formulas=(
            "ρ_x = 2 − 20/(r_max √A_x), A_x in ft² (6.1 with m²)",
            "r_max = V_el/V_x; shear wall: times 10/l_w (l_w in ft), not more than 1.0 for light frames",
            "dual system: 0.8 ρ_x",
            "1.0 ≤ ρ ≤ 1.5; categories A, B, C: ρ = 1.0",
        ),
        assumptions=(
            "For columns shared by two bays with moment connections on both sides, 70 % of the column shear may be used.",
        ),
        limitations=(
            "The building takes the largest value of all storeys and both directions.",
            "Later editions replaced this equation by fixed values.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("9.5.2.4, Eq. 9.5.2.4.2-1", "Reliability factor and its limits."),),
        related=(
            "mechanical/L-6201",
            "mechanical/L-6106",
        ),
        formula=_formula,
    )
)
