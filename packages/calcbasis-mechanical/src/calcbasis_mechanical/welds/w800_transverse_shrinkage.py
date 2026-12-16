"""mechanical/W-800 — transverse shrinkage of a butt weld (empirical estimate)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/W-800"

SHRINKAGE = Source(
    title="Empirical estimate of transverse shrinkage of butt welds in steel from the weld cross-section, plate "
    "thickness and root opening (after Spraragen and Ettinger), as given in O. W. Blodgett, Design of Welded "
    "Structures, section on shrinkage and distortion",
    license_status="method_cited",
    note="Restated in our own words. The relation is dimensionally consistent, so it holds in any consistent "
    "length unit. Cross-checked against the general shrinkage allowances published by TWI "
    "(1.5 to 3 mm per 60° V butt weld).",
)


def _formula(v, ctx):
    area, t, gap = v["weld_area"], v["plate_thickness"], v["root_opening"]
    shrink = 0.2 * area / t + 0.05 * gap
    out = {"transverse_shrinkage": shrink, "area_term": 0.2 * area / t, "gap_term": 0.05 * gap}
    count = v["weld_count"]
    if count != round(count):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: weld_count is not a whole number. No result is returned.",
            hint="Give the number of parallel butt welds across the length considered.",
            details={"violations": ["weld_count is not a whole number"]},
        )
    out["total_shrinkage"] = shrink * count
    if shrink > 10.0:
        ctx.warn(
            "shrinkage_implausibly_large",
            f"A shrinkage of {shrink:.1f} mm for one weld is far beyond the few millimetres the relation was "
            "derived for. Check weld_area, plate_thickness and root_opening.",
        )
    if area / t > 3.0 * t:
        ctx.warn(
            "unusually_large_weld",
            "The weld area is large for the plate thickness. The empirical relation was derived for ordinary "
            "V and double-V preparations; treat the result as rough.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Transverse shrinkage of a butt weld (empirical)",
        version="1.1.0",
        summary=(
            "Estimate of how much a butt-welded steel plate shortens across the weld when it cools: two tenths "
            "of the weld cross-section divided by the plate thickness, plus one twentieth of the root opening. "
            "Use it to add a shrinkage allowance to the cut length of parts that are butt welded, or to sum the "
            "shrinkage of several parallel welds. The weld area comes from mechanical/W-101 or W-15."
        ),
        keywords=(
            "weld shrinkage",
            "transverse shrinkage",
            "butt weld distortion",
            "shrinkage allowance",
            "welding distortion",
            "焊接收缩",
            "横向收缩",
            "焊接变形",
            "收缩余量",
        ),
        inputs=(
            Param(
                "weld_area",
                "Cross-section area of the weld metal A_w, cap included (from mechanical/W-101 or W-15).",
                unit="mm**2",
                symbol="A_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0e5,
            ),
            Param(
                "plate_thickness",
                "Plate thickness t.",
                unit="mm",
                symbol="t",
                hard_min=1.0,
                hard_max=300.0,
            ),
            Param(
                "root_opening",
                "Root opening (root gap) d.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_max=50.0,
            ),
            Param(
                "weld_count",
                "Number of parallel butt welds across the length considered, to sum their shrinkage.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="One weld unless given.",
                hard_min=1.0,
                hard_max=1000.0,
            ),
        ),
        outputs=(
            Output("transverse_shrinkage", "Shrinkage across one weld.", "mm", "S_t"),
            Output("total_shrinkage", "n · S_t.", "mm", "S_total"),
            Output("area_term", "0.2 · A_w / t.", "mm", intermediate=True),
            Output("gap_term", "0.05 · d.", "mm", intermediate=True),
        ),
        formulas=(
            "S_t = 0.2 · A_w / t + 0.05 · d",
            "S_total = n · S_t",
        ),
        assumptions=(
            "Carbon or low-alloy steel plates, free to move across the weld (not restrained).",
            "Arc welding with ordinary heat input and full-penetration butt welds.",
        ),
        limitations=(
            "Empirical: expect scatter of the order of ±30 % or more; restraint reduces the shrinkage and "
            "builds up residual stress instead.",
            "Transverse shrinkage only: longitudinal shrinkage and angular distortion are other calculations.",
            "Not for fillet welds, aluminium or stainless steel without correction.",
        ),
        sources=(SHRINKAGE,),
        related=("mechanical/W-101", "mechanical/W-15", "mechanical/W-14"),
        formula=_formula,
    )
)
