"""mechanical/R-3001 — One-way or two-way slab and its least thickness (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    SCOPE,
    gb50010,
    gb55008,
)

CALC_ID = "mechanical/R-3001"
TABLE = {"floor": 80.0, "roof": 100.0, "flat_with_heads": 150.0, "flat": 150.0, "hollow": 200.0}


def _formula(v, ctx):
    short, kind = v["span"], v["kind"]
    result = {}
    if kind == "cantilever":
        if v["long_side"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a cantilever slab has no long_side.",
                hint="span is the length of the cantilever.",
            )
        if short > 1.0 + 1e-12:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the table ends at a cantilever of 1 m.",
                hint="Longer ones should be carried by cantilever beams.",
            )
        table = 80.0 if short <= 0.5 else 100.0
        needed = table
    else:
        table = TABLE[kind]
        if kind.startswith("flat"):
            most = 35.0 if kind == "flat_with_heads" else 30.0
            result["way"] = 2.0
            if v["long_side"] is not None:
                short = max(short, v["long_side"])
        else:
            two = False
            if v["long_side"] is not None:
                if v["long_side"] < short:
                    raise CalcError(
                        "invalid_value", f"{CALC_ID}: long_side must not be below span.", hint="span is the short side."
                    )
                ratio = v["long_side"] / short
                result["side_ratio"] = ratio
                two = ratio < 3.0
                if 2.0 < ratio < 3.0:
                    ctx.warn(
                        "between",
                        "Between 2 and 3 the slab should be designed two ways, but most of the load goes the short way. The thickness here is that of a one-way slab.",
                    )
                most = 40.0 if ratio <= 2.0 else 30.0
            else:
                most = 30.0
            result["way"] = 2.0 if two else 1.0
        needed = max(1000.0 * short / most, table)
        result.update({"by_span": 1000.0 * short / most, "span_limit": most})
        if v["thickness"] is not None:
            result["span_ratio"] = 1000.0 * short / v["thickness"]
    result.update({"least_thickness": needed, "by_table": table})
    if v["thickness"] is not None:
        if v["thickness"] < table * (1.0 - 1e-9):
            ctx.warn("below_table", f"The slab must be at least {table:.0f} mm thick.")
        elif v["thickness"] < needed * (1.0 - 1e-9):
            ctx.warn("thin_for_span", f"The slab is thin for its span. The code advises at least {needed:.4g} mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="One-way or two-way slab and its least thickness (GB/T 50010)",
        version="1.0.0",
        summary="Tells whether a concrete slab carries its load one way or two ways, and gives its least thickness from the span and from the table, to GB/T 50010, 9.1.1 and 9.1.2.",
        keywords=(
            "slab thickness",
            "one-way slab",
            "two-way slab",
            "span to depth ratio",
            "minimum thickness",
            "flat slab",
            "cantilever slab",
            "单向板",
            "双向板",
            "最小板厚",
            "跨厚比",
            "楼板厚度",
            "无梁楼板",
            "悬臂板",
            "GB 50010",
            "GB 55008",
        ),
        inputs=(
            Param(
                "kind",
                "Kind of slab. flat: on columns without beams, with or without column heads. hollow: cast in place with voids.",
                kind="choice",
                choices=("floor", "roof", "flat", "flat_with_heads", "hollow", "cantilever"),
                default="floor",
                default_reason="a solid floor slab",
            ),
            positive("span", "Short side between the supports, or the length of a cantilever.", "m", "l_1"),
            positive(
                "long_side",
                "Long side, if the slab is supported on all four sides. For a flat slab the longer distance of the columns.",
                "m",
                "l_2",
                False,
            ),
            positive("thickness", "Thickness of the slab, if it is known.", "mm", "h", False),
        ),
        outputs=(
            Output("least_thickness", "Least thickness.", "mm", "h_min"),
            Output("way", "1: carries the load one way. 2: two ways.", "1", "k_w"),
            Output("side_ratio", "Long side over short side.", "1", "r_s"),
            Output("by_span", "Thickness from the span.", "mm", "h_1"),
            Output("by_table", "Thickness from the table.", "mm", "h_2"),
            Output("span_ratio", "Span over thickness.", "1", "r_h"),
            Output("span_limit", "Its limit.", "1", "k_l"),
        ),
        formulas=(
            "h_min = max(h_1, h_2), h_1 = l_1/k_l, r_h = l_1/h",
            "k_l = 30 one way, 40 two ways, 35 for a flat slab with column heads, 30 without; a flat slab uses the longer span",
            "r_s = l_2/l_1; r_s ≤ 2: two ways, 2 < r_s < 3: better two ways, r_s ≥ 3: one way",
            "h_2 = 80 mm floor, 100 mm roof, 150 mm flat slab, 200 mm hollow; cantilever 80 mm up to 0.5 m, 100 mm up to 1 m",
        ),
        assumptions=("Without long_side the slab rests on two opposite sides.",),
        limitations=(
            SCOPE,
            "The span ratio is a guide for usual loads. Large loads or spans need more; deflection decides (R-2403).",
            "Ribbed floors have their own row: 50 mm for the topping and 250 mm for the ribs.",
            "Fire, sound and pipes inside the slab may ask for more.",
            "Prestressed slabs may be thinner.",
        ),
        sources=(
            gb50010("9.1.1 and 9.1.2, Table 9.1.2", "One or two ways, span ratio and least thickness."),
            gb55008("4.4.4", "Solid floor slabs of at least 80 mm."),
        ),
        related=(
            "mechanical/R-3002",
            "mechanical/R-3102",
        ),
        formula=_formula,
    )
)
