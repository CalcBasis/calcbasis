"""mechanical/F-9212 — sonic conductance and critical pressure ratio from measured flows."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import KELVIN
from ._oil import ATMOSPHERE, positive
from .f9201_pneumatic_valve_flow import ISO6358_PREVIEW, MATHWORKS_ISO6358, T_REF

CB_FIT = Source(
    title="CalcBasis derivation: least squares fit of C and b",
    license_status="own_derivation",
    note="For any b the best C follows directly; b is then searched for the smallest sum of squares. The way ISO 6358 "
    "itself takes the two values from a test was not read.",
)

CALC_ID = "mechanical/F-9212"


def _shape(ratio: float, b: float, index: float) -> float:
    return 1.0 if ratio <= b else (1.0 - ((ratio - b) / (1.0 - b)) ** 2) ** index


def _formula(v, ctx):
    patm = v["atmospheric_pressure"]
    heat = math.sqrt(T_REF / (v["air_temperature"] + KELVIN))
    rows = []
    for i, row in enumerate(v["points"], start=1):
        p1, p2 = row["inlet_pressure"] + patm, row["outlet_pressure"] + patm
        if p2 >= p1:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: in point {i} the outlet pressure is not below the inlet pressure. No result is returned.",
                hint="Check that the two pressures were not swapped.",
            )
        rows.append((60.0 * p1 * heat, p2 / p1, row["flow"]))

    def fit(b: float) -> tuple[float, float]:
        g = [u * _shape(r, b, v["subsonic_index"]) for u, r, _ in rows]
        c = sum(a * q for a, (_, _, q) in zip(g, rows, strict=True)) / sum(a * a for a in g)
        # relative errors, so that small flows count as much as large ones
        return sum((c * a / q - 1.0) ** 2 for a, (_, _, q) in zip(g, rows, strict=True)), c

    top = max(r for _, r, _ in rows)
    grid = [0.005 * k for k in range(int(min(top, 0.95) / 0.005) + 1)]
    best = min(grid, key=lambda b: fit(b)[0])
    low, high = max(0.0, best - 0.005), min(top, best + 0.005)
    golden = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(80):
        left, right = high - golden * (high - low), low + golden * (high - low)
        if fit(left)[0] <= fit(right)[0]:
            high = right
        else:
            low = left
    b = (low + high) / 2.0
    error, c = fit(b)
    if b >= top - 1e-6:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the flow is choked at every point, so b cannot be found. No result is returned.",
            hint="Add points with a smaller pressure drop, where the flow falls below its largest value.",
        )
    if all(r > b for _, r, _ in rows):
        ctx.warn("no_choked_point", "No point is choked: C and b are extended beyond the measured range.")
    if b < 1e-6:
        ctx.warn("b_at_zero", "The points fit best with b = 0: check the pressures, or the part is a long tube.")
    return {
        "sonic_conductance": c,
        "critical_pressure_ratio": b,
        "mean_deviation": math.sqrt(error / len(rows)),
        "largest_deviation": max(abs(c * u * _shape(r, b, v["subsonic_index"]) / q - 1.0) for u, r, q in rows),
        "choked_points": sum(1 for _, r, _ in rows if r <= b),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sonic conductance C and critical pressure ratio b from measured air flows",
        version="1.0.0",
        summary=(
            "Finds the sonic conductance C and the critical pressure ratio b of a pneumatic valve, fitting or "
            "tube from flows measured at several pressures, by a least squares fit of the flow equation, with the "
            "deviation of the points."
        ),
        keywords=(
            "measure sonic conductance",
            "C and b from test data",
            "ISO 6358 test evaluation",
            "critical pressure ratio measurement",
            "pneumatic valve flow test fit",
            "声速流导 测试",
            "临界压力比 实测",
            "由试验数据求 C 和 b",
            "气阀流量 试验",
            "实测气流量 求 C值 b值",
        ),
        inputs=(
            Param(
                "points",
                "Measured points.",
                kind="table",
                fields=(
                    Param("inlet_pressure", "Gauge pressure at the inlet.", unit="bar", symbol="p_1i", hard_min=0.0),
                    Param("outlet_pressure", "Gauge pressure at the outlet.", unit="bar", symbol="p_2i", hard_min=0.0),
                    positive("flow", "Measured flow as volume at 1 bar and 20 °C.", "L/min", "Q_i"),
                ),
                min_rows=2,
                max_rows=100,
            ),
            Param(
                "subsonic_index",
                "Exponent of the flow equation below the choked range.",
                symbol="m",
                required=False,
                default=0.5,
                default_reason="ellipse of ISO 6358",
                hard_min=0.3,
                hard_max=0.7,
            ),
            Param(
                "air_temperature",
                "Temperature of the air at the inlet.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="reference temperature of ISO 6358",
                hard_min=-60.0,
                hard_max=200.0,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("sonic_conductance", "Sonic conductance.", "L/(s*bar)", "C"),
            Output("critical_pressure_ratio", "Critical pressure ratio.", "1", "b"),
            Output("mean_deviation", "Root mean square of the relative deviations.", "1", "e_m"),
            Output("largest_deviation", "Largest relative deviation of a point.", "1", "e_max"),
            Output("choked_points", "Number of points with choked flow.", "1", "z_c"),
        ),
        formulas=(
            "r_i = p_2i/p_1i, U_i = p_1i·√(293.15 K/T)",
            "ψ_i = 1 for r_i ≤ b, else {1 − [(r_i − b)/(1 − b)]²}^m",
            "C = Σ(U_i·ψ_i·Q_i)/Σ(U_i·ψ_i)²",
            "e_i = C·U_i·ψ_i/Q_i − 1",
            "b: Σe_i² → min, 0 ≤ b < max r_i",
            "e_m = √(Σe_i²/z), e_max = max |e_i|",
        ),
        assumptions=(("The pressures are absolute in the equations; the air is dry and of even temperature."),),
        limitations=(
            ("Points near b and with a small pressure drop decide the result: take several of each."),
            ("This is not a rating after ISO 6358-1, whose test rig and evaluation were not read."),
        ),
        sources=(
            CB_FIT,
            MATHWORKS_ISO6358,
            ISO6358_PREVIEW,
        ),
        related=(
            "mechanical/F-9201",
            "mechanical/F-9206",
        ),
        formula=_formula,
    )
)
