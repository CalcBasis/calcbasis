"""mechanical/C-1208 — Plate load test: characteristic capacity and deformation modulus."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, gb50756, is1888, positive

CALC_ID = "mechanical/C-1208"
SCOPE = "Follows GB 50007-2011, Appendices C and D. The step to a footing follows IS 1888. Regional codes may read the curve in another way."


def _between(value, xs, ys):
    """Straight lines between the readings; the first line starts at zero."""
    for x1, x2, y1, y2 in zip([0.0, *xs], xs, [0.0, *ys], ys, strict=False):
        if value <= x2 * (1.0 + 1e-12):
            return y1 + (y2 - y1) * (value - x1) / (x2 - x1)
    return ys[-1]


def _formula(v, ctx):
    loads = [row["pressure"] for row in v["readings"]]
    drops = [row["settlement"] for row in v["readings"]]
    for values in (loads, drops):
        if any(b <= a for a, b in zip([0.0, *values], values, strict=False)):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: pressure and settlement must rise from row to row.",
                hint="Give the loading steps in order, each with its final settlement, without the zero reading.",
            )
    size, square = v["plate_size"], v["plate_shape"] == "square"
    area = size**2 if square else math.pi * size**2 / 4.0
    top, limit, ultimate = loads[-1], v["proportional_limit"], v["ultimate_load"]
    if ultimate is not None and limit is not None and ultimate < limit:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ultimate load is below the proportional limit.",
            hint="Read both from the pressure-settlement curve again.",
        )
    reach = v["settlement_ratio"] * size * 1000.0
    by_settlement = min(_between(reach, drops, loads) if reach <= drops[-1] else top, top / 2.0)
    if limit is not None:
        capacity, rule = limit, 1.0
        if ultimate is not None and ultimate < 2.0 * limit:
            capacity, rule = ultimate / 2.0, 2.0
    else:
        capacity, rule = by_settlement, 3.0
        if ultimate is not None and ultimate / 2.0 < capacity:
            capacity, rule = ultimate / 2.0, 2.0
    if capacity > top * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the capacity lies above the largest load of the test.",
            hint="proportional_limit and ultimate_load must lie within the readings.",
        )
    if v["test"] == "shallow" and area < 0.25 * (1.0 - 1e-3):
        ctx.warn("small_plate", "The plate is smaller than 0.25 m², the least size of the standard.")
    if v["test"] == "deep" and abs(size - 0.8) > 0.005:
        ctx.warn("deep_plate", "The standard uses a round plate of 0.8 m for the deep test.")
    drop = _between(capacity, loads, drops)
    shape = 0.886 if square else 0.785
    result = {
        "capacity": capacity,
        "rule": rule,
        "settlement_at_capacity": drop,
        "capacity_by_settlement": by_settlement,
        "deformation_modulus": shape * (1.0 - v["poisson_ratio"] ** 2) * capacity * size / drop,
        "plate_area": area,
    }
    if v["footing_width"] is not None:
        b = v["footing_width"]
        result["footing_settlement"] = drop * (b * (size + 0.3) / (size * (b + 0.3))) ** 2
    if v["other_tests"]:
        values = [capacity] + [row["capacity"] for row in v["other_tests"]]
        mean = sum(values) / len(values)
        spread = (max(values) - min(values)) / mean
        result["mean_capacity"], result["range_ratio"] = mean, 100.0 * spread
        if len(values) < 3:
            ctx.warn("few_tests", "The standard asks for at least three tests in one layer.")
        elif spread > 0.3 * (1.0 + 1e-9):
            ctx.warn(
                "large_range",
                "The tests differ by more than 30 % of their mean. Do not use the mean; look for the reason or test more.",
            )
        else:
            result["site_capacity"] = mean
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Plate load test: characteristic capacity and deformation modulus",
        version="1.0.0",
        summary="Characteristic bearing capacity from the pressure and settlement readings of a plate load test by GB 50007-2011, the deformation modulus, and the settlement of a footing by IS 1888.",
        keywords=(
            "plate load test",
            "bearing capacity from load test",
            "deformation modulus",
            "proportional limit",
            "ultimate load",
            "settlement ratio",
            "plate bearing",
            "平板载荷试验",
            "承载力特征值",
            "变形模量",
            "比例界限",
            "极限荷载",
            "浅层载荷试验",
            "深层载荷试验",
            "GB 50007 附录C",
        ),
        inputs=(
            Param(
                "test",
                "shallow (Appendix C) or deep (Appendix D, also for the base of large bored piles).",
                kind="choice",
                choices=("shallow", "deep"),
            ),
            Param("plate_shape", "Shape of the plate.", kind="choice", choices=("square", "circle")),
            positive("plate_size", "Side or diameter of the plate.", "m", "b_p"),
            Param(
                "readings",
                "Loading steps in order, with the settlement when it has come to rest.",
                kind="table",
                min_rows=4,
                max_rows=60,
                fields=(
                    Param("pressure", "Pressure below the plate.", unit="kPa", symbol="p_j", hard_min=0.0),
                    Param("settlement", "Settlement of the plate.", unit="mm", symbol="s_j", hard_min=0.0),
                ),
            ),
            positive(
                "proportional_limit",
                "End of the straight first part of the curve, when the curve shows one.",
                "kPa",
                "p_0",
                False,
            ),
            positive(
                "ultimate_load", "Load step before the failure, when the test reached failure.", "kPa", "p_u", False
            ),
            Param(
                "settlement_ratio",
                "Settlement over the plate width that gives the capacity when the curve shows no limit, 0.01 to 0.015.",
                unit="1",
                symbol="r_s",
                default=0.01,
                default_reason="the lower end, on the safe side",
                hard_min=0.01,
                hard_max=0.015,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio: 0.27 gravel, 0.30 sand, 0.35 silt, 0.38 silty clay, 0.42 clay.",
                unit="1",
                symbol="ν",
                default=0.42,
                default_reason="value for clay, which gives the lowest modulus",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive(
                "footing_width",
                "Width of a footing on the same sand, for its settlement at the same pressure.",
                "m",
                "B",
                False,
            ),
            Param(
                "other_tests",
                "Results of the other tests in the same layer.",
                kind="table",
                min_rows=1,
                max_rows=50,
                required=False,
                fields=(
                    Param("capacity", "Characteristic capacity from the test.", unit="kPa", symbol="f_i", hard_min=0.0),
                ),
            ),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity from this test.", "kPa", "f_t"),
            Output("rule", "Rule behind it: 1 proportional limit, 2 half the ultimate load, 3 settlement.", "1", "K_r"),
            Output("settlement_at_capacity", "Settlement of the plate at this pressure.", "mm", "s_t"),
            Output(
                "capacity_by_settlement",
                "Capacity by the settlement rule alone, at most half the largest load.",
                "kPa",
                "p_s",
            ),
            Output("deformation_modulus", "Deformation modulus.", "MPa", "E_0"),
            Output("plate_area", "Area of the plate.", "m**2", "A_p"),
            Output("footing_settlement", "Settlement of the footing at the same pressure.", "mm", "s_B"),
            Output("mean_capacity", "Mean of all tests.", "kPa", "f_m"),
            Output("range_ratio", "Largest less smallest result, over the mean.", "percent", "r_f"),
            Output("site_capacity", "Characteristic capacity of the layer, when the tests agree.", "kPa", "f_ak"),
        ),
        formulas=(
            "p_s = p(s = r_s·b_p) ≤ p_max/2",
            "f_t = p_0, or p_u/2 when p_u < 2·p_0, or p_s without p_0",
            "E_0 = ω·(1 − ν²)·f_t·b_p/s_t, ω = 0.886 for a square, 0.785 for a circle",
            "s_B = s_t·(B·(b_p + 0.3)/(b_p·(B + 0.3)))², lengths in m",
            "f_ak = f_m when r_f ≤ 30 %",
        ),
        assumptions=(
            "Between the readings the curve is made of straight lines, and it starts at zero.",
            "With an ultimate load but no proportional limit, the smaller of half the ultimate load and the settlement rule is used.",
            "The modulus is that of a rigid plate on uniform elastic ground.",
        ),
        limitations=(
            SCOPE,
            "The test feels the ground to about twice the plate width. A weak layer further down needs its own check.",
            "The settlement of a footing by IS 1888 holds for medium and dense sand, not for clay.",
            "The step to the design capacity of a wide or deep footing is C-2101. For the deep test only the width correction may be made.",
            "For treated ground JGJ 79 and other codes use other settlement ratios.",
        ),
        sources=(
            gb50007("Appendices C and D", "Choice of the capacity from the curve; three tests within 30 %."),
            gb50756("Appendix A, A.0.12", "Deformation modulus, shape factors and Poisson's ratios."),
            is1888("5.3", "Settlement of a footing from the settlement of the plate."),
        ),
        related=(
            "mechanical/C-2101",
            "mechanical/C-5001",
            "mechanical/C-2305",
        ),
        formula=_formula,
    )
)
