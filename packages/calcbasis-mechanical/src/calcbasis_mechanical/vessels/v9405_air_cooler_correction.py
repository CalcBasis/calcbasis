"""mechanical/V-9405 — LMTD correction factor F of air coolers by number of tube rows and passes."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9002_lmtd import TEMPERATURES, check_streams, counterflow_lmtd
from .v9004_crossflow_correction import counterflow_ntu

CALC_ID = "mechanical/V-9405"

# arrangement -> (tube rows, tube passes)
ARRANGEMENTS = {
    "one_row": (1, 1),
    "two_rows_one_pass": (2, 1),
    "three_rows_one_pass": (3, 1),
    "four_rows_one_pass": (4, 1),
    "two_rows_two_passes_counterflow": (2, 2),
    "three_rows_three_passes_counterflow": (3, 3),
    "four_rows_two_passes_counterflow": (4, 2),
    "four_rows_four_passes_counterflow": (4, 4),
}

ROWS = Source(
    title="Effectiveness of crossflow with a finite number of tube rows: Nicole, F. J. L., Mean temperature "
    "difference in cross-flow heat exchange (1972); Taborek, J., in Heat Exchanger Design Handbook, 1.5; "
    "Roetzel, W., Nicole, F. J. L., Mean temperature difference for heat exchanger design: a general "
    "approximate explicit equation, Journal of Heat Transfer 97 (1975), 5-8",
    license_status="method_cited",
    note="Closed-form effectiveness of the stream outside the tubes for one to four tube rows in one pass, "
    "and for two, three and four rows in two to four passes in counterflow to the air, with the tube fluid "
    "mixed in each tube and in the return headers and the outside fluid unmixed along the tubes. None of the "
    "references was read. The one-pass relations and the two-row two-pass relation were written from "
    "memory; the others were read in the documentation of the open-source ht library "
    "(temperature_effectiveness_air_cooler, which cites Nicole 1972 through Thulukkanam's handbook). All "
    "were then checked on 2026-12-17 against a cell-by-cell simulation of the rows written from the heat "
    "balance alone and kept in the unit tests: it reproduces every relation to six figures. The ht function "
    "returns the same values for all arrangements but one: for four rows in four passes its formula has "
    "R·K·(1 − K/2)/8 outside the exponential where the simulation requires 2·R·K·(1 − K/2) inside the "
    "bracket that multiplies e^(2KR); the form that agrees with the simulation is used here. The older fit "
    "in the same library, Ft_aircooler after Roetzel and Nicole, differs from these relations by about 1 % "
    "at moderate F and more where F falls steeply (0.551 against 0.530 for its documented example), so it "
    "was not used as a reference.",
    url="https://ht.readthedocs.io/en/release/ht.air_cooler.html",
)

NTU_MAX = 400.0


def row_effectiveness(arrangement: str, ntu: float, r: float) -> float:
    """Temperature effectiveness of the outside stream; ntu on the outside stream, r = C_outside/C_tube."""
    rows, passes = ARRANGEMENTS[arrangement]
    if ntu <= 0.0:
        return 0.0
    if r < 1e-9:
        return -math.expm1(-ntu)
    k = -math.expm1(-ntu / rows)
    if passes > 1:
        h = 1.0 - 0.5 * k
        if rows == 2:
            xi = 0.5 * k + h * math.exp(2.0 * k * r)
        elif rows == 3:
            xi = k * (1.0 - 0.25 * k - r * k * h) * math.exp(k * r) + h**2 * math.exp(3.0 * k * r)
        elif passes == 2:
            grow = math.exp(4.0 * k * r)
            xi = (
                0.5 * r * k**3 * (4.0 - k + 2.0 * r * k**2) + grow + k * (1.0 - 0.5 * k + 0.125 * k**2) * (1.0 - grow)
            ) / (1.0 + r * k**2) ** 2
        else:
            xi = (
                0.5 * k * (1.0 - 0.5 * k + 0.25 * k**2)
                + k * h * (1.0 - 2.0 * r * k * h) * math.exp(2.0 * k * r)
                + h**3 * math.exp(4.0 * k * r)
            )
        return (1.0 - 1.0 / xi) / r
    if rows == 1:
        series = 1.0
    elif rows == 2:
        series = 1.0 + r * k**2
    elif rows == 3:
        series = 1.0 + r * k**2 * (3.0 - k) + 1.5 * r**2 * k**4
    else:
        series = 1.0 + r * k**2 * (6.0 - 4.0 * k + k**2) + 4.0 * r**2 * k**4 * (2.0 - k) + (8.0 / 3.0) * r**3 * k**6
    return (1.0 - math.exp(-rows * k * r) * series) / r


def row_factor(arrangement: str, p: float, r: float) -> tuple[float, float] | None:
    """(F, NTU of the outside stream) from its P and R; None when the temperatures cannot be reached."""
    if p <= 0.0:
        return 1.0, 0.0
    if p >= 1.0 or p * r >= 1.0:
        return None
    if r < 1e-9:
        return 1.0, -math.log1p(-p)
    if p >= row_effectiveness(arrangement, NTU_MAX, r) * (1.0 - 1e-12):
        return None
    low, high = 0.0, NTU_MAX
    for _ in range(200):
        mid = 0.5 * (low + high)
        if row_effectiveness(arrangement, mid, r) < p:
            low = mid
        else:
            high = mid
        if high - low <= 1e-14 * high:
            break
    ntu = 0.5 * (low + high)
    return counterflow_ntu(p, r) / ntu, ntu


def _formula(v, ctx):
    check_streams(v, CALC_ID)
    th1, th2, tc1, tc2 = (v[p.name] for p in TEMPERATURES)
    _, _, lmtd = counterflow_lmtd(v, CALC_ID)
    span = th1 - tc1
    if v["tube_side_stream"] == "hot":
        outside, tube = tc2 - tc1, th1 - th2
    else:
        outside, tube = th1 - th2, tc2 - tc1
    p = outside / span
    r = tube / outside if outside > 0.0 else 0.0
    found = row_factor(v["arrangement"], p, r)
    if found is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: with P = {p:.4g} and R = {r:.4g} these outlet "
            "temperatures cannot be reached with this arrangement of rows and passes. No result is returned.",
            hint="Use more passes in counterflow to the air, or less demanding outlet temperatures.",
        )
    f, ntu = found
    if f < 0.75:
        ctx.warn(
            "low_correction_factor",
            f"F = {f:.3f} is below 0.75. In this range F falls steeply, so the area is very sensitive to the "
            "temperatures and to maldistribution; use more passes arranged in counterflow to the air.",
        )
    return {
        "correction_factor": f,
        "corrected_temperature_difference": f * lmtd,
        "counterflow_lmtd": lmtd,
        "temperature_effectiveness": p,
        "capacity_rate_ratio": r,
        "transfer_units": ntu,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Air cooler LMTD correction factor by tube rows and passes",
        version="1.0.0",
        summary=(
            "Correction factor F on the counterflow log mean temperature difference for an air cooler or "
            "finned coil with one to four tube rows in one pass, or two to four rows in two to four passes in "
            "counterflow to the air, from the four terminal temperatures."
        ),
        keywords=(
            "air cooler correction factor",
            "air cooled heat exchanger MTD",
            "tube rows crossflow",
            "LMTD correction air cooler",
            "finned coil rows",
            "空冷器温差修正",
            "空冷器",
            "管排数",
            "温差修正系数",
            "错流管排",
        ),
        inputs=(
            *TEMPERATURES,
            Param(
                "tube_side_stream",
                "Which stream flows inside the tubes: hot (air cooler) or cold (air heated or cooled by a coil "
                "carrying the cold stream). The other stream crosses the rows outside.",
                kind="choice",
                choices=("hot", "cold"),
            ),
            Param(
                "arrangement",
                "Tube rows crossed by the outside stream and tube passes: one_row, two_rows_one_pass, "
                "three_rows_one_pass, four_rows_one_pass (all rows fed in parallel), or the counterflow "
                "arrangements with two, three or four passes (the tube fluid enters the rows the air leaves "
                "by; with four rows in two passes each pass has two rows).",
                kind="choice",
                choices=tuple(ARRANGEMENTS),
            ),
        ),
        outputs=(
            Output("correction_factor", "Correction factor on the counterflow LMTD.", "1", "F"),
            Output(
                "corrected_temperature_difference",
                "Effective mean temperature difference of the exchanger, F·ΔT_lm.",
                "delta_degC",
                "ΔT_m",
            ),
            Output("counterflow_lmtd", "Log mean temperature difference for pure counterflow.", "delta_degC", "ΔT_lm"),
            Output(
                "temperature_effectiveness",
                "Temperature change of the outside stream over the inlet difference.",
                "1",
                "P",
            ),
            Output(
                "capacity_rate_ratio",
                "Temperature change of the tube stream over that of the outside stream.",
                "1",
                "R",
            ),
            Output(
                "transfer_units",
                "Number of transfer units of the outside stream that this arrangement needs.",
                "1",
                "NTU",
                intermediate=True,
            ),
        ),
        formulas=(
            "P = ΔT_outside/(T_h1 − T_c1), R = ΔT_tube/ΔT_outside, K = 1 − e^(−NTU/N)",
            "P = (1/R)·[1 − e^(−K·R)]   (one row)",
            "P = (1/R)·[1 − e^(−2·K·R)·(1 + R·K²)]   (two rows, one pass)",
            "P = (1/R)·{1 − e^(−3·K·R)·[1 + R·K²·(3 − K) + (3/2)·R²·K⁴]}   (three rows, one pass)",
            "P = (1/R)·{1 − e^(−4·K·R)·[1 + R·K²·(6 − 4·K + K²) + 4·R²·K⁴·(2 − K) + (8/3)·R³·K⁶]}   (four rows, one pass)",
            "P = (1/R)·{1 − 1/[K/2 + (1 − K/2)·e^(2·K·R)]}   (two rows, two passes, counterflow)",
            "ξ = K·[1 − K/4 − R·K·(1 − K/2)]·e^(K·R) + (1 − K/2)²·e^(3·K·R), P = (1/R)·(1 − 1/ξ)   (three rows, three passes)",
            "ξ = {(R/2)·K³·(4 − K + 2·R·K²) + e^(4·K·R) + K·(1 − K/2 + K²/8)·[1 − e^(4·K·R)]}/(1 + R·K²)²   (four rows, two passes)",
            "ξ = (K/2)·(1 − K/2 + K²/4) + K·(1 − K/2)·[1 − 2·R·K·(1 − K/2)]·e^(2·K·R) + (1 − K/2)³·e^(4·K·R)   (four rows, four passes)",
            "F = NTU_cf/NTU, NTU_cf = ln[(1 − P·R)/(1 − P)]/(1 − R); NTU_cf = P/(1 − P) for R = 1; ΔT_m = F·ΔT_lm",
        ),
        assumptions=(
            "The tube fluid is mixed within each tube and, with two passes, in the return header; the outside "
            "stream is not mixed along the tubes.",
            "Each row has the same share of the surface; rows in one pass share the tube flow equally.",
            "Uniform flow and inlet temperature over the face; constant specific heats and overall coefficient.",
            "NTU is found numerically from the relation for the arrangement.",
        ),
        limitations=(
            "Other combinations of rows and passes are not included; with more than four passes in counterflow "
            "F is close to 1.",
            "With many rows in one pass the factor tends to that of crossflow with both fluids unmixed (V-9004).",
        ),
        sources=(ROWS,),
        related=("mechanical/V-9004", "mechanical/V-9401", "mechanical/V-9002", "mechanical/V-9003"),
        formula=_formula,
    )
)
