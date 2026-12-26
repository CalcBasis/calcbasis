"""mechanical/N-8304 — integrated energy efficiency ratio of a water source heat pump."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import AHRI_600

CALC_ID = "mechanical/N-8304"


_WEIGHTS = (0.020, 0.617, 0.238, 0.125)
_SHARES = (0.75, 0.50, 0.25)


def _formula(v, ctx):
    full_capacity, full_power = v["full_capacity"], v["full_power"]
    rates = (v["tower_rate_a"], v["tower_rate_b"], v["tower_rate_c"], v["tower_rate_d"])
    rows = v["points"] or ()
    if len(rows) != 3:
        raise CalcError(
            "out_of_scope",
            "The three part load points B, C and D are all needed.",
            hint="Give one row for each of the three part load points, in the order B, C, D.",
        )
    ratios = [full_capacity / (full_power + full_capacity * rates[0])]
    cycled = 0
    shares = []
    for row, share, rate in zip(rows, _SHARES, rates[1:], strict=True):
        capacity, power = row["capacity"], row["power"]
        reached = capacity / full_capacity
        shares.append(reached)
        if reached > share + 0.03:
            factor = share / reached
            degradation = -0.13 * factor + 1.13
            capacity = factor * capacity
            power = factor * degradation * power
            cycled += 1
        ratios.append(capacity / (power + capacity * rate))
    ieer = sum(w * r for w, r in zip(_WEIGHTS, ratios, strict=True))
    if cycled:
        ctx.warn(
            "cycling_points",
            "The unit cannot turn down to the load of every point, so the cyclic degradation of clause 6.3.6.4 "
            "was used where it could not.",
        )
    if shares[0] > 1.0 or shares[1] > 1.0 or shares[2] > 1.0:
        ctx.warn(
            "part_load_above_full",
            "A part load point reaches more capacity than the full load point, which the four points of table 9 "
            "do not allow.",
        )
    return {
        "ieer": ieer,
        "ieer_ip": ieer * 3.412141633,
        "eer_a": ratios[0],
        "eer_b": ratios[1],
        "eer_c": ratios[2],
        "eer_d": ratios[3],
        "full_eer": full_capacity / full_power,
        "cycled": float(cycled),
        "part_load_b": shares[0],
        "part_load_c": shares[1],
        "part_load_d": shares[2],
    }


register(
    Calculation(
        id=CALC_ID,
        name=("Integrated energy efficiency ratio of a water source heat pump over its four rating points (AHRI 600)"),
        version="1.0.0",
        summary=(
            "Integrated energy efficiency ratio of a water-source or water-loop heat pump after clauses 6.3.5 to "
            "6.3.9 of AHRI 600: the capacity and the power at the four rating points of table 9, the power of the "
            "pump and the cooling tower that is added at each point in proportion to the capacity, the cyclic "
            "degradation where the unit cannot turn down as far as the point asks, the efficiency ratio of each "
            "point and the weighted mean of the four."
        ),
        keywords=(
            "integrated energy efficiency ratio",
            "IEER of a water source heat pump",
            "part load efficiency",
            "pump and tower power",
            "cyclic degradation",
            "综合能效 IEER",
            "水源热泵综合能效",
            "部分负荷效率",
            "水泵与冷却塔功率",
            "循环衰减",
        ),
        inputs=(
            Param(
                "full_capacity",
                "Cooling capacity at the full load point A, with 85 °F entering water.",
                unit="kW",
                symbol="q_A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e5,
            ),
            Param(
                "full_power",
                "Power the unit takes at point A, without the pump and the tower.",
                unit="kW",
                symbol="P_A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e5,
            ),
            Param(
                "points",
                "The three part load points B, C and D. Give the capacity and the power the unit really reaches at each of them, worked out from the tests at the entering water temperatures of table 9.",
                kind="table",
                min_rows=1,
                max_rows=3,
                required=False,
                fields=(
                    Param(
                        "capacity",
                        "Cooling capacity the unit reaches at this point.",
                        unit="kW",
                        symbol="q_x",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "power",
                        "Power the unit takes at this point, without the pump and the tower.",
                        unit="kW",
                        symbol="P_x",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "tower_rate_a",
                "Power of the pump and the tower at point A, for every kW of capacity. Table 9 gives 0.0072 W per Btu/h, which is 0.02456 kW per kW.",
                unit="1",
                symbol="r_A",
                hard_min=0.0,
                hard_max=0.2,
                default=0.02456,
                default_reason="the 0.0072 W/(Btu/h) of table 9",
            ),
            Param(
                "tower_rate_b",
                "Power of the pump and the tower at point B. Table 9 gives 0.0044 W per Btu/h, which is 0.01501 kW per kW.",
                unit="1",
                symbol="r_B",
                hard_min=0.0,
                hard_max=0.2,
                default=0.01501,
                default_reason="the 0.0044 W/(Btu/h) of table 9",
            ),
            Param(
                "tower_rate_c",
                "Power of the pump and the tower at point C. Table 9 gives 0.0027 W per Btu/h, which is 0.00921 kW per kW.",
                unit="1",
                symbol="r_C",
                hard_min=0.0,
                hard_max=0.2,
                default=0.00921,
                default_reason="the 0.0027 W/(Btu/h) of table 9",
            ),
            Param(
                "tower_rate_d",
                "Power of the pump and the tower at point D. Table 9 gives 0.0018 W per Btu/h, which is 0.00614 kW per kW.",
                unit="1",
                symbol="r_D",
                hard_min=0.0,
                hard_max=0.2,
                default=0.00614,
                default_reason="the 0.0018 W/(Btu/h) of table 9",
            ),
        ),
        outputs=(
            Output("ieer", "Integrated energy efficiency ratio, as a ratio of kW to kW.", "1", "IEER"),
            Output(
                "ieer_ip", "The same figure in Btu/h for every W, which is how the standard prints it.", "1", "IEER_i"
            ),
            Output("eer_a", "Efficiency ratio at point A, with the pump and the tower.", "1", "EER_A"),
            Output("eer_b", "Efficiency ratio at point B.", "1", "EER_B"),
            Output("eer_c", "Efficiency ratio at point C.", "1", "EER_C"),
            Output("eer_d", "Efficiency ratio at point D.", "1", "EER_D"),
            Output("full_eer", "Efficiency ratio at full load without the pump and the tower.", "1", "EER_f"),
            Output("cycled", "How many of the three part load points the unit had to cycle at.", "1", "n_c"),
            Output("part_load_b", "Load the unit really reached at point B, as a share of the full load.", "1", "x_B"),
            Output("part_load_c", "Load the unit really reached at point C.", "1", "x_C"),
            Output("part_load_d", "Load the unit really reached at point D.", "1", "x_D"),
        ),
        formulas=(
            "PL_IFT = q_x/q_A, LF = PL_IEER/PL_IFT",
            "where the unit cannot turn down far enough: q = LF·q_x, P = LF·C_D·P_T",
            "C_D = −0.13·LF + 1.13",
            "P = P_T + q·PTPR at each point",
            "IEER = 0.020·EER_A + 0.617·EER_B + 0.238·EER_C + 0.125·EER_D",
        ),
        assumptions=(
            (
                "The four points are the ones of table 9: 100 % of the load at 85 °F entering water, 75 % at 73.5 °F, "
                "50 % at 62 °F and 25 % at 55 °F."
            ),
            (
                "The capacity and the power that are given are already interpolated to the entering water temperature "
                "of each point, as clause 6.3.4 asks."
            ),
            (
                "Where the unit cannot turn down to the load of a point, it cycles on and off, and clause 6.3.6.4 is "
                "used."
            ),
            (
                "The power of the pump and the cooling tower is added in proportion to the capacity at each point, as "
                "clause 6.3.7 says."
            ),
        ),
        limitations=(
            (
                "The standard works in Btu/h and W. The weights, the rates of the pump and the tower and the "
                "degradation are the same whatever the units; the ratio itself is reported both ways here."
            ),
            (
                "The way the capacity and the power at a point are found, where the unit has several stages or a "
                "variable speed compressor, takes the whole of clause 6.3.6, with its minimum and maximum part loads. "
                "This takes the figures at each point as given and only adds the cycling where the unit cannot reach "
                "the load."
            ),
            (
                "The standard is for water-source heat pumps. A chiller follows AHRI 550/590 and an air cooled unit "
                "AHRI 340/360, whose weights and part load points differ."
            ),
            (
                "The simultaneous heating and cooling of a heat recovery unit, and the heating side, are other parts "
                "of the standard and are not in this."
            ),
        ),
        sources=(AHRI_600,),
        related=(
            "mechanical/N-8302",
            "mechanical/N-8303",
            "mechanical/N-8301",
            "mechanical/N-8309",
        ),
        formula=_formula,
    )
)
