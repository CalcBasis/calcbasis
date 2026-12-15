"""mechanical/P-120 — copper water tube (ASTM B88 Types K, L, M) and tube wall gauges (BWG, SWG)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-120"
INCH = 25.4

B88 = Source(
    title="ASTM B88, Seamless Copper Water Tube: nominal dimensions of Types K, L and M, as reproduced by "
    "Engineers Edge, 'Copper Tubing Size Chart ASTM B88', and The Engineering ToolBox, 'ASTM B88 - Seamless "
    "Copper Water Tubes - Dimensions'",
    license_status="method_cited",
    note="Outside diameter and nominal wall of every size were read from the Engineers Edge chart on 2026-12-15 "
    "and compared with the Engineering ToolBox table (sizes 1/4 to 6): all agree except the 4 in Type L wall, "
    "0.110 in on Engineers Edge and 0.114 in on the Engineering ToolBox. 0.110 in is used: it matches the "
    "inside diameter 3.905 in of the same chart and reproduces the rated pressures of the Copper Development "
    "Association's tables (mechanical/P-235). The standard itself was not read. Tolerances are not tabulated "
    "here.",
    url="https://www.engineersedge.com/fluid_flow/copper_tubing_size_chart_astm_b88_13181.htm",
)
GAUGES = Source(
    title="Birmingham Wire Gauge (BWG) and Imperial Standard Wire Gauge (SWG) thicknesses, as tabulated in the "
    "open-source fluids library (fluids.piping, MIT licence) and by The Engineering ToolBox ('BWG - Birmingham "
    "Wire Gauge', 'SWG - Standard Wire Gauge')",
    license_status="public_domain",
    note="Gauges 1 to 36 of both systems were compared between the two tabulations on 2026-12-15. BWG agrees "
    "throughout. SWG agrees except gauge 28 (0.0149 in in fluids, 0.0148 in on the Engineering ToolBox); 0.0148 "
    "in, the value of the British legal definition, is used.",
    url="https://www.engineeringtoolbox.com/BWG-wire-gage-d_508.html",
)

SIZES = ("1/4", "3/8", "1/2", "5/8", "3/4", "1", "1-1/4", "1-1/2", "2", "2-1/2", "3", "3-1/2", "4", "5", "6", "8", "10", "12")  # fmt: skip
# nominal size -> outside diameter, in (nominal size + 1/8 in)
OUTSIDE_IN = dict(zip(SIZES, (0.375, 0.5, 0.625, 0.75, 0.875, 1.125, 1.375, 1.625, 2.125, 2.625, 3.125, 3.625, 4.125, 5.125, 6.125, 8.125, 10.125, 12.125), strict=True))  # fmt: skip
# nominal wall, in, in the order of SIZES; None where the type is not made
WALL_IN = {
    "type_k": (0.035, 0.049, 0.049, 0.049, 0.065, 0.065, 0.065, 0.072, 0.083, 0.095, 0.109, 0.120, 0.134, 0.160, 0.192, 0.271, 0.338, 0.405),
    "type_l": (0.030, 0.035, 0.040, 0.042, 0.045, 0.050, 0.055, 0.060, 0.070, 0.080, 0.090, 0.100, 0.110, 0.125, 0.140, 0.200, 0.250, 0.280),
    "type_m": (None, 0.025, 0.028, None, 0.032, 0.035, 0.042, 0.049, 0.058, 0.065, 0.072, 0.083, 0.095, 0.109, 0.122, 0.170, 0.212, 0.254),
}  # fmt: skip
# gauge 1 to 36 -> thickness, in
GAUGE_IN = {
    "bwg": (0.300, 0.284, 0.259, 0.238, 0.220, 0.203, 0.180, 0.165, 0.148, 0.134, 0.120, 0.109, 0.095, 0.083, 0.072, 0.065, 0.058, 0.049, 0.042, 0.035, 0.032, 0.028, 0.025, 0.022, 0.020, 0.018, 0.016, 0.014, 0.013, 0.012, 0.010, 0.009, 0.008, 0.007, 0.005, 0.004),
    "swg": (0.300, 0.276, 0.252, 0.232, 0.212, 0.192, 0.176, 0.160, 0.144, 0.128, 0.116, 0.104, 0.092, 0.080, 0.072, 0.064, 0.056, 0.048, 0.040, 0.036, 0.032, 0.028, 0.024, 0.022, 0.020, 0.018, 0.0164, 0.0148, 0.0136, 0.0124, 0.0116, 0.0108, 0.0100, 0.0092, 0.0084, 0.0076),
}  # fmt: skip
SERIES = (*WALL_IN, *GAUGE_IN)


def copper_tube(series: str, size: str, calc_id: str = CALC_ID) -> tuple[float, float]:
    """(outside diameter, nominal wall) in mm of an ASTM B88 tube."""
    wall = WALL_IN[series][SIZES.index(size)]
    if wall is None:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: Type M tube is not listed in nominal size {size}. No "
            "result is returned.",
            hint="Type M starts at 3/8 and has no 5/8 size; use Type L or K.",
        )
    return OUTSIDE_IN[size] * INCH, wall * INCH


def _formula(v, ctx):
    series = v["series"]
    if series in WALL_IN:
        if v["nominal_size"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: nominal_size is needed for copper tube Types K, L and M.",
                hint='For example nominal_size "3/4".',
            )
        if v["gauge"] is not None or v["outside_diameter"] is not None:
            ctx.warn("inputs_ignored", "gauge and outside_diameter are not used for copper tube Types K, L and M.")
        od, wall = copper_tube(series, v["nominal_size"])
    else:
        if v["gauge"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: gauge is needed for the {series.upper()} series.",
                hint="For example gauge 16.",
            )
        gauge = v["gauge"]
        if gauge != int(gauge):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: gauge {gauge:g} is not a whole number. No result is "
                "returned.",
                hint="Gauges 1 to 36 are tabulated.",
            )
        wall = GAUGE_IN[series][int(gauge) - 1] * INCH
        od = v["outside_diameter"]
    out = {"wall_thickness": wall, "wall_thickness_inch": wall / INCH}
    if od is not None:
        bore = od - 2.0 * wall
        if bore <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: twice the wall ({2.0 * wall:.3f} mm) is not less than "
                f"the outside diameter ({od:g} mm). No result is returned.",
                hint="Check the gauge and the outside diameter.",
            )
        out.update(outside_diameter=od, inside_diameter=bore, flow_area=math.pi / 4.0 * bore**2)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Copper water tube and tube wall gauges (ASTM B88 Types K, L, M; BWG; SWG)",
        version="1.0.0",
        summary=(
            "Looks up the outside diameter and nominal wall of ASTM B88 copper water tube Types K, L and M in "
            "nominal sizes 1/4 to 12, or the wall thickness of a Birmingham Wire Gauge (BWG) or Imperial "
            "Standard Wire Gauge (SWG) number 1 to 36 as used for instrument and heat exchanger tubing, and "
            "gives the inside diameter and bore area."
        ),
        keywords=(
            "copper tube dimensions",
            "ASTM B88",
            "Type K L M copper",
            "BWG",
            "Birmingham wire gauge",
            "SWG",
            "tube wall gauge",
            "instrument tubing wall",
            "铜管尺寸",
            "铜管壁厚",
            "线规",
            "仪表管壁厚",
        ),
        inputs=(
            Param(
                "series",
                "type_k, type_l or type_m (ASTM B88 copper water tube; K is the heaviest wall), or bwg or swg "
                "(wall thickness by gauge number).",
                kind="choice",
                choices=SERIES,
            ),
            Param(
                "nominal_size",
                'Nominal size of copper tube as text, for example "1/2", "1-1/4", "4". The outside diameter is '
                "1/8 in larger than the nominal size. Needed for Types K, L and M.",
                kind="choice",
                choices=SIZES,
                required=False,
            ),
            Param(
                "gauge",
                "Gauge number 1 to 36. Needed for bwg and swg.",
                symbol="n",
                required=False,
                hard_min=1.0,
                hard_max=36.0,
            ),
            Param(
                "outside_diameter",
                "Outside diameter of a gauge tube, to get its inside diameter. Optional; not used for copper "
                "tube Types K, L and M.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("wall_thickness", "Nominal wall thickness.", "mm", "t"),
            Output("outside_diameter", "Outside diameter (as given, for gauge tubes).", "mm", "D"),
            Output("inside_diameter", "Inside diameter D − 2t with the nominal wall.", "mm", "d"),
            Output("flow_area", "Cross-sectional area of the bore.", "mm**2", "A", intermediate=True),
            Output("wall_thickness_inch", "Wall thickness in inches, as tabulated.", "inch", intermediate=True),
        ),
        formulas=("d = D − 2·t", "A = π·d²/4"),
        assumptions=(
            "Nominal dimensions; the tabulated inch values are converted at 25.4 mm per inch.",
            "Copper tube sizes: outside diameter = nominal size + 1/8 in.",
        ),
        limitations=(
            "Tolerances on diameter and wall are not included; pressure ratings use the minimum wall "
            "(mechanical/P-235).",
            "ASTM B88M metric tube, ACR tube (ASTM B280), DWV tube and EN 1057 tube have other dimensions and "
            "are not tabulated.",
            "Gauge numbers above 36 and the 'aught' sizes (0, 00, ...) are not tabulated.",
        ),
        sources=(B88, GAUGES),
        related=("mechanical/P-235", "mechanical/P-101", "mechanical/P-105"),
        formula=_formula,
    )
)
