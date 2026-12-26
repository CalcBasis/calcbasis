"""mechanical/U-3005 — semi-batch reactor: dosing and accumulation."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LECTURE_SEMIBATCH, nonnegative, own, positive, scope_error

CALC_ID = "mechanical/U-3005"


GAMMA = 2.0 - math.sqrt(2.0)
STEPS = 600


def _stage(base, weight, a, b):
    """Solve n = base + weight·(a − n)·(b − n) for the root below a and b."""
    p = 1.0 + weight * (a + b)
    c = base + weight * a * b
    return 2.0 * c / (p + math.sqrt(max(p * p - 4.0 * weight * c, 0.0)))


def _run(k, a, b, start, added, dosing, end):
    """Moles reacted over time: lists of the times and the moles."""

    def fed(t):
        return b * min(t / dosing, 1.0)

    def speed(t):
        return k / (start + added * min(t / dosing, 1.0))

    spans = [(0.0, min(end, dosing))] + ([(dosing, end)] if end > dosing else [])
    times, moles = [0.0], [0.0]
    for low, high in spans:
        # Quadratic spacing: short steps where the slope changes fast.
        for i in range(1, STEPS + 1):
            t0, t1 = times[-1], low + (high - low) * (i / STEPS) ** 2
            h, n = t1 - t0, moles[-1]
            slope = speed(t0) * (a - n) * (fed(t0) - n)
            tm = t0 + GAMMA * h
            half = GAMMA * h / 2.0
            middle = _stage(n + half * slope, half * speed(tm), a, fed(tm))
            base = (middle - (1.0 - GAMMA) ** 2 * n) / (GAMMA * (2.0 - GAMMA))
            weight = (1.0 - GAMMA) / (2.0 - GAMMA) * h
            times.append(t1)
            moles.append(min(_stage(base, weight * speed(t1), a, fed(t1)), a, fed(t1)))
    return times, moles


def _formula(v, ctx):
    a = v["concentration"] * v["initial_volume"]
    b, dosing, k = v["equivalents"] * a, v["dosing_time"], v["rate_constant_second"]
    added = b / v["feed_concentration"]
    end = dosing if v["time"] is None else v["time"]

    def peak(duration):
        times, moles = _run(k, a, b, v["initial_volume"], added, duration, duration)
        share = [t / duration - n / b for t, n in zip(times, moles, strict=True)]
        i = max(range(len(share)), key=share.__getitem__)
        return share[i], times[i], share[-1]

    most, when, last = peak(dosing)
    n = _run(k, a, b, v["initial_volume"], added, dosing, end)[1][-1] if end > 0.0 else 0.0
    supplied = min(end / dosing, 1.0)
    volume = v["initial_volume"] + added * supplied
    ca, cb = max(a - n, 0.0) / volume, max(b * supplied - n, 0.0) / volume
    out = {
        "conversion_a": n / a,
        "conversion_b": n / b,
        "volume": volume,
        "concentration_a": ca,
        "concentration_b": cb,
        "concentration_c": n / volume,
        "reaction_rate": k * ca * cb,
        "accumulation_max": most,
        "accumulation_time": when,
        "accumulation_end": last,
        "feed_flow": added / dosing,
    }
    limit = v["accumulation_limit"]
    if limit is not None:
        # A surplus of B stays in the vessel however slowly it is fed.
        floor = max(1.0 - 1.0 / v["equivalents"], 0.0)
        if limit <= floor * (1.0 + 1e-9):
            raise scope_error(
                CALC_ID, f"with this surplus of B at least {floor:.4g} of it stays unreacted.", "Lower equivalents."
            )
        low, high = dosing, dosing
        for _ in range(60):
            if peak(low)[0] <= limit:
                low /= 4.0
            if peak(high)[0] > limit:
                high *= 4.0
        for _ in range(45):
            middle = math.sqrt(low * high)
            if peak(middle)[0] > limit:
                low = middle
            else:
                high = middle
        if peak(high)[0] > limit * (1.0 + 1e-3):
            raise scope_error(CALC_ID, "no dosing time keeps this limit.", "Raise the limit or the temperature.")
        if high > 1e-6 * dosing:
            out["dosing_time_needed"] = high
    if most > 0.25:
        ctx.warn(
            "high_accumulation", "More than a quarter of B is unreacted at times. Dose more slowly or react hotter."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Semi-batch reactor: dosing time and accumulation of the reactant",
        version="1.0.0",
        summary=(
            "Second order reaction A + B with B fed slowly to A in a stirred vessel: conversion, volume and "
            "concentrations over time, the largest amount of unreacted B, and the dosing time that keeps it below "
            "a limit."
        ),
        keywords=(
            "semi-batch reactor",
            "fed-batch reaction",
            "dosing time",
            "accumulation of reactant",
            "controlled addition",
            "unreacted reagent accumulation",
            "半间歇釜",
            "滴加时间",
            "物料累积",
            "加料时间",
            "滴加反应",
            "累积度",
        ),
        inputs=(
            positive("initial_volume", "Volume in the vessel at the start.", "L", "V_0"),
            positive("concentration", "Concentration of A in the vessel at the start.", "mol/L", "C_A0"),
            positive("feed_concentration", "Concentration of B in the feed.", "mol/L", "C_Bf"),
            positive("equivalents", "B fed in all, moles per mole of A.", "1", "M_B"),
            positive("dosing_time", "Time over which B is fed at a constant rate.", "min", "t_d"),
            positive("rate_constant_second", "Rate constant, rate = k·C_A·C_B.", "L/(mol*min)", "k_2"),
            nonnegative(
                "time",
                "Time for which the state is wanted; the end of the feed if left out.",
                "min",
                "t_g",
                required=False,
            ),
            Param(
                "accumulation_limit",
                "Largest share of B, of all that is fed, that may be in the vessel unreacted. Gives the dosing time needed.",
                unit="1",
                symbol="x_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("conversion_a", "Conversion of A at the time asked for.", "1", "X_A"),
            Output("conversion_b", "Share of all B that has reacted at that time.", "1", "X_B"),
            Output("volume", "Volume at that time.", "L", "V"),
            Output("concentration_a", "Concentration of A.", "mol/L", "C_A"),
            Output("concentration_b", "Concentration of B.", "mol/L", "C_B"),
            Output("concentration_c", "Concentration of the product, one mole per mole of A.", "mol/L", "C_C"),
            Output("reaction_rate", "Rate at that time.", "mol/(L*min)", "r"),
            Output("accumulation_max", "Largest unreacted B, as a share of all B.", "1", "x_m"),
            Output("accumulation_time", "Time of the largest accumulation.", "min", "t_m"),
            Output("accumulation_end", "Unreacted B at the end of the feed, as a share of all B.", "1", "x_e"),
            Output("feed_flow", "Feed.", "L/min", "q_f"),
            Output("dosing_time_needed", "Shortest dosing time that keeps the accumulation limit.", "min", "t_n"),
        ),
        formulas=(
            "n_A0 = C_A0·V_0, n_B = M_B·n_A0, q_f = n_B/(C_Bf·t_d)",
            "V = V_0 + q_f·min(t, t_d)",
            "dn/dt = k_2·(n_A0 − n)·[n_B·min(t/t_d, 1) − n]/V",
            "X_A = n/n_A0, X_B = n/n_B, C_C = n/V",
            "C_A = (n_A0 − n)/V, C_B = [n_B·min(t/t_d, 1) − n]/V, r = k_2·C_A·C_B",
            "x = min(t/t_d, 1) − n/n_B, x_m = max x(t), x_e = x(t_d)",
        ),
        assumptions=("Well mixed, constant temperature, volumes add up, one mole of A reacts with one mole of B.",),
        limitations=(
            (
                "If the cooling fails, the unreacted B still reacts and heats the vessel. This calculation gives the "
                "amount, not the temperature."
            ),
            "If the feed mixes more slowly than it reacts, B gathers near the inlet.",
        ),
        sources=(
            LECTURE_SEMIBATCH,
            own(
                "Numerical solution",
                "The balance is solved step by step with an implicit method of second order that stays stable for fast reactions.",
            ),
        ),
        related=(
            "mechanical/U-3001",
            "mechanical/S-5005",
            "mechanical/V-9601",
        ),
        formula=_formula,
    )
)
