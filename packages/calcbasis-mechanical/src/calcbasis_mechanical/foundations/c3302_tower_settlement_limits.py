"""mechanical/C-3302 — Settlement and tilt limits of a tower or mast (GB 50135)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50135, not_negative, positive

CALC_ID = "mechanical/C-3302"
SCOPE = "Follows GB 50135-2019, 7.2.4 to 7.2.6. The process or the maker of the equipment may ask for less movement."
# up to this height in m: settlement in mm, tilt
_TOWER = (
    (20.0, 400.0, 0.008),
    (50.0, 400.0, 0.006),
    (100.0, 400.0, 0.005),
    (150.0, 300.0, 0.004),
    (200.0, 300.0, 0.003),
    (250.0, 200.0, 0.002),
    (300.0, 200.0, 0.0015),
    (400.0, 150.0, 0.001),
)


def _formula(v, ctx):
    kind, height = v["structure"], v["height"]
    if kind == "tower":
        if height is None:
            raise CalcError("missing_input", f"{CALC_ID}: a tower also needs height.", hint="Give the total height.")
        row = next((x for x in _TOWER if height <= x[0] * (1.0 + 1e-12)), None)
        if row is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the code gives limits up to a height of 400 m.",
                hint="Agree the limits for this tower with its designer.",
            )
        sink, lean = row[1:]
    elif kind == "fractionating_tower":
        if v["vessel_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a fractionating tower also needs vessel_diameter.",
                hint="Give the inside diameter of the tower.",
            )
        sink, lean = 200.0, 0.004 if v["vessel_diameter"] <= 3.2 * (1.0 + 1e-12) else 0.0025
    else:
        sink, lean = (200.0, 0.004) if kind == "petrochemical_tower" else (100.0, 0.004)
    result = {"allowed_settlement": sink, "allowed_tilt": lean}
    uses = []

    def pair(*names: str) -> bool:
        given = [v[n] is not None for n in names]
        if any(given) and not all(given):
            raise CalcError(
                "missing_input", f"{CALC_ID}: {', '.join(names)} belong together.", hint="Give all of them or none."
            )
        return all(given)

    if v["settlement"] is not None:
        result["settlement_utilization"] = 100.0 * v["settlement"] / sink
        uses.append(("settlement", result["settlement_utilization"]))
    if pair("edge_settlement_1", "edge_settlement_2", "base_size"):
        tilt = abs(v["edge_settlement_1"] - v["edge_settlement_2"]) / (1000.0 * v["base_size"])
        result.update(tilt=tilt, tilt_utilization=100.0 * tilt / lean)
        uses.append(("tilt", result["tilt_utilization"]))
    if pair("settlement_difference", "footing_spacing"):
        share = 0.005 if v["frame"] == "free" else 0.003 if v["ground"] == "high_compressibility" else 0.002
        allowed = 1000.0 * share * v["footing_spacing"]
        result.update(allowed_difference=allowed, difference_utilization=100.0 * v["settlement_difference"] / allowed)
        uses.append(("settlement difference", result["difference_utilization"]))
    for name, use in uses:
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("limit_exceeded", f"The {name} is {use:.4g} % of the allowed value.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Settlement and tilt limits of a tower or mast (GB 50135)",
        version="1.0.0",
        summary="Allowed settlement, tilt and difference between footings for television and telecom towers, petrochemical towers and wind turbines to GB 50135-2019, with a check of given values.",
        keywords=(
            "tower settlement",
            "permissible tilt",
            "wind turbine foundation",
            "high-rising structure",
            "高耸结构",
            "地基变形允许值",
            "倾斜允许值",
            "沉降差",
            "风力发电塔",
            "石油化工塔",
            "GB 50135",
        ),
        inputs=(
            Param(
                "structure",
                "Kind of structure. tower: television, telecom and similar towers.",
                kind="choice",
                choices=("tower", "petrochemical_tower", "fractionating_tower", "wind_turbine"),
            ),
            positive("height", "Total height, for a tower.", "m", "H", False),
            positive("vessel_diameter", "Inside diameter, for a fractionating tower.", "m", "d_0", False),
            not_negative("settlement", "Settlement of the foundation, to check it.", "mm", "s", False),
            not_negative("edge_settlement_1", "Final settlement at one edge of the base.", "mm", "s_1", False),
            not_negative("edge_settlement_2", "Final settlement at the opposite edge.", "mm", "s_2", False),
            positive(
                "base_size",
                "Side of the base along the tilt, its diameter, or the spacing of separate footings.",
                "m",
                "b",
                False,
            ),
            not_negative(
                "settlement_difference", "Difference in settlement between neighbouring footings.", "mm", "Δs", False
            ),
            positive("footing_spacing", "Distance between the centres of these footings.", "m", "l", False),
            Param(
                "frame",
                "rigid: uneven settlement causes stresses in the structure. free: it does not.",
                kind="choice",
                choices=("rigid", "free"),
                default="rigid",
                default_reason="the stricter limit",
            ),
            Param(
                "ground",
                "Soil below the base; high_compressibility from a_1-2 of 0.5 /MPa on.",
                kind="choice",
                choices=("low_or_medium_compressibility", "high_compressibility"),
                default="low_or_medium_compressibility",
                default_reason="the stricter limit",
            ),
        ),
        outputs=(
            Output("allowed_settlement", "Largest settlement.", "mm", "s_a"),
            Output("allowed_tilt", "Largest tilt, as a slope.", "1", "θ_a"),
            Output("settlement_utilization", "Settlement over its limit.", "percent", "η_s"),
            Output("tilt", "Tilt from the two edge settlements.", "1", "tan θ"),
            Output("tilt_utilization", "Tilt over its limit.", "percent", "η_θ"),
            Output("allowed_difference", "Largest difference between neighbouring footings.", "mm", "Δs_a"),
            Output("difference_utilization", "Difference over its limit.", "percent", "η_d"),
        ),
        formulas=(
            "tan θ = |s_1 − s_2|/b",
            "tower: s_a from 400 mm to 150 mm and θ_a from 0.008 to 0.001 by the height H",
            "petrochemical: s_a = 200 mm, θ_a = 0.004, fractionating with d_0 > 3.2 m 0.0025",
            "wind turbine: s_a = 100 mm, θ_a = 0.004",
            "Δs_a = 0.002·l, high compressibility 0.003·l, free frame 0.005·l",
            "η_s = s/s_a, η_θ = tan θ/θ_a, η_d = Δs/Δs_a",
        ),
        assumptions=("Settlements are final values, computed as GB 50007 asks for.",),
        limitations=(
            SCOPE,
            "Chimneys have their own limits in GB 50007.",
            "Towers below 100 m on even ground need no tilt check when the settlement is in its limit and no loads lie beside them (7.2.4).",
        ),
        sources=(
            gb50135(
                "7.2.4 to 7.2.6, expression (7.2.4), Tables 7.2.5 and 7.2.6",
                "Limits of settlement, tilt and settlement difference.",
            ),
        ),
        related=(
            "mechanical/C-3305",
            "mechanical/C-3001",
            "mechanical/C-3003",
        ),
        formula=_formula,
    )
)
