"""mechanical/Q-1202 — test points of a pump or fan converted to rated speed and density."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SIMILARITY, G, scope_error

CALC_ID = "mechanical/Q-1202"


def _formula(v, ctx):
    rho = v["rated_density"]
    rows = []
    for p in v["points"]:
        r = v["rated_speed"] / p["speed"]
        rows.append((p["flow"] * r, p["head"] * r * r, p["shaft_power"] * r**3 * rho / v["test_density"]))
        if abs(r - 1.0) > 0.2:
            ctx.warn(
                "large_speed_change",
                "A point was measured more than 20 % away from the rated speed; the efficiency may not stay the same.",
            )
    if any(b[0] <= a[0] for a, b in zip(rows, rows[1:], strict=False)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the converted flow must rise from point to point.",
            hint="Sort the points by flow over speed.",
        )
    q = v["flow"]
    if not rows[0][0] * (1.0 - 1e-12) <= q <= rows[-1][0] * (1.0 + 1e-12):
        raise scope_error(
            CALC_ID,
            f"the points only cover {rows[0][0]:.4g} to {rows[-1][0]:.4g} m³/h at rated speed.",
            "Values outside the measured range would be guesses.",
        )
    a, b = next((a, b) for a, b in zip(rows, rows[1:], strict=False) if q <= b[0] * (1.0 + 1e-12))
    x = (q - a[0]) / (b[0] - a[0])
    head, power = (a[i] + x * (b[i] - a[i]) for i in (1, 2))

    def eta(flow: float, lift: float, shaft: float) -> float:
        return rho * G * flow / 3600.0 * lift / 1000.0 / shaft

    best = max(rows, key=lambda row: eta(*row))
    if eta(*best) > 1.0:
        raise scope_error(CALC_ID, "a point has an efficiency above 1.", "Check the units and the test density.")
    return {
        "head": head,
        "shaft_power": power,
        "efficiency": eta(q, head, power),
        "pressure_rise": rho * G * head / 1000.0,
        "best_efficiency": eta(*best),
        "best_flow": best[0],
        "lowest_flow": rows[0][0],
        "highest_flow": rows[-1][0],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Test points of a pump or fan converted to rated speed and density",
        version="1.0.0",
        summary="Converts test points, each measured at its own speed, to the rated speed and density with the similarity laws, and gives head, shaft power and efficiency at a wanted flow and the best efficiency point.",
        keywords=(
            "test curve conversion",
            "rated speed correction",
            "similarity laws test",
            "pump test results",
            "fan test density",
            "试验曲线换算",
            "额定转速换算",
            "相似定律",
            "性能试验",
        ),
        inputs=(
            Param(
                "points",
                "Test points in the order of rising flow after the conversion.",
                kind="table",
                fields=(
                    Param("flow", "Measured flow.", unit="m**3/h", hard_min=0.0),
                    Param(
                        "head",
                        "Measured head; for a fan its pressure as a column of the gas tested.",
                        unit="m",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("shaft_power", "Measured shaft power.", unit="kW", hard_min=0.0, hard_min_exclusive=True),
                    Param("speed", "Speed during the measurement.", unit="rpm", hard_min=0.0, hard_min_exclusive=True),
                ),
                min_rows=2,
                max_rows=50,
            ),
            Param(
                "test_density",
                "Density of the fluid in the test.",
                unit="kg/m**3",
                symbol="ρ_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("rated_speed", "Speed to convert to.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rated_density",
                "Density to convert to.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow", "Flow at which the values are wanted, at rated speed.", unit="m**3/h", symbol="Q", hard_min=0.0
            ),
        ),
        outputs=(
            Output("head", "Head at the wanted flow.", "m", "H"),
            Output("shaft_power", "Shaft power there.", "kW", "P"),
            Output("efficiency", "Efficiency there.", "1", "η"),
            Output("pressure_rise", "Pressure rise there at the rated density.", "kPa", "Δp"),
            Output("best_efficiency", "Best efficiency among the points.", "1", "η_b"),
            Output("best_flow", "Converted flow of that point.", "m**3/h", "Q_b"),
            Output("lowest_flow", "Smallest converted flow.", "m**3/h", "Q_min"),
            Output("highest_flow", "Largest converted flow.", "m**3/h", "Q_max"),
        ),
        formulas=(
            "Q_j = Q_t·(N/N_t), H_j = H_t·(N/N_t)²",
            "P_j = P_t·(N/N_t)³·ρ/ρ_t",
            "η = ρ·g·Q·H/P, Δp = ρ·g·H",
        ),
        assumptions=(
            "The efficiency does not change with speed and density.",
            "Between two points head and power run on a straight line.",
        ),
        limitations=(
            "The effect of the Reynolds number is not included; keep the test speed near the rated one.",
            "For thick liquids the similarity laws do not hold.",
        ),
        sources=(SIMILARITY,),
        related=(
            "mechanical/P-339",
            "mechanical/Q-1201",
            "mechanical/Q-1102",
        ),
        formula=_formula,
    )
)
