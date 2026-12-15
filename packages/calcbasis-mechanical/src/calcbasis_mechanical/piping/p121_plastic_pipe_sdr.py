"""mechanical/P-121 — plastic pipe dimension ratio (SDR), pipe series and pressure rating."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p201_b313_wall_thickness import OUTSIDE_DIAMETER

CALC_ID = "mechanical/P-121"

SDR_RATING = Source(
    title="PE100+ Association, technical guidance: SDR and pressure rating of polyethylene pipe",
    license_status="method_cited",
    note="SDR = d_n/e_n; the hoop stress in the wall is p·(SDR − 1)/2, so with the design stress MRS/C the "
    "maximum operating pressure is MOP = 20·MRS/(C·(SDR − 1)) in bar with MRS in MPa. The page gives C = 1.25 "
    "as the minimum for water and the example PE100 (MRS 10 MPa), SDR 11: 16 bar. Read on 2026-12-15; the "
    "formulas and the example agree with this calculation.",
    url="https://www.pe100plus.com/PE-Pipes/Technical-guidance/model/Design/SDR/pressure-rating-i1047.html",
)
ISO_SERIES = Source(
    title="ISO 4065, Thermoplastics pipes: universal wall thickness table; ISO 12162, classification and "
    "design coefficient; ASTM D3035 and D2837 (dimension ratio and hydrostatic design stress)",
    license_status="method_cited",
    note="Pipe series S = (SDR − 1)/2 and PN = 10·σ_s/S with σ_s = MRS/C. The ASTM form is the same equation, "
    "PR = 2·HDS/(DR − 1), with the hydrostatic design stress HDS in place of MRS/C. The standards themselves "
    "were not read; their published wall thickness tables use preferred-number series values and rounding, so "
    "a table thickness can differ from d_n/SDR by one or two tenths of a millimetre.",
)


def _formula(v, ctx):
    od, sdr = v["outside_diameter"], v["sdr"]
    mrs, c = v["minimum_required_strength"], v["design_coefficient"]
    if (mrs is None) != (c is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: minimum_required_strength and design_coefficient go together; give both for a pressure "
            "rating or neither for dimensions only.",
            hint="PE100 has MRS 10 MPa; C is at least 1.25 for PE water pipe and 2.0 for PE gas pipe.",
        )
    wall = od / sdr
    out = {
        "wall_thickness": wall,
        "inside_diameter": od - 2.0 * wall,
        "pipe_series": (sdr - 1.0) / 2.0,
    }
    if mrs is not None:
        if c < 1.25:
            ctx.warn(
                "design_coefficient_low",
                f"A design coefficient of {c:g} is below 1.25, the smallest value the product standards use for "
                "any thermoplastic pressure pipe.",
            )
        stress = mrs / c
        out["design_stress"] = stress
        out["pressure_rating"] = 20.0 * stress / (sdr - 1.0)
        ctx.warn(
            "rating_at_20C_water",
            "The rating is for 20 °C and a 50-year life. Apply the material's temperature derating factor above "
            "20 °C, and use the design coefficient the product standard requires for the fluid.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plastic pipe SDR, pipe series and pressure rating",
        version="1.0.0",
        summary=(
            "Minimum wall thickness, bore and pipe series S of a thermoplastic pipe from its outside diameter "
            "and standard dimension ratio, and the nominal pressure PN = 20·MRS/(C·(SDR − 1)) from the "
            "material's minimum required strength and the design coefficient."
        ),
        keywords=(
            "SDR",
            "standard dimension ratio",
            "PE100 pressure rating",
            "HDPE pipe PN",
            "pipe series S",
            "minimum required strength MRS",
            "塑料管 SDR",
            "PE 管公称压力",
            "聚乙烯管壁厚",
        ),
        inputs=(
            OUTSIDE_DIAMETER,
            Param(
                "sdr",
                "Standard dimension ratio, outside diameter over minimum wall thickness (common values 7.4, 9, 11, "
                "13.6, 17, 21, 26, 33, 41).",
                symbol="SDR",
                hard_min=2.0,
                hard_min_exclusive=True,
                soft_min=6.0,
                soft_max=51.0,
                range_reason="standard series run from about SDR 6 to SDR 51.",
            ),
            Param(
                "minimum_required_strength",
                "Minimum required strength of the material at 20 °C and 50 years: 10 MPa for PE100, 8 MPa for PE80, "
                "25 MPa for PVC-U 250. Give it with design_coefficient to get a pressure rating.",
                unit="MPa",
                symbol="MRS",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_coefficient",
                "Overall service design coefficient C from the product standard (at least 1.25 for PE water pipe, "
                "2.0 for PE gas pipe). No default.",
                symbol="C",
                required=False,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("wall_thickness", "Minimum wall thickness d_n/SDR.", "mm", "e_n"),
            Output("inside_diameter", "Bore with the minimum wall thickness.", "mm", "d_i"),
            Output("pipe_series", "Pipe series number S = (SDR − 1)/2.", "1", "S"),
            Output("design_stress", "Design stress MRS/C.", "MPa", "σ_s", intermediate=True),
            Output("pressure_rating", "Nominal pressure at 20 °C.", "bar", "PN"),
        ),
        formulas=(
            "e_n = d_n/SDR, d_i = d_n − 2·e_n",
            "S = (SDR − 1)/2",
            "σ_s = MRS/C",
            "PN = 10·σ_s/S = 20·MRS/(C·(SDR − 1))   (bar, MPa)",
        ),
        assumptions=(
            "Thin-wall hoop stress at the mean diameter, as in the plastics pipe standards.",
            "Water at 20 °C and a 50-year design life, the basis of MRS.",
        ),
        limitations=(
            "No temperature derating, no surge or fatigue allowance and no chemical resistance factor; "
            "mechanical/P-233 rates the pipe with a temperature factor and by the North American HDB method.",
            "The wall thickness is d_n/SDR without the rounding and tolerances of the product standard's table; "
            "the real bore is smaller by the wall tolerance.",
            "Not for fittings, and not for glass-reinforced or multilayer pipe.",
        ),
        sources=(SDR_RATING, ISO_SERIES),
        related=("mechanical/P-233", "mechanical/P-101", "mechanical/P-103", "mechanical/P-304"),
        formula=_formula,
    )
)
