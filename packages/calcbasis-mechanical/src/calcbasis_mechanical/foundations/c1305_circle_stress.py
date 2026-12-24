"""mechanical/C-1305 — Stress below a circle or ring with an uneven load (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, jgj6, not_negative, positive, zero
from ._ground import round_area, round_stress

CALC_ID = "mechanical/C-1305"


def _formula(v, ctx):
    radius, x, z = v["diameter"] / 2.0, v["distance"], v["depth"]
    hole = v["inner_diameter"] / 2.0
    if hole >= radius:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hole is as wide as the base.",
            hint="inner_diameter is the smaller diameter of a ring; leave it out for a full circle.",
        )
    low, high = v["low_pressure"], v["high_pressure"]
    if low == 0.0 and high == 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: both edge pressures are 0.", hint="Give the pressure at one edge at least."
        )
    side = 1.0 if x >= 0.0 else -1.0

    def factors(rule):
        even, rising = rule(radius, abs(x), z)
        if hole > 0.0:
            inner, turn = rule(hole, abs(x), z)
            even, rising = even - inner, rising - turn * hole / radius
        return even, side * rising

    even, rising = factors(round_stress)
    area_even, area_rising = factors(round_area)
    mean, swing = (low + high) / 2.0, (high - low) / 2.0
    return {
        "stress": mean * even + swing * rising,
        "mean_stress": (mean * area_even + swing * area_rising) / z,
        "even_factor": even,
        "rising_factor": rising,
        "even_mean_factor": area_even / z,
        "rising_mean_factor": area_rising / z,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stress below a circle or ring with an uneven load (GB 50007)",
        version="1.0.0",
        summary="Vertical stress in the ground below any point of a round or ring-shaped base, for an even load, a triangular load or both, with the mean value over the depth.",
        keywords=(
            "chimney foundation edge stress",
            "烟囱基础边缘下面的附加应力",
            "circular footing stress",
            "ring foundation stress",
            "triangular load on circle",
            "additional stress coefficient",
            "Boussinesq circle",
            "圆形基础附加应力",
            "圆形面积三角形分布荷载",
            "环形基础附加应力",
            "附加应力系数",
            "平均附加应力系数",
            "GB 50007",
            "JGJ 6",
        ),
        inputs=(
            positive("diameter", "Outer diameter of the loaded area.", "m", "d"),
            zero("inner_diameter", "Diameter of the hole of a ring.", "m", "d_1", "a full circle"),
            not_negative("low_pressure", "Net pressure at the edge x = −d/2.", "kPa", "p_1"),
            not_negative(
                "high_pressure",
                "Net pressure at the edge x = +d/2. The same as low_pressure for an even load.",
                "kPa",
                "p_2",
            ),
            Param(
                "distance",
                "Place of the point along the direction in which the pressure grows, from the centre: −d/2 is the edge with p_1, +d/2 the edge with p_2. It may lie outside the base.",
                unit="m",
                symbol="x",
                default=0.0,
                default_reason="the centre",
            ),
            positive("depth", "Depth of the point below the base.", "m", "z"),
        ),
        outputs=(
            Output("stress", "Vertical stress at the point from the load on the base.", "kPa", "σ_z"),
            Output("mean_stress", "Mean of this stress from the base to the depth z.", "kPa", "σ_m"),
            Output("even_factor", "Factor for an even load of 1.", "1", "α_e"),
            Output("rising_factor", "Factor for a load that goes from −1 to +1 across the diameter.", "1", "α_r"),
            Output("even_mean_factor", "Mean of α_e over the depth.", "1", "β_e"),
            Output("rising_mean_factor", "Mean of α_r over the depth.", "1", "β_r"),
        ),
        formulas=(
            "σ_z = (p_1 + p_2)/2·α_e + (p_2 − p_1)/2·α_r",
            "α_e = ∫ 3·z³/(2·π·s⁵) dA, α_r = ∫ 2·x_a/d·3·z³/(2·π·s⁵) dA",
            "s² = (x − x_a)² + y_a² + z²; ring: circle d less circle d_1",
            "σ_m = (1/z)·∫ σ_z dz from 0 to z = (p_1 + p_2)/2·β_e + (p_2 − p_1)/2·β_r",
        ),
        assumptions=(
            "The ground is elastic, uniform and deep (Boussinesq), and the base does not spread the load by its stiffness.",
            "The pressure changes along one diameter in a straight line.",
        ),
        limitations=(
            SCOPE,
            "Table K.0.4 of GB 50007 gives the factor of a triangular load from 0 to p at the two edges. It is (α_e + α_r)/2 here. The values agree with the table within 0.003.",
            "For the settlement by layers use mechanical/C-3010.",
        ),
        sources=(
            gb50007("Appendix K, K.0.3 and K.0.4", "Factors for a circle with an even and a triangular load."),
            jgj6("Appendix B", "Stress below round and ring-shaped bases."),
        ),
        related=(
            "mechanical/C-1303",
            "mechanical/C-1304",
            "mechanical/C-3010",
            "mechanical/C-2003",
        ),
        formula=_formula,
    )
)
