"""mechanical/V-9004 — LMTD correction factor F of single-pass crossflow heat exchangers."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .v9002_lmtd import TEMPERATURES, check_streams, counterflow_lmtd

CALC_ID = "mechanical/V-9004"

MIXING = ("both_unmixed", "hot_mixed", "cold_mixed", "both_mixed")

CROSSFLOW = Source(
    title="Bowman, R. A., Mueller, A. C., Nagle, W. M., Mean temperature difference in design, "
    "Transactions of the ASME 62 (1940), 283-294; effectiveness relations for single-pass crossflow as given "
    "in Kays and London, Compact Heat Exchangers, and Shah and Sekulić, Fundamentals of Heat Exchanger Design",
    license_status="method_cited",
    note="The factor F of a crossflow exchanger is the number of transfer units a counterflow exchanger needs "
    "for the same terminal temperatures divided by the number the crossflow exchanger needs. The crossflow "
    "relations used: both fluids unmixed, the series of Mason, "
    "ε = [1/(C_r·NTU)]·Σ_k [1 − e^(−NTU)·Σ_{j≤k} NTU^j/j!]·[1 − e^(−C_r·NTU)·Σ_{j≤k} (C_r·NTU)^j/j!]; one fluid "
    "mixed, the two closed forms; both mixed, 1/ε = 1/(1 − e^(−NTU)) + C_r/(1 − e^(−C_r·NTU)) − 1/NTU. The "
    "papers and books were not read for this entry. Checked on 2026-12-17 against the open-source ht library: "
    "its exact crossflow effectiveness (0.844482180 at NTU = 5, C_r = 0.7) and its mixed relations are "
    "reproduced by the functions used here, and the F values agree with those found from its "
    "NTU_from_effectiveness.",
    url="https://ht.readthedocs.io/en/release/ht.hx.html",
)


def unmixed_effectiveness(ntu: float, cr: float) -> float:
    """Single-pass crossflow, both fluids unmixed: Mason's series."""
    if ntu <= 0.0:
        return 0.0
    if cr < 1e-9:
        return -math.expm1(-ntu)
    x, y = ntu, cr * ntu
    ex, ey = math.exp(-x), math.exp(-y)
    term_x, term_y = 1.0, 1.0  # x^k/k!, y^k/k!
    sum_x, sum_y = 1.0, 1.0
    total = 0.0
    for k in range(1, 2000):
        product = (1.0 - ex * sum_x) * (1.0 - ey * sum_y)
        total += product
        if product < 1e-17 * total:
            break
        term_x *= x / k
        term_y *= y / k
        sum_x += term_x
        sum_y += term_y
    return total / y


def crossflow_effectiveness(mixing: str, ntu: float, cr: float, cmax_mixed: bool) -> float:
    if ntu <= 0.0:
        return 0.0
    if cr < 1e-9:
        return -math.expm1(-ntu)
    if mixing == "both_unmixed":
        return unmixed_effectiveness(ntu, cr)
    if mixing == "both_mixed":
        return 1.0 / (1.0 / -math.expm1(-ntu) + cr / -math.expm1(-cr * ntu) - 1.0 / ntu)
    if cmax_mixed:
        return -math.expm1(cr * math.expm1(-ntu)) / cr
    return -math.expm1(math.expm1(-cr * ntu) / cr)


def counterflow_ntu(e: float, cr: float) -> float:
    if abs(1.0 - cr) < 1e-9:
        return e / (1.0 - e)
    return math.log((1.0 - e * cr) / (1.0 - e)) / (1.0 - cr)


NTU_MAX = 200.0


def crossflow_factor(mixing: str, p: float, r: float) -> float | None:
    """F from P and R of the cold stream; None when the temperatures cannot be reached."""
    if p <= 0.0 or r <= 0.0:
        return 1.0
    if p >= 1.0 or p * r >= 1.0:
        return None
    # Work on the stream with the smaller heat capacity rate.
    e, cr = (p, r) if r <= 1.0 else (p * r, 1.0 / r)
    cold_is_cmin = r <= 1.0
    cmax_mixed = (mixing == "hot_mixed") == cold_is_cmin

    def eps(ntu: float) -> float:
        return crossflow_effectiveness(mixing, ntu, cr, cmax_mixed)

    high = NTU_MAX
    if mixing == "both_mixed":
        # ε rises to a maximum and then falls towards 1/(1 + C_r): search the rising branch only.
        a, b = 1e-6, NTU_MAX
        for _ in range(200):
            m1, m2 = a + (b - a) * 0.381966, a + (b - a) * 0.618034
            if eps(m1) < eps(m2):
                a = m1
            else:
                b = m2
        high = 0.5 * (a + b)
    if e >= eps(high) * (1.0 - 1e-12):
        return None
    low = 0.0
    for _ in range(200):
        mid = 0.5 * (low + high)
        if eps(mid) < e:
            low = mid
        else:
            high = mid
        if high - low <= 1e-14 * high:
            break
    return counterflow_ntu(e, cr) / (0.5 * (low + high))


