"""mechanical/X-2303 — residue curve of three components."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._antoine import ANTOINE, BASIS, antoine, constants
from ._common import fraction, inner_fraction, own, positive, scope_error, value_error
from ._mixture import NRTL, WILSON, activity, boil, pair_table, unstable

CALC_ID = "mechanical/X-2303"


RESIDUE = own(
    "Open evaporation of three components",
    "Balance of each component over a liquid that boils away, integrated forwards and backwards until nothing changes any more.",
)

# Coefficients of Dormand and Prince for steps with an estimate of their error
STAGES = (
    (1 / 5,),
    (3 / 40, 9 / 40),
    (44 / 45, -56 / 15, 32 / 9),
    (19372 / 6561, -25360 / 2187, 64448 / 6561, -212 / 729),
    (9017 / 3168, -355 / 33, 46732 / 5247, 49 / 176, -5103 / 18656),
    (35 / 384, 0.0, 500 / 1113, 125 / 192, -2187 / 6784, 11 / 84),
)
ERROR = (71 / 57600, 0.0, -71 / 16695, 71 / 1920, -17253 / 339200, 22 / 525, -1 / 40)


def _march(rate, x, way, end, tolerance=1e-10):
    """Follow the curve over the length end, or until the composition rests."""
    done, h, k = 0.0, 0.01, rate(x)
    for _ in range(4000):
        if max(map(abs, k)) < 1e-9 or done >= end:
            return x, True
        h = min(h, end - done)
        slopes = [k]
        for row in STAGES:
            point = [
                max(p + way * h * sum(a * s[i] for a, s in zip(row, slopes, strict=True)), 0.0) for i, p in enumerate(x)
            ]
            slopes.append(rate(point))
        wrong = max(abs(h * sum(e * s[i] for e, s in zip(ERROR, slopes, strict=True))) for i in range(3))
        if wrong <= tolerance:
            whole = sum(point)
            x, k, done = [p / whole for p in point], slopes[-1], done + h
        h *= min(5.0, max(0.2, 0.9 * (tolerance / max(wrong, 1e-30)) ** 0.2))
    return x, False


def _formula(v, ctx):
    rows, pressure = v["components"], v["pressure"]
    x = [row["fraction"] for row in rows]
    whole = sum(x)
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    x = [z / whole for z in x]
    if sum(z > 0.0 for z in x) < 2:
        raise value_error(CALC_ID, "the liquid holds a single component.", "Its residue stays the same.")
    curves = [antoine(CALC_ID, v, row) for row in rows]
    logs, missing = activity(CALC_ID, v, 3)
    last = [sum(z * f.temperature(pressure) for z, f in zip(x, curves, strict=True))]

    def rate(point):
        whole = sum(point)
        point = [p / whole for p in point]
        last[0], y = boil(CALC_ID, logs, curves, point, pressure, last[0])
        return [a - b for a, b in zip(point, y, strict=True)]

    def boiling(point):
        return boil(CALC_ID, logs, curves, point, pressure, last[0])[0]

    start = boiling(x)
    share = v["evaporated"]
    residue, fine = _march(rate, x, 1.0, -math.log(1.0 - share))
    if not fine:
        raise scope_error(CALC_ID, "the curve could not be followed.", "Check the constants and the start.")
    out = {f"residue_{i}": z for i, z in enumerate(residue, 1)}
    out.update(
        {f"distillate_{i}": (z - (1.0 - share) * r) / share for i, (z, r) in enumerate(zip(x, residue, strict=True), 1)}
    )
    out["start_temperature"], out["residue_temperature"] = start, boiling(residue)
    heavy, one = _march(rate, residue, 1.0, 1e5)
    out["heavy_end_temperature"] = boiling(heavy)
    light, two = _march(rate, x, -1.0, 1e5)
    out["light_end_temperature"] = boiling(light)
    out.update({f"heavy_end_{i}": z for i, z in enumerate(heavy, 1)})
    out.update({f"light_end_{i}": z for i, z in enumerate(light, 1)})
    if not (one and two):
        ctx.warn("slow_end", "The curve still moved slowly when the count stopped: take the ends as estimates.")
    if any(max(end) < 1.0 - 1e-4 for end in (light, heavy)):
        ctx.warn(
            "azeotrope",
            "The curve begins or ends at an azeotrope: from this feed a simple column does not give all components pure.",
        )
    if any(unstable(logs, point) for point in (x, residue)):
        ctx.warn(
            "two_liquids",
            "With these constants the liquid splits in two layers: this curve for one liquid does not hold.",
        )
    if missing and missing < 3:
        ctx.warn("missing_pairs", f"{missing} pairs have no constants and count as ideal.")
    elif missing:
        ctx.warn("ideal", "No constants for the pairs: the liquid counts as ideal, and azeotropes cannot appear.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Residue curve of a mixture of three components: what boils off first, what stays, and the products a "
            "column can reach"
        ),
        version="1.0.0",
        summary=(
            "How the liquid of three components changes while it boils away, where its residue curve begins and "
            "ends, and the temperatures along it, with real activity coefficients and azeotropes."
        ),
        keywords=(
            "residue curve map",
            "residue curve ternary mixture",
            "distillation boundary",
            "ternary azeotrope distillation",
            "feasible products azeotropic distillation",
            "残余曲线",
            "剩余曲线图",
            "三元共沸 精馏边界",
            "残余曲线 三组分",
            "共沸精馏 可行产物",
        ),
        inputs=(
            Param(
                "components",
                "The three components.",
                kind="table",
                min_rows=3,
                max_rows=3,
                fields=(
                    fraction("fraction", "Mole fraction in the liquid at the start.", "z_i"),
                    *constants(),
                ),
            ),
            Param(
                "model",
                "Equation for the activity coefficients. constant_ij and constant_ji are τ_ij and τ_ji for nrtl, Λ_ij and Λ_ji for wilson.",
                kind="choice",
                choices=("nrtl", "wilson"),
                default="nrtl",
                default_reason="without pairs both mean an ideal liquid",
            ),
            pair_table(3, required=False),
            *BASIS,
            positive("pressure", "Pressure of the boiling liquid.", "kPa", "P"),
            inner_fraction(
                "evaporated",
                "Share of the liquid that has boiled away, in moles.",
                "e",
                default=0.5,
                default_reason="half of the charge",
            ),
        ),
        outputs=(
            Output("residue_1", "Mole fraction of component 1 in the liquid that is left.", "1", "x_1"),
            Output("residue_2", "Mole fraction of component 2 in the liquid that is left.", "1", "x_2"),
            Output("residue_3", "Mole fraction of component 3 in the liquid that is left.", "1", "x_3"),
            Output("distillate_1", "Mole fraction of component 1 in all that has boiled away.", "1", "x_D1"),
            Output("distillate_2", "Mole fraction of component 2 in all that has boiled away.", "1", "x_D2"),
            Output("distillate_3", "Mole fraction of component 3 in all that has boiled away.", "1", "x_D3"),
            Output("light_end_1", "Mole fraction of component 1 where the curve begins.", "1", "a_1"),
            Output("light_end_2", "Mole fraction of component 2 where the curve begins.", "1", "a_2"),
            Output("light_end_3", "Mole fraction of component 3 where the curve begins.", "1", "a_3"),
            Output("heavy_end_1", "Mole fraction of component 1 where the curve ends.", "1", "b_1"),
            Output("heavy_end_2", "Mole fraction of component 2 where the curve ends.", "1", "b_2"),
            Output("heavy_end_3", "Mole fraction of component 3 where the curve ends.", "1", "b_3"),
            Output("start_temperature", "Boiling temperature at the start.", "degC", "t_0"),
            Output("residue_temperature", "Boiling temperature of the liquid that is left.", "degC", "t_e"),
            Output("light_end_temperature", "Boiling temperature where the curve begins.", "degC", "t_a"),
            Output("heavy_end_temperature", "Boiling temperature where the curve ends.", "degC", "t_b"),
        ),
        formulas=(
            "dx_i/dξ = x_i − y_i, ξ = ln(1/(1 − e))",
            "y_i = γ_i·x_i·p_i(t)/P, Σ y_i = 1",
            "x_Di = [z_i − (1 − e)·x_i]/e",
            "a: ξ → −∞, b: ξ → +∞",
        ),
        assumptions=(
            "The vapour leaves in equilibrium and is taken away at once; it is an ideal gas.",
            "One liquid phase only; the constants of the activity coefficients do not change with temperature.",
        ),
        limitations=(
            (
                "At total reflux and in tall columns the products of a column lie nearly on one residue curve: "
                "distillate and bottoms then sit near the two ends, and a column can hardly cross the boundary "
                "between two regions with different ends."
            ),
            (
                "If the curve ends at a mixture and not at a pure component, it is an azeotrope. Another start can "
                "lead to other ends: try points on both sides."
            ),
            "Constants fitted to other temperatures or to one pair only can invent or miss an azeotrope.",
        ),
        sources=(
            RESIDUE,
            ANTOINE,
            NRTL,
            WILSON,
        ),
        related=(
            "mechanical/X-2203",
            "mechanical/X-1204",
            "mechanical/X-1213",
            "mechanical/X-2304",
        ),
        formula=_formula,
    )
)
