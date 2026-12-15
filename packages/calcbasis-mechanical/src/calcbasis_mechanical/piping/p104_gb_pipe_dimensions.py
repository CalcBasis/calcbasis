"""mechanical/P-104 — Chinese steel pipe dimensions by outside diameter and wall thickness (GB/T 17395 series)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p101_steel_pipe_dimensions import STEEL_DENSITY, dimensions

CALC_ID = "mechanical/P-104"

GB_17395 = Source(
    title="GB/T 17395, Dimensions, shapes, masses and tolerances of seamless steel tubes (welded pipe: "
    "GB/T 21835; chemical industry pipe series: HG/T 20553)",
    license_status="method_cited",
    note="None of these standards was read. The outside diameters are the series 1 values; on 2026-12-15 the "
    "list was checked against an excerpt of GB/T 17395-1998 table 1 (mechtool.cn), which agrees: they are the "
    "ISO 4200 diameters rounded to whole millimetres up to 356 mm (21.3 becomes 21, 88.9 becomes 89, 323.9 "
    "becomes 325). The "
    "DN assignment is the usual one. The mass formula W = 0.0246615·(D − S)·S with steel at 7.85 kg/dm³ is "
    "the standard one. Wall thickness is not checked against the standard's table.",
)

# outside diameter as text: DN
SIZES = {
    "10": 6, "13.5": 8, "17": 10, "21": 15, "27": 20, "34": 25, "42": 32, "48": 40, "60": 50, "76": 65,
    "89": 80, "114": 100, "140": 125, "168": 150, "219": 200, "273": 250, "325": 300, "356": 350, "406": 400,
    "457": 450, "508": 500, "610": 600,
}  # fmt: skip


def _formula(v, ctx):
    od = float(v["outside_diameter_series"])
    wall = v["wall_thickness"]
    if 2.0 * wall >= od:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: twice the wall thickness ({2.0 * wall:g} mm) is not "
            f"smaller than the outside diameter ({od:g} mm), so there is no bore. No result is returned.",
            hint="Check the unit of wall_thickness.",
        )
    out = dimensions(od, wall, STEEL_DENSITY)
    out["dn"] = float(SIZES[v["outside_diameter_series"]])
    if od / wall < 4.0 or od / wall > 100.0:
        ctx.warn(
            "unusual_wall",
            f"D/S = {od / wall:.1f} is outside 4 to 100, where few standard pipes exist; check the wall thickness.",
        )
    ctx.warn(
        "nominal_wall",
        "The wall thickness is nominal and is not checked against the standard's table. The product standard "
        "(for example GB/T 8163, GB/T 6479) sets the under-tolerance, which pressure design must subtract.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Chinese steel pipe dimensions by outside diameter (GB/T 17395 series)",
        version="1.0.0",
        summary=(
            "Inside diameter, flow area, mass per metre and the usual DN of Chinese steel pipe from its outside "
            "diameter in the common series (10 to 610 mm, written as in φ219 x 6) and wall thickness."
        ),
        keywords=(
            "GB/T 17395",
            "GB/T 21835",
            "HG/T 20553",
            "国标钢管尺寸",
            "无缝钢管外径",
            "φ219×6",
            "钢管理论重量",
            "Chinese pipe sizes",
        ),
        inputs=(
            Param(
                "outside_diameter_series",
                'Outside diameter in millimetres as text, from the common series: "89", "219", "325" and so on.',
                kind="choice",
                choices=tuple(SIZES),
            ),
            Param(
                "wall_thickness",
                "Nominal wall thickness, the second number in φ219 x 6.",
                unit="mm",
                symbol="S",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("inside_diameter", "Inside diameter D − 2S with the nominal wall.", "mm", "d"),
            Output("mass_per_length", "Theoretical mass per unit length.", "kg/m", "W"),
            Output("dn", "Usual DN designation for this outside diameter.", "1", "DN"),
            Output("outside_diameter", "Outside diameter.", "mm", "D", intermediate=True),
            Output("wall_thickness", "Nominal wall thickness.", "mm", "S", intermediate=True),
            Output("flow_area", "Cross-sectional area of the bore.", "mm**2", "A", intermediate=True),
            Output("diameter_to_thickness_ratio", "D / S.", "1", intermediate=True),
        ),
        formulas=(
            "d = D − 2·S",
            "W = π·(D − S)·S·ρ",
        ),
        assumptions=(
            "Steel density 7850 kg/m³, which makes the mass formula W = 0.0246615·(D − S)·S in kg/m and mm.",
            "The outside diameters are the whole-millimetre values used on Chinese drawings; pipe made to the "
            "exact ISO diameters (88.9, 323.9) differs by up to 1.1 mm.",
        ),
        limitations=(
            "The outside diameter list was checked against a published excerpt of the 1998 edition only, and "
            "the wall thickness is not checked against the standard; confirm both against the pipe standard "
            "named in the project.",
            "Series 2 and 3 diameters (32, 38, 57, 108, 133, 159, 377, 426 mm), still common in older plants, "
            "are not in the list; use mechanical/P-105 for those.",
        ),
        sources=(GB_17395,),
        related=("mechanical/P-101", "mechanical/P-103", "mechanical/P-105", "mechanical/P-207"),
        formula=_formula,
    )
)
