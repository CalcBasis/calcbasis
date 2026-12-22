"""mechanical/L-1214 — garages and vehicle traffic areas, GB 55001 Table 4.2.3 and EN 1991-1-1 Table 6.8."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_live_sources import en1991_1_1, gb55001

CALC_ID = "mechanical/L-1214"
EN = {"F": (2.5, 20.0, 0.10), "G": (5.0, 90.0, 0.20)}  # qk, Qk (axle), contact side m
GB_PSI = {"car": (0.7, 0.7, 0.6), "fire_truck": (0.7, 0.5, 0.0)}


def gb_value(vehicle: str, floor: str, span: float | None) -> float:
    if floor == "one_way":
        return 4.0 if vehicle == "car" else 35.0
    if floor == "two_way_large":
        return 2.5 if vehicle == "car" else 20.0
    return 5.5 - 0.5 * span if vehicle == "car" else 50.0 - 5.0 * span


def _formula(v, ctx):
    if v["standard"] == "EN":
        cat = v["en_category"]
        if cat is None:
            raise CalcError("missing_input", f"{CALC_ID}: EN 1991-1-1 needs category F or G.",
                            hint="F: vehicles up to 30 kN; G: 30 to 160 kN on two axles.")  # fmt: skip
        q, axle, side = EN[cat]
        ctx.warn("axle", f"Axle load Qk on two {side * 1000:.0f} mm squares 1.80 m apart, in the worst position.")
        return {"distributed_load": q, "axle_load": axle, "wheel_load": axle / 2, "contact_side": side}
    vehicle, floor, span = v["gb_vehicle"], v["gb_floor"], v["short_span"]
    if vehicle is None or floor is None:
        raise CalcError("missing_input", f"{CALC_ID}: GB 55001 needs the vehicle and the floor system.",
                        hint="gb_vehicle car or fire_truck; gb_floor one_way, two_way (3 m ≤ L < 6 m) or "
                        "two_way_large (L ≥ 6 m or flat slab ≥ 6 m × 6 m).")  # fmt: skip
    if floor == "one_way" and span is not None and span < 2.0:
        raise CalcError("out_of_scope", f"{CALC_ID}: Table 4.2.3 one-way floors start at a 2 m span.",
                        hint="Shorter spans need the equivalent of the wheel loads (4.2.3).")  # fmt: skip
    if floor == "two_way":
        if span is None:
            raise CalcError("missing_input", f"{CALC_ID}: two-way slabs of 3 m to 6 m need the short span.",
                            hint="short_span is the shorter slab span L.")  # fmt: skip
        if not 3.0 <= span < 6.0:
            raise CalcError("out_of_scope", f"{CALC_ID}: the two_way row covers 3 m ≤ L < 6 m.",
                            hint="Use two_way_large for L ≥ 6 m; below 3 m convert the wheel loads.")  # fmt: skip
    pc, pf, pq = GB_PSI[vehicle]
    if vehicle == "fire_truck":
        ctx.warn("fire_truck", "A reduction of fire-truck loads for soil cover needs reliable data (4.2.6); "
                 "beam and column reductions are in L-1207 (4.2.4, 4.2.5).")  # fmt: skip
    return {"distributed_load": gb_value(vehicle, floor, span), "combination_factor": pc, "frequent_factor": pf,
            "quasi_permanent_factor": pq}  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Car park and vehicle traffic area loads (GB 55001, EN 1991-1-1)",
        version="1.0.0",
        summary=(
            "Floor loads for car parks and vehicle lanes: GB 55001-2021 Table 4.2.3 for cars (≤ 9 seats) and "
            "fire trucks (≤ 300 kN) on one-way, two-way and flat-slab floors with ψ factors, and EN 1991-1-1 "
            "Table 6.8 for categories F (qk 2.5 kN/m², axle 20 kN) and G (5.0 kN/m², axle 90 kN)."
        ),
        keywords=(
            "GB 55001",
            "EN 1991-1-1",
            "car park",
            "fire truck",
            "车库活荷载",
            "消防车荷载",
            "汽车通道",
            "停车库",
            "活荷载",
        ),  # fmt: skip
        inputs=(
            Param("standard", "GB or EN.", kind="choice", choices=("GB", "EN")),
            Param(
                "gb_vehicle", "car or fire_truck (GB).", kind="choice", choices=("car", "fire_truck"), required=False
            ),  # fmt: skip
            Param(
                "gb_floor",
                "one_way (L ≥ 2 m), two_way (3 m ≤ L < 6 m) or two_way_large (L ≥ 6 m, flat slab ≥ 6 m × 6 m) (GB).",
                kind="choice",
                choices=("one_way", "two_way", "two_way_large"),
                required=False,
            ),  # fmt: skip
            Param(
                "short_span",
                "Slab span (shorter span for two-way slabs).",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
            Param(
                "en_category",
                "F (≤ 30 kN vehicles) or G (30 to 160 kN) (EN).",
                kind="choice",
                choices=("F", "G"),
                required=False,
            ),  # fmt: skip
        ),
        outputs=(
            Output("distributed_load", "Characteristic uniform load.", "kN/m^2", "q_k"),
            Output("axle_load", "Characteristic axle load (EN).", "kN", "Q_k"),
            Output("wheel_load", "Load on each square (EN).", "kN", "Q_k/2"),
            Output("contact_side", "Side of each loaded square (EN).", "m", "a"),
            Output("combination_factor", "Combination value factor (GB).", "1", "ψ_c"),
            Output("frequent_factor", "Frequent value factor (GB).", "1", "ψ_f"),
            Output("quasi_permanent_factor", "Quasi-permanent value factor (GB).", "1", "ψ_q"),
        ),
        formulas=(
            "GB: car 4.0, 5.5 − 0.5L, 2.5; fire truck 35.0, 50.0 − 5.0L, 20.0 kN/m²",
            "EN: F q_k 2.5, Q_k 20 kN on 100 mm squares; G q_k 5.0, Q_k 90 kN on 200 mm squares; 1.80 m apart",
        ),
        assumptions=("EN values are the recommended ones; check the National Annex.",),
        limitations=("Wheel-load conversion for other slabs (GB 4.2.3 equivalence) is not done here.",),
        sources=(
            gb55001(
                "4.2.3, Table 4.2.3; 4.2.6",
                "One-way floors (L ≥ 2 m): cars 4.0, fire trucks 35.0; two-way 3 m ≤ L < 6 m: 5.5 − 0.5L and "
                "50.0 − 5.0L; two-way L ≥ 6 m and flat slabs ≥ 6 m × 6 m: 2.5 and 20.0 kN/m²; ψc 0.7, ψf "
                "0.7/0.5, ψq 0.6/0.0 for cars/fire trucks; soil-cover reduction from reliable data.",
            ),  # fmt: skip
            en1991_1_1(
                "6.3.3, Tables 6.7, 6.8, Figure 6.2",
                "F: qk 2.5 (1.5 to 2.5), Qk 20 (10 to 20) kN; G: qk 5.0, Qk 90 (40 to 90) kN; axle on two "
                "squares of 100 mm (F) or 200 mm (G) side, 1.80 m apart. Read from a public PDF copy.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-1207", "mechanical/L-1202"),
        formula=_formula,
    )
)
