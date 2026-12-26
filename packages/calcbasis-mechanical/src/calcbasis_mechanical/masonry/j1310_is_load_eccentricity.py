"""mechanical/J-1310 — eccentricity of floor loads on a wall (IS 1905)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_SCOPE, is1905, missing, scope_error, sp20, wrong

CALC_ID = "mechanical/J-1310"


def _need(v, names):
    lost = [n for n in names if v[n] is None]
    if lost:
        raise missing(CALC_ID, f"this support needs {', '.join(lost)}.", "Give these values.")


def _formula(v, ctx):
    t, kind, first = v["thickness"], v["support"], v["load"]
    second = other = 0.0
    if kind == "given":
        _need(v, ["given_eccentricity"])
        place = v["given_eccentricity"]
    elif kind == "corbel":
        _need(v, ["bearing"])
        place = t / 2.0 + v["bearing"] / 2.0
    else:
        _need(v, ["span"])
        long_span = 1000.0 * v["span"] > 30.0 * t * (1.0 + 1e-9)
        if kind == "timber":
            place = t / 3.0 if long_span else t / 6.0
        elif kind == "faced":
            if long_span:
                raise scope_error(
                    CALC_ID, "the rule for cover bricks holds up to a span of 30 times the thickness.", "Use outer."
                )
            place = t / 12.0
        else:
            _need(v, ["bearing"])
            if v["bearing"] > t:
                raise wrong(CALC_ID, "the bearing is wider than the wall.", "Check bearing and thickness.")
            place = t / 2.0 - v["bearing"] / 2.0
            if kind == "outer":
                place += v["bearing"] / 6.0 if long_span else 0.0
            else:
                _need(v, ["second_load", "second_span", "second_bearing"])
                if v["bearing"] + v["second_bearing"] > t * (1.0 + 1e-9):
                    raise wrong(CALC_ID, "the two bearings are wider than the wall.", "Check the bearings.")
                second = v["second_load"]
                spans = sorted((v["span"], v["second_span"]))
                if spans[1] <= 1.15 * spans[0] * (1.0 + 1e-9):
                    place = 0.0
                else:
                    place += v["bearing"] / 6.0
                    other = t / 2.0 - v["second_bearing"] / 2.0 + v["second_bearing"] / 6.0
    moment = abs(first * place - second * other) / 1000.0
    total = v["axial_load"] + first + second
    result = 1000.0 * moment / total
    if result > t / 3.0 * (1.0 + 1e-9):
        ctx.warn("off_centre", "The load is off centre by more than t/3, where the code has no stress factor.")
    elif result > t / 6.0 * (1.0 + 1e-9):
        ctx.warn("tension_side", "The load lies outside of the middle third, so the joints open on one side.")
    return {
        "eccentricity": result,
        "ratio": result / t,
        "floor_eccentricity": place,
        "moment": moment,
        "total_load": total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Eccentricity of floor loads on a wall (IS 1905)",
        version="1.0.0",
        summary="Where the load of a slab, timber floor or corbel acts on a wall, and the resultant eccentricity together with the axial load from the storeys above.",
        keywords=(
            "eccentricity",
            "slab bearing",
            "eccentricity ratio",
            "corbel",
            "timber floor",
            "偏心距",
            "楼板支承",
            "偏心率",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "support",
                "outer: concrete slab on an outer wall. faced: slab with cover bricks on the outer face. inner: slabs from both sides on an inner wall. timber: timber or other light floor. corbel: load on a corbel. given: you give the eccentricity.",
                kind="choice",
                choices=("outer", "faced", "inner", "timber", "corbel", "given"),
            ),
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "load",
                "Load of the floor on the wall; for an inner wall, from the first side.",
                unit="kN/m",
                symbol="W_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_load",
                "Load from the wall above, taken as central.",
                unit="kN/m",
                symbol="W_0",
                required=False,
                default=0.0,
                default_reason="no load from above",
                hard_min=0.0,
            ),
            Param(
                "span",
                "Span of the floor; for an inner wall, on the first side.",
                unit="m",
                symbol="L_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing",
                "Width of the bearing on the wall or corbel; on the first side.",
                unit="mm",
                symbol="b_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_load",
                "Inner wall: load from the second side.",
                unit="kN/m",
                symbol="W_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_span",
                "Inner wall: span on the second side.",
                unit="m",
                symbol="L_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_bearing",
                "Inner wall: bearing on the second side.",
                unit="mm",
                symbol="b_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "given_eccentricity",
                "Distance of the floor load from the middle of the wall.",
                unit="mm",
                symbol="e_g",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("eccentricity", "Resultant eccentricity of all loads.", "mm", "e"),
            Output("ratio", "Resultant eccentricity over the thickness.", "1", "r_e"),
            Output(
                "floor_eccentricity",
                "Distance of the floor load from the middle of the wall; on the first side.",
                "mm",
                "e_1",
            ),
            Output("moment", "Moment on the wall.", "kN*m/m", "M"),
            Output("total_load", "All loads together.", "kN/m", "W"),
        ),
        formulas=(
            "e = |ΣW_i·e_i|/(W_0 + ΣW_i)",
            "e_1 = t/2 − b_1/2, and b_1/6 more for spans above 30·t",
            "e_1 = t/12 with cover bricks, t/6 for timber floors, t/3 for timber floors above 30·t",
            "e_1 = t/2 + b_1/2 on a corbel",
        ),
        assumptions=(
            "The load from above is central, because the code takes the moment at a floor as local.",
            "An inner wall counts as axially loaded when the longer span is at most 15 percent above the shorter one.",
        ),
        limitations=(
            IS_SCOPE,
            "The rules are guidelines of Appendix A and do not follow the stiffness of the slab.",
            "Not for walls with a stiff joint to a cast slab, where a frame model fits better.",
        ),
        sources=(
            is1905("4.7, Appendix A", "Rules A-1 to A-7."),
            sp20("4.7, Example 2", "Worked example of the resultant eccentricity."),
        ),
        related=(
            "mechanical/J-2501",
            "mechanical/J-1309",
            "mechanical/J-1307",
        ),
        formula=_formula,
    )
)