def _formula(v, ctx):
    check_streams(v, CALC_ID)
    th1, th2, tc1, tc2 = (v[p.name] for p in TEMPERATURES)
    _, _, lmtd = counterflow_lmtd(v, CALC_ID)
    p = (tc2 - tc1) / (th1 - tc1)
    r = (th1 - th2) / (tc2 - tc1) if tc2 > tc1 else 0.0
    f = crossflow_factor(v["mixing"], p, r)
    if f is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: with P = {p:.4g} and R = {r:.4g} these outlet "
            "temperatures cannot be reached in a single crossflow pass with this mixing. No result is returned.",
            hint="Use several passes in overall counterflow, a counterflow exchanger, or less demanding "
            "outlet temperatures.",
        )
    if f < 0.75:
        ctx.warn(
            "low_correction_factor",
            f"F = {f:.3f} is below 0.75. In this range F falls steeply, so the area is very sensitive to the "
            "temperatures and to maldistribution; use more than one pass arranged in overall counterflow.",
        )
    return {
        "correction_factor": f,
        "corrected_temperature_difference": f * lmtd,
        "counterflow_lmtd": lmtd,
        "temperature_effectiveness": p,
        "capacity_rate_ratio": r,
    }


register(
    Calculation(
        id=CALC_ID,
        name="LMTD correction factor F for crossflow (mixed and unmixed)",
        version="1.0.0",
        summary=(
            "Correction factor F on the counterflow log mean temperature difference for a single-pass "
            "crossflow heat exchanger, such as an air cooler row, a finned coil or a plate-fin core, with "
            "both fluids unmixed, one mixed or both mixed, from the four terminal temperatures."
        ),
        keywords=(
            "crossflow correction factor",
            "LMTD correction factor",
            "F factor crossflow",
            "cross flow mixed unmixed",
            "air cooler",
            "finned coil",
            "错流",
            "叉流",
            "温差修正系数",
            "混合与非混合",
            "空冷器",
            "翅片管换热器",
        ),
        inputs=(
            *TEMPERATURES,
            Param(
                "mixing",
                "Which fluid mixes across the flow passage: both_unmixed (e.g. plate-fin core, tubes with "
                "continuous fins), hot_mixed or cold_mixed (that fluid flows freely across bare tubes while "
                "the other is in the tubes), or both_mixed.",
                kind="choice",
                choices=MIXING,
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
                "Temperature rise of the cold stream over the inlet difference.",
                "1",
                "P",
            ),
            Output(
                "capacity_rate_ratio",
                "Temperature drop of the hot stream over the rise of the cold stream.",
                "1",
                "R",
            ),
        ),
        formulas=(
            "P = (T_c2 − T_c1)/(T_h1 − T_c1), R = (T_h1 − T_h2)/(T_c2 − T_c1)",
            "F = NTU_cf/NTU_x, NTU_cf = ln[(1 − P·R)/(1 − P)]/(1 − R); NTU_cf = P/(1 − P) for R = 1",
            "NTU_x: the NTU at which the crossflow relation ε(NTU_x, C_r) gives the same P",
            "ε = [1/(C_r·NTU)]·Σ_k [1 − e^(−NTU)·Σ_{j≤k} NTU^j/j!]·[1 − e^(−C_r·NTU)·Σ_{j≤k} (C_r·NTU)^j/j!]   (both unmixed)",
            "ε = (1/C_r)·{1 − exp[−C_r·(1 − e^(−NTU))]}   (C_max mixed); ε = 1 − exp{−(1/C_r)·[1 − e^(−C_r·NTU)]}   (C_min mixed)",
            "1/ε = 1/(1 − e^(−NTU)) + C_r/(1 − e^(−C_r·NTU)) − 1/NTU   (both mixed)",
            "ΔT_m = F·ΔT_lm",
        ),
        assumptions=(
            "One crossflow pass; uniform flow and inlet temperature over each face.",
            "A mixed fluid has one temperature across each section normal to its flow; an unmixed fluid "
            "keeps the temperature differences between its parallel channels.",
            "Constant specific heats and overall coefficient; with one stream isothermal F = 1.",
            "The crossflow NTU is found numerically from the relations above.",
        ),
        limitations=(
            "Multi-pass crossflow (several tube rows in series, cross-counterflow) has higher factors that "
            "approach counterflow; they are not covered.",
            "With both fluids mixed the effectiveness has a maximum; the smaller of the two possible "
            "exchangers is used.",
        ),
        sources=(CROSSFLOW,),
        related=("mechanical/V-9003", "mechanical/V-9002", "mechanical/V-9006"),
        formula=_formula,
    )
)
