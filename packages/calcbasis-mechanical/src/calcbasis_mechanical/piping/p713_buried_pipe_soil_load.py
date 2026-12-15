"""mechanical/P-713 — earth load on a buried pipe: soil prism and Marston trench load."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-713"

OUTSIDE_DIAMETER = Param(
    "outside_diameter",
    "Outside diameter of the pipe.",
    unit="mm",
    symbol="D",
    hard_min=0.0,
    hard_min_exclusive=True,
)
COVER_DEPTH = Param(
    "cover_depth",
    "Depth of fill from the ground surface to the top of the pipe.",
    unit="m",
    symbol="H",
    hard_min=0.0,
    hard_min_exclusive=True,
)

MARSTON = Source(
    title="Marston, A. and Anderson, A. O., 'The Theory of Loads on Pipes in Ditches', Iowa Engineering "
    "Experiment Station Bulletin 31 (1913); Spangler's adaptation for flexible pipe",
    license_status="method_cited",
    note="Trench load W = C_d·γ·B_d² with C_d = (1 − e^(−2Kμ′H/B_d))/(2Kμ′); for a flexible pipe with well "
    "compacted sidefill the load is taken as C_d·γ·B_d·D. The bulletin was not read. The form of C_d and the "
    "Kμ′ values 0.165 (gravel), 0.150 (sand), 0.130 and 0.110 (silts and clays with liquid limit below and "
    "above 50) were checked against the National Clay Pipe Institute engineering manual, chapter 4 (2017); "
    "the upper value 0.1924 for cohesionless granular material is quoted from memory.",
    url="https://ncpi.org/wp-content/uploads/2023/04/Chapter-4-Structural-Analysis-of-Rigid-Conduits-2017.pdf",
)
PRISM = Source(
    title="Soil prism load: the weight of the column of soil directly above the pipe",
    license_status="own_derivation",
    note="W = γ·H·D, with no arching either way. It is the load commonly used for flexible pipe and is the "
    "input to the Iowa deflection formula (mechanical/P-715).",
)


def load_coefficient(k_mu: float, cover: float, width: float) -> float:
    return (1.0 - math.exp(-2.0 * k_mu * cover / width)) / (2.0 * k_mu)


def _formula(v, ctx):
    d = v["outside_diameter"] * 1e-3
    cover = v["cover_depth"]
    gamma = v["soil_unit_weight"]
    out = {"prism_pressure": gamma * cover, "prism_load": gamma * cover * d}
    width = v["trench_width"]
    k_mu = v["friction_product"]
    if width is None:
        if k_mu is not None:
            ctx.warn("friction_product_ignored", "friction_product is used only together with trench_width.")
        return out
    if k_mu is None:
        raise CalcError(
            "missing_input",
            "friction_product (Kμ′) is required when trench_width is given.",
            hint="Use 0.165 for gravel, 0.150 for sand, 0.130 for ordinary silt and clay, 0.110 for plastic clay.",
        )
    if width < d:
        raise CalcError(
            "invalid_value",
            f"The trench width ({width:g} m) is smaller than the pipe diameter ({d:g} m).",
            hint="Give the trench width at the level of the top of the pipe.",
        )
    c_d = load_coefficient(k_mu, cover, width)
    out["load_coefficient"] = c_d
    out["trench_load_rigid"] = c_d * gamma * width**2
    out["trench_load_flexible"] = c_d * gamma * width * d
    out["arching_ratio"] = out["trench_load_flexible"] / out["prism_load"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Earth load on a buried pipe",
        version="1.0.0",
        summary=(
            "Dead load of the soil on a buried pipe: the soil prism load γ·H·D, and for a pipe in a trench the "
            "Marston load C_d·γ·B_d² for rigid pipe and C_d·γ·B_d·D for flexible pipe, with the load "
            "coefficient C_d from the trench friction."
        ),
        keywords=(
            "buried pipe earth load",
            "Marston trench load",
            "soil prism load",
            "load coefficient Cd",
            "pipe backfill load",
            "埋地管土荷载",
            "马斯顿公式",
            "管顶土压力",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            COVER_DEPTH,
            Param(
                "soil_unit_weight",
                "Unit weight of the backfill as placed (moist, or saturated if it can become so). Often 17 to "
                "21 kN/m³; take it from the geotechnical report. No default.",
                unit="kN/m**3",
                symbol="γ",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=14.0,
                soft_max=23.0,
                range_reason="compacted mineral backfill lies between about 16 and 22 kN/m³.",
            ),
            Param(
                "trench_width",
                "Width of the trench at the top of the pipe. Optional: when given, the Marston trench loads are "
                "returned as well as the prism load.",
                unit="m",
                symbol="B_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "friction_product",
                "Kμ′: the lateral pressure ratio of the backfill times its friction coefficient against the "
                "trench wall. Required with trench_width. Usual values: 0.165 gravel, 0.150 sand, 0.130 silts "
                "and clays of low plasticity, 0.110 plastic clay. A lower value gives a higher load. No default.",
                symbol="Kμ′",
                required=False,
                hard_min=0.05,
                hard_max=0.1924,
            ),
        ),
        outputs=(
            Output("prism_load", "Soil prism load per unit length of pipe.", "kN/m", "W_p"),
            Output("prism_pressure", "Vertical soil pressure at the top of the pipe.", "kPa", "p_s"),
            Output("trench_load_rigid", "Marston trench load on a rigid pipe.", "kN/m", "W_d"),
            Output("trench_load_flexible", "Trench load on a flexible pipe with compacted sidefill.", "kN/m", "W_c"),
            Output("load_coefficient", "Marston trench load coefficient.", "1", "C_d"),
            Output(
                "arching_ratio",
                "Flexible-pipe trench load over the prism load (below 1: the trench walls carry part of the fill).",
                "1",
                "W_c/W_p",
                intermediate=True,
            ),
        ),
        formulas=(
            "p_s = γ·H",
            "W_p = γ·H·D",
            "C_d = (1 − e^(−2·Kμ′·H/B_d))/(2·Kμ′)",
            "W_d = C_d·γ·B_d²",
            "W_c = C_d·γ·B_d·D",
        ),
        assumptions=(
            "The fill is uniform and level, with no surcharge; live loads are added separately.",
            "The Marston load assumes a trench with near-vertical walls in undisturbed ground, narrow enough "
            "that the backfill settles relative to the walls and hangs on them.",
            "The flexible-pipe trench load assumes the sidefill is compacted to about the stiffness of the pipe.",
        ),
        limitations=(
            "Marston's trench load only applies below the transition width. In a wide trench or under an "
            "embankment a rigid pipe attracts more than the prism load (positive projection), which is not "
            "calculated here.",
            "Long-term loads in a trench tend toward the prism load as the wall friction relaxes; using the "
            "prism load for flexible pipe is the cautious choice.",
            "No live load, groundwater, frost or pipe-strength check; see mechanical/P-715 for the deflection "
            "of flexible pipe.",
        ),
        sources=(MARSTON, PRISM),
        related=("mechanical/P-715", "mechanical/P-719"),
        formula=_formula,
    )
)
