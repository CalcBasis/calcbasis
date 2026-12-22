"""mechanical/V-3001 — design length of a cylinder for external pressure between lines of support."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-3001"

UG28B = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII, Division 1, UG-28(b): design length L of a "
    "cylinder under external pressure (the same convention in GB/T 150.3 and EN 13445-3)",
    license_status="method_cited",
    note="The unsupported length runs between lines of support: a stiffening ring, a jacket closure, a "
    "cone-to-cylinder junction that qualifies as a line of support, or a head. A formed head does not support "
    "the shell at its tangent line but one third of its depth further on, so each head adds a third of its "
    "depth to the length. The code texts were not read; on 2026-12-22 the list of lines of support and the "
    "third of the head depth were found in a fabricator's newsletter that restates UG-28 (Boardman, first "
    "quarter 2025). Whether a cone junction or a ring qualifies as a line of support is a separate code check.",
)

ENDS = ("head", "line_of_support")


def _end(v, n: int) -> float:
    kind, depth = v[f"end_{n}"], v[f"head_depth_{n}"]
    if kind == "head":
        if depth is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: head_depth_{n} is needed when end {n} is a head.",
                hint="Depth of the head from its tangent line; a quarter of the diameter for a 2:1 ellipsoidal head.",
            )
        return depth / 3.0
    return 0.0


def _formula(v, ctx):
    add_1, add_2 = _end(v, 1), _end(v, 2)
    length = v["straight_length"] + add_1 + add_2
    out = {"design_length": length, "head_allowance": add_1 + add_2}
    d_o, t = v["outside_diameter"], v["thickness"]
    if d_o is not None and t is not None and 2.0 * t >= d_o:
        raise CalcError(
            "invalid_value",
            f"The thickness ({t:g} mm) is not less than half the outside diameter ({d_o:g} mm): no such cylinder "
            "exists. No result is returned.",
            hint="Check the units of the diameter and the thickness.",
        )
    if d_o is not None:
        out["length_diameter_ratio"] = length / d_o
        if length / d_o > 50.0:
            ctx.warn("chart_limit", "L/D_o is above 50; the code charts are entered at 50.")
        elif length / d_o < 0.05:
            ctx.warn("chart_limit", "L/D_o is below 0.05; the code charts are entered at 0.05.")
        if t is not None:
            out["diameter_thickness_ratio"] = d_o / t
            if d_o / t < 10.0:
                ctx.warn(
                    "thick_cylinder",
                    f"D_o/t = {d_o / t:.1f} is below 10: the code uses a different procedure for such thick cylinders.",
                )
    elif t is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the thickness is only used together with the outside diameter.",
            hint="Give outside_diameter as well.",
        )
    return out


def _length(name: str, text: str, symbol: str, required: bool = True, zero: bool = False) -> Param:
    return Param(name, text, unit="mm", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=not zero)


register(
    Calculation(
        id=CALC_ID,
        name="Design length for external pressure",
        version="1.1.0",
        summary=(
            "Unsupported length L of a cylinder for the external pressure charts: the straight length between "
            "two lines of support plus one third of the depth of each head at its ends, with L/D_o and D_o/t "
            "for entering the charts."
        ),
        keywords=(
            "external pressure",
            "design length",
            "unsupported length",
            "line of support",
            "stiffening ring spacing",
            "外压计算长度",
            "外压圆筒",
            "加强圈间距",
            "封头深度三分之一",
        ),
        inputs=(
            _length(
                "straight_length",
                "Length of cylinder between the two ends considered: tangent line to tangent line, tangent "
                "line to the centre of a ring, or ring centre to ring centre.",
                "L_s",
            ),
            Param("end_1", "What ends the span at the first end.", kind="choice", choices=ENDS),
            Param("end_2", "What ends the span at the second end.", kind="choice", choices=ENDS),
            _length(
                "head_depth_1", "Depth of the head at end 1 from its tangent line (if a head).", "h_1", False, True
            ),
            _length(
                "head_depth_2", "Depth of the head at end 2 from its tangent line (if a head).", "h_2", False, True
            ),
            _length("outside_diameter", "Outside diameter of the cylinder (optional).", "D_o", False),
            _length("thickness", "Cylinder thickness less corrosion (optional).", "t", False),
        ),
        outputs=(
            Output("design_length", "Unsupported length for the external pressure calculation.", "mm", "L"),
            Output("length_diameter_ratio", "L/D_o for the chart.", "1", "L/D_o"),
            Output("diameter_thickness_ratio", "D_o/t for the chart.", "1", "D_o/t"),
            Output("head_allowance", "Length added for the heads.", "mm", "ΔL", intermediate=True),
        ),
        formulas=(
            "L = L_s + h_1/3 + h_2/3 (a third of the depth of each head; nothing at a ring or other line of support)",
        ),
        assumptions=(
            "Rings, jacket closures and cone junctions used as ends qualify as lines of support under the code.",
        ),
        limitations=(
            "With several rings the governing span is the longest one: run each span.",
            "Conical sections have their own equivalent length rules, not included.",
        ),
        sources=(UG28B,),
        related=("mechanical/V-3013", "mechanical/V-3201", "mechanical/V-3014", "mechanical/V-1011"),
        formula=_formula,
    )
)
