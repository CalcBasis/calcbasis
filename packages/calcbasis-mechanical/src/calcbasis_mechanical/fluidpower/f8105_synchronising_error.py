"""mechanical/F-8105 — cylinders that should move together."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-8105"

SYNCHRO = Source(
    title="CalcBasis derivation: way of two cylinders with unequal flow",
    license_status="own_derivation",
    note="Worst case: all differences act in the same direction.",
)


def _formula(v, ctx):
    area = math.pi * (v["bore_diameter"] ** 2 - v["rod_diameter"] ** 2) / 400.0  # cm²
    if area <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the rod must be thinner than the bore. No result is returned.",
            hint="Give the rod diameter only when the oil acts on the rod side.",
        )
    stroke, flow, share = v["stroke"], v["cylinder_flow"], v["flow_error"]
    time = area * stroke / 10000.0 * 60.0 / (flow * (1.0 + share))  # s, until the faster one arrives
    divider = stroke * 2.0 * share / (1.0 + share)
    leak = v["leakage_difference"] / 60.0 * time * 10000.0 / area
    out = {"flow_way_error": divider, "leakage_way_error": leak, "stroke_time": time}
    springy = 0.0
    if v["pressure_difference"] is not None:
        if v["bulk_modulus"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: pressure_difference needs bulk_modulus.",
                hint="Bulk modulus of the oil with some air, see mechanical/F-1204.",
            )
        trapped = area * stroke / 10000.0 + v["line_volume"]  # L
        springy = trapped * v["pressure_difference"] / (10.0 * v["bulk_modulus"]) * 10000.0 / area
        out["compression_way_error"] = springy
    total = divider + leak + springy
    out["total_error"] = total
    out["error_share"] = total / stroke
    if v["cylinder_spacing"] is not None:
        out["tilt_angle"] = math.degrees(math.atan(total / v["cylinder_spacing"]))
    if v["allowed_error"] is not None:
        out["error_ratio"] = total / v["allowed_error"]
        if total > v["allowed_error"]:
            ctx.warn("error_too_large", "The cylinders drift further apart than allowed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Synchronising error of two hydraulic cylinders",
        version="1.0.0",
        summary=(
            "How far two cylinders drift apart over their stroke, from the accuracy of the flow divider or "
            "valves, different leakage and unequal loads that compress the oil, with the tilt of the part they "
            "carry."
        ),
        keywords=(
            "synchronising cylinders",
            "flow divider accuracy",
            "cylinders out of step",
            "synchronous lifting",
            "flow divider error",
            "同步回路",
            "同步误差",
            "分流集流阀同步精度",
            "两缸不同步",
            "同步马达误差",
        ),
        inputs=(
            positive("bore_diameter", "Bore of the cylinders.", "mm", "D"),
            Param(
                "rod_diameter",
                "Rod diameter, when the oil acts on the rod side.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="oil acts on the piston side",
                hard_min=0.0,
            ),
            positive("stroke", "Stroke.", "mm", "s"),
            positive("cylinder_flow", "Flow each cylinder should get.", "L/min", "Q"),
            Param(
                "flow_error",
                "Error of each half of the flow, up or down, from the data sheet of the divider: 0.03 for ±3 %.",
                symbol="ε",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "leakage_difference",
                "Difference of the leakage of the two cylinders.",
                unit="L/min",
                symbol="ΔQ_L",
                required=False,
                default=0.0,
                default_reason="equal leakage",
                hard_min=0.0,
            ),
            Param(
                "pressure_difference",
                "Difference of the pressures in the two cylinders.",
                unit="bar",
                symbol="Δp",
                required=False,
                hard_min=0.0,
            ),
            positive(
                "bulk_modulus",
                "Bulk modulus of the oil, needed with the pressure difference.",
                "MPa",
                "K",
                required=False,
            ),
            Param(
                "line_volume",
                "Oil volume of the line to one cylinder.",
                unit="L",
                symbol="V_L",
                required=False,
                default=0.0,
                default_reason="short lines",
                hard_min=0.0,
            ),
            positive("cylinder_spacing", "Distance of the cylinders, to get the tilt.", "mm", "b", required=False),
            positive("allowed_error", "Error allowed at the end of the stroke.", "mm", "Δs_all", required=False),
        ),
        outputs=(
            Output("total_error", "Largest distance between the two at the end of the stroke.", "mm", "Δs"),
            Output("error_share", "That distance over the stroke.", "1", "x_s"),
            Output("flow_way_error", "Part from the unequal flow.", "mm", "Δs_1"),
            Output("leakage_way_error", "Part from the unequal leakage.", "mm", "Δs_2"),
            Output("compression_way_error", "Part from the compression of the oil.", "mm", "Δs_3"),
            Output("tilt_angle", "Tilt of the part between the cylinders.", "deg", "γ"),
            Output("error_ratio", "Error over the allowed one.", "1", "f_s"),
            Output("stroke_time", "Time until the faster cylinder arrives.", "s", "t", intermediate=True),
        ),
        formulas=(
            "A = π/4·(D² − d²), t = A·s/[Q·(1 + ε)]",
            "Δs_1 = 2·ε·s/(1 + ε)",
            "Δs_2 = ΔQ_L·t/A",
            "Δs_3 = (A·s + V_L)·Δp/(K·A)",
            "Δs = Δs_1 + Δs_2 + Δs_3, x_s = Δs/s",
            "γ = arctan(Δs/b), f_s = Δs/Δs_all",
        ),
        assumptions=(
            ("One cylinder gets too much and the other too little by the same share, during the whole stroke."),
            ("All parts add up in the same direction: the worst case."),
        ),
        limitations=(
            ("The error grows with every stroke unless the cylinders reach a fixed stop or a make-up valve each time."),
            ("A stiff guide forces the cylinders together and takes the difference as a load; check the guide."),
        ),
        sources=(SYNCHRO,),
        related=(
            "mechanical/F-3015",
            "mechanical/F-2210",
            "mechanical/F-3003",
            "mechanical/F-8102",
        ),
        formula=_formula,
    )
)
