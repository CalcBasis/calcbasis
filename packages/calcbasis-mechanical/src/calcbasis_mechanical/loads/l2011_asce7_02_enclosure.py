"""mechanical/L-2011 — enclosure classification, ASCE 7-02 6.2 and 6.5.9."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-2011"

LEAST_OPENING = 0.37  # m², 4 ft²


def _formula(v, ctx):
    warn_edition(ctx)
    walls = [(r["area"], r["openings"]) for r in v["walls"]]
    if any(o > a for a, o in walls) or v["roof_openings"] > v["roof_area"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: openings are larger than the wall or roof.",
            hint="Openings are part of the gross area.",
        )
    gross = sum(a for a, _ in walls) + v["roof_area"]
    total = sum(o for _, o in walls) + v["roof_openings"]
    is_open = all(o >= 0.8 * a for a, o in walls)
    governing = 0
    for i, (area, opening) in enumerate(walls, 1):
        rest, rest_gross = total - opening, gross - area
        if opening > 1.1 * rest and opening > min(LEAST_OPENING, 0.01 * area) and rest <= 0.2 * rest_gross:
            governing = governing or i
    if is_open:
        code, gcpi = 0.0, 0.0
        ctx.warn("open", "Open building: every wall is at least 80 % open.")
    elif governing:
        code, gcpi = 1.0, 0.55
        ctx.warn(
            "partially_enclosed",
            f"Partially enclosed building: wall {governing} as the windward wall meets both conditions.",
        )
    else:
        code, gcpi = 2.0, 0.18
        ctx.warn("enclosed", "Enclosed building.")
    out = {"class_index": code, "internal_coefficient": gcpi, "total_openings": total}
    if governing and not is_open:
        out["governing_wall"] = float(governing)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Enclosure classification: open, partially enclosed or enclosed (ASCE 7-02)",
        version="1.0.0",
        summary="Classifies a building as open, partially enclosed or enclosed to ASCE 7-02 from the openings in each wall and the roof, checking every wall as the windward wall.",
        keywords=(
            "ASCE 7-02",
            "enclosure classification",
            "partially enclosed building",
            "open building 80 percent",
            "wall openings",
            "internal pressure",
            "美标风荷载",
            "围护分类",
            "部分封闭",
            "开敞建筑",
        ),
        inputs=(
            Param(
                "walls",
                "Walls one by one, with gross area and area of openings.",
                kind="table",
                fields=(
                    Param(
                        "area",
                        "Gross area of the wall.",
                        unit="m^2",
                        symbol="A_g",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("openings", "Area of openings in the wall.", unit="m^2", symbol="A_o", hard_min=0.0),
                ),
                min_rows=2,
                max_rows=20,
            ),
            Param("roof_area", "Gross area of the roof.", unit="m^2", symbol="A_r", hard_min=0.0),
            Param(
                "roof_openings",
                "Area of openings in the roof.",
                unit="m^2",
                symbol="A_ro",
                default=0.0,
                default_reason="No openings in the roof.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("class_index", "Class: 0 = open, 1 = partially enclosed, 2 = enclosed.", "1", "class"),
            Output("internal_coefficient", "Internal pressure coefficient, to use with both signs.", "1", "GC_pi"),
            Output("total_openings", "Area of all openings.", "m^2", "A_og"),
            Output("governing_wall", "First wall that makes the building partially enclosed.", "1", "i_w"),
        ),
        formulas=(
            "open: A_o ≥ 0.8 A_g for every wall",
            "partially enclosed: A_o > 1.10 A_oi, A_o > min(0.37 m², 0.01 A_g) and A_oi/A_gi ≤ 0.20",
            "A_oi, A_gi: openings and gross area of the envelope without the windward wall",
            "GC_pi = 0, ±0.55, ±0.18 for open, partially enclosed, enclosed",
        ),
        assumptions=(
            "Each wall can be the one that receives positive external pressure.",
            "A building that meets both the open and the partially enclosed definition is open; one that meets neither is enclosed.",
        ),
        limitations=(
            "In wind-borne debris regions, unprotected glazing that receives positive pressure counts as an opening (6.5.9.3).",
            "Count openings that are open during the design wind: doors, louvers, gaps.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.2 (building, enclosed; open; partially enclosed), 6.5.9, Figure 6-5",
                "Definitions of the enclosure classes and the internal pressure coefficients.",
            ),
        ),
        related=(
            "mechanical/L-2012",
            "mechanical/L-2007",
        ),
        formula=_formula,
    )
)
