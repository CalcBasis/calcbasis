"""mechanical/P-702 — suggested maximum spacing of supports for horizontal steel pipe and copper tube."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-702"

SPACING_TABLE = Source(
    title="Suggested maximum spacing of hangers for straight horizontal pipe: standard-weight steel pipe in "
    "water and in steam, gas or air service, and copper tube in water service, as listed by The Engineering "
    "ToolBox, 'Horizontal Pipe Hanger Supports - Spacing and Rod Size'",
    license_status="method_cited",
    note="The page names no standard. The steel values are those of the suggested support spacing table of "
    "ASME B31.1 (para. 121.5) and of MSS SP-58 (formerly SP-69); neither document was read. On 2026-12-15 the "
    "steel water and steam, gas or air spans for NPS 1, 2, 3, 4, 6, 8, 12, 16, 20 and 24 were checked against "
    "a second reproduction (Wermac, 'Pipe Supports Spacing'), which agrees, and which gives the basis: "
    "standard and heavier pipe up to 400 °C (750 °F), bending stress not above 15.86 MPa (2300 psi), a sag of "
    "2.5 mm (0.1 in), water-filled insulated pipe for water service, and no concentrated loads.",
    url="https://www.engineeringtoolbox.com/piping-support-d_362.html",
)

# NPS -> (steel pipe water, steel pipe steam/gas/air, copper tube water), spans in feet; None where not listed
SPANS_FT = {
    "1/2": (7, 8, 5),
    "3/4": (7, 9, 5),
    "1": (7, 9, 6),
    "1-1/2": (9, 12, 8),
    "2": (10, 13, 8),
    "2-1/2": (11, 14, 9),
    "3": (12, 15, 10),
    "4": (14, 17, 12),
    "6": (17, 21, 14),
    "8": (19, 24, 16),
    "10": (22, 26, 18),
    "12": (23, 30, 19),
    "14": (25, 32, None),
    "16": (27, 35, None),
    "18": (28, 37, None),
    "20": (30, 39, None),
    "24": (32, 42, None),
}
COLUMNS = {"steel_pipe_water": 0, "steel_pipe_steam_gas_air": 1, "copper_tube_water": 2}
FT = 0.3048


def _formula(v, ctx):
    span = SPANS_FT[v["nominal_size"]][COLUMNS[v["service"]]]
    if span is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: no spacing is listed for {v['service']} at NPS "
            f"{v['nominal_size']}. No result is returned.",
            hint="Copper tube is listed up to NPS 12. For other cases calculate the span with P-701.",
        )
    out = {"suggested_span": span * FT}
    if v["run_length"] is not None:
        count = max(1, -(-v["run_length"] // (span * FT)))
        out["number_of_spans"] = float(count)
        out["actual_span"] = v["run_length"] / count
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Suggested pipe support spacing",
        version="1.0.0",
        summary=(
            "Suggested maximum distance between supports of straight horizontal pipe by nominal size: "
            "standard-weight steel pipe filled with water or carrying steam, gas or air, and copper tube with "
            "water. Table values of the kind given in ASME B31.1 and MSS SP-58. With a run length it also "
            "gives the number of equal spans."
        ),
        keywords=(
            "pipe support spacing",
            "hanger spacing table",
            "maximum span",
            "MSS SP-58 spacing",
            "B31.1 support spacing",
            "支架间距表",
            "吊架间距",
            "管道最大跨距",
        ),
        inputs=(
            Param(
                "nominal_size",
                "Nominal pipe size (NPS), for example 2, 1-1/2 or 10.",
                kind="choice",
                choices=tuple(SPANS_FT),
            ),
            Param(
                "service",
                "'steel_pipe_water' for liquid-filled steel pipe, 'steel_pipe_steam_gas_air' for steel pipe "
                "carrying steam, gas or air, 'copper_tube_water' for copper tube with water. No default.",
                kind="choice",
                choices=tuple(COLUMNS),
            ),
            Param(
                "run_length",
                "Length of a straight run to divide into equal spans. Optional.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("suggested_span", "Suggested maximum distance between supports.", "m", "L_max"),
            Output("number_of_spans", "Smallest number of equal spans that keeps each within the suggested span.", "1"),
            Output("actual_span", "Span length when the run is divided into that number of spans.", "m"),
        ),
        formulas=("L_max: table value for the nominal size and service", "n = ⌈L/L_max⌉;  span = L/n"),
        assumptions=(
            "Straight horizontal runs of standard-weight (schedule 40 or STD) steel pipe, or copper tube, with "
            "ordinary insulation.",
            "No valves, flanges or other concentrated loads in the span, and no change of direction.",
        ),
        limitations=(
            "A gas or steam line that will be hydrotested on its permanent supports should use the water "
            "spacing or be checked with P-701.",
            "Thin-wall, plastic, lined and heavily insulated pipe, and lines that must drain, need shorter "
            "spans: calculate with P-701.",
            "Does not give hanger rod sizes or support loads.",
            "High-temperature service reduces the allowable span; these tables are usually limited to about 400 °C.",
        ),
        sources=(SPACING_TABLE,),
        related=("mechanical/P-701", "mechanical/P-105"),
        formula=_formula,
    )
)
