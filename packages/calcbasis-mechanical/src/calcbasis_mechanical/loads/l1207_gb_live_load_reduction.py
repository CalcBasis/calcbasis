"""mechanical/L-1207 — floor live load reduction factors, GB 55001-2021 4.2.4 and 4.2.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_live_sources import gb55001

CALC_ID = "mechanical/L-1207"
STOREY_FACTOR = ((1, 1.0), (3, 0.85), (5, 0.70), (8, 0.65), (20, 0.60))  # (up to n storeys, factor); >20: 0.55
OCCUPANCY = ("residential", "other_civil", "parking")
PARKING_BEAM = {"one_way_secondary": 0.8, "one_way_main": 0.6, "two_way": 0.8}
PARKING_COLUMN = {"one_way_secondary": 0.5, "one_way_main": 0.5, "two_way": 0.8}


def storey_factor(n: int) -> float:
    for top, f in STOREY_FACTOR:
        if n <= top:
            return f
    return 0.55


def beam_factor(occupancy: str, area: float) -> float:
    if occupancy == "residential":
        return 0.9 if area > 25.0 else 1.0
    return 0.9 if area > 50.0 else 1.0


def _formula(v, ctx):
    occ, member, area = v["occupancy"], v["member"], v["tributary_area"]
    if occ == "parking":
        floor = v["parking_floor"]
        if floor is None:
            raise CalcError("missing_input", f"{CALC_ID}: car parks need the floor system.",
                            hint="parking_floor: one_way_secondary, one_way_main or two_way (two_way also "
                            "covers flat slabs for columns).")  # fmt: skip
        factor = (PARKING_BEAM if member == "beam" else PARKING_COLUMN)[floor]
        if member != "beam":
            ctx.warn("fire_truck", "Whether fire-truck load is included for walls, columns and foundations is "
                     "decided case by case (4.2.5 item 4); the factor here is for cars.")  # fmt: skip
    elif member == "beam":
        if area is None:
            raise CalcError("missing_input", f"{CALC_ID}: the beam factor needs its tributary area.",
                            hint="Tributary area of the beam: half the beam spacing on each side.")  # fmt: skip
        factor = beam_factor(occ, area)
    elif occ == "residential":
        n = v["storeys_above"]
        if n is None:
            raise CalcError("missing_input", f"{CALC_ID}: residential columns use the number of storeys above.",
                            hint="storeys_above counts the floors above the section designed.")  # fmt: skip
        n = int(n)
        if n == 1:
            if area is None:
                raise CalcError("missing_input", f"{CALC_ID}: a single storey uses the beam tributary area.",
                                hint="Give tributary_area of the floor beams.")  # fmt: skip
            factor = 0.9 if area > 25.0 else 1.0
        else:
            factor = storey_factor(n)
    else:
        if area is None:
            raise CalcError("missing_input", f"{CALC_ID}: items 1(2) to 7 use the beam factor for columns too.",
                            hint="Give tributary_area of the floor beams.")  # fmt: skip
        factor = beam_factor(occ, area)
    out = {"reduction_factor": factor}
    if v["live_load"] is not None:
        out["reduced_live_load"] = factor * v["live_load"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Floor live load reduction factor (GB 55001)",
        version="1.0.0",
        summary=(
            "Reduction of the floor live load for beams (0.9 above 25 m² for homes or 50 m² for other civil "
            "uses; 0.8 and 0.6 in car parks) and for walls, columns and foundations (by storeys above: 0.85 to "
            "0.55) by GB 55001-2021 4.2.4 and 4.2.5."
        ),
        keywords=(
            "GB 55001",
            "live load reduction",
            "tributary area",
            "楼面活荷载折减",
            "折减系数",
            "从属面积",
            "按楼层折减",
            "活荷载",
        ),  # fmt: skip
        inputs=(
            Param(
                "occupancy",
                "residential (item 1(1): homes, dormitories, hotels, offices, hospital wards, "
                "nurseries), other_civil (items 1(2) to 7) or parking (Table 4.2.3).",
                kind="choice",
                choices=OCCUPANCY,
            ),  # fmt: skip
            Param(
                "member", "beam, or column (walls, columns and foundations).", kind="choice", choices=("beam", "column")
            ),  # fmt: skip
            Param(
                "tributary_area",
                "Tributary area of the floor beam.",
                unit="m^2",
                symbol="A",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "storeys_above",
                "Storeys above the wall, column or foundation section.",
                unit="1",
                whole=True,
                required=False,
                hard_min=1.0,
            ),  # fmt: skip
            Param(
                "parking_floor",
                "Car-park floor: one_way_secondary (and ribs), one_way_main or two_way (flat slab for columns).",
                kind="choice",
                choices=tuple(PARKING_BEAM),
                required=False,
            ),  # fmt: skip
            Param(
                "live_load",
                "Floor live load characteristic value.",
                unit="kN/m^2",
                symbol="q_k",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("reduction_factor", "Least reduction factor.", "1", "ψ_red"),
            Output("reduced_live_load", "Reduced live load.", "kN/m^2", "ψ_red q_k"),
        ),
        formulas=(
            "beam: 0.9 if A > 25 m² (homes) or A > 50 m² (other civil), else 1.0; car parks 0.8, 0.6, 0.8",
            "columns: 1.0, 0.85, 0.70, 0.65, 0.60, 0.55 for 1, 2–3, 4–5, 6–8, 9–20, >20 storeys (homes)",
        ),
        assumptions=(
            "Items 8 to 12 of Table 4.2.2 take the factor of the building they belong to: choose that occupancy.",
            "For one storey of homes the column factor follows the beam tributary area (0.9 above 25 m²).",
        ),
        limitations=("Fire-truck loads and their reduction for soil cover (4.2.6) are not covered.",),
        sources=(
            gb55001(
                "4.2.4 and 4.2.5, Table 4.2.5",
                "Beams: item 1(1) no reduction up to 25 m², 0.9 above; items 1(2)–7 up to 50 m², 0.9 above; "
                "items 8–12 as their building; car parks 0.8 secondary beams and ribs of one-way floors, 0.6 "
                "main beams of one-way floors, 0.8 beams of two-way floors. Walls, columns, foundations: item "
                "1(1) single storey 0.9 above 25 m², otherwise Table 4.2.5: 2–3 storeys 0.85, 4–5 0.70, 6–8 "
                "0.65, 9–20 0.60, >20 0.55; items 1(2)–7 as their beams; cars 0.5 one-way, 0.8 two-way and "
                "flat slabs.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-1003",),
        formula=_formula,
    )
)
