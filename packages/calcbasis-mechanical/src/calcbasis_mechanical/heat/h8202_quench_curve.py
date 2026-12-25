"""mechanical/H-8202 — cooling curve of a quenched part."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, own, positive, scope_error, temperature

CALC_ID = "mechanical/H-8202"


COOLING = own(
    "Balance of heat of a part of one temperature with a changing coefficient",
    "Derived from the balance of heat and integrated piece by piece between the points of the curve.",
)


def _formula(v, ctx):
    start, end, bath = (v[f"{n}_temperature"] for n in ("start", "end", "bath"))
    if not bath < end < start:
        raise scope_error(CALC_ID, "the temperatures have to fall from start over end to bath.", "Check them.")
    rows = [(r["temperature"], r["coefficient"]) for r in v["curve"]]
    if any(b[0] <= a[0] for a, b in zip(rows, rows[1:], strict=False)):
        raise scope_error(CALC_ID, "the curve does not rise in temperature.", "Order it from cold to hot.")
    if rows[0][0] > end or rows[-1][0] < start:
        raise scope_error(CALC_ID, "the curve does not reach from the end to the start.", "Add points.")
    capacity = v["density"] * v["specific_heat"] * v["volume_to_surface"] / 1000.0

    def time(low: float, high: float) -> float:
        total = 0.0
        for (t1, h1), (t2, h2) in zip(rows, rows[1:], strict=False):
            a, b = max(t1, low), min(t2, high)
            if b <= a:
                continue
            slope = (h2 - h1) / (t2 - t1)
            # 1/[h(t)·(t - bath)] split into partial fractions; the ratio form also holds for a flat piece
            ha, hb, base = h1 + slope * (a - t1), h1 + slope * (b - t1), h1 + slope * (bath - t1)
            y = math.log((b - bath) / (a - bath)) - math.log(hb / ha)
            if abs(base) > 1e-6 * max(ha, hb):
                total += y / base
            else:
                total += ((b - bath) - (a - bath)) / ((a - bath) * hb)
        return capacity * total

    best, where, most = 0.0, start, 0.0
    for (t1, h1), (t2, h2) in zip(rows, rows[1:], strict=False):
        a, b = max(t1, end), min(t2, start)
        if b < a:
            continue
        slope = (h2 - h1) / (t2 - t1)
        points = [a, b]
        if slope < 0.0:
            points.append(min(max((bath + t1 - h1 / slope) / 2.0, a), b))
        for t in points:
            film = h1 + slope * (t - t1)
            most = max(most, film)
            if film * (t - bath) > best:
                best, where = film * (t - bath), t
    whole = time(end, start)
    biot = most * v["volume_to_surface"] / 1000.0 / v["conductivity"]
    if biot > 0.1:
        ctx.warn("inner_differences", "Bi is above 0.1: core and surface differ, and the core cools slower than this.")
    out = {
        "cooling_time": whole,
        "highest_rate": best / capacity,
        "rate_temperature": where,
        "highest_biot": biot,
        "highest_flux": best / 1000.0,
        "mean_coefficient": capacity * math.log((start - bath) / (end - bath)) / whole,
    }
    upper, lower = v["upper_temperature"], v["lower_temperature"]
    if (upper is None) != (lower is None):
        raise CalcError("missing_input", f"{CALC_ID}: only one of upper and lower is given.", hint="Give both or none.")
    if upper is not None:
        if not end <= lower < upper <= start:
            raise scope_error(CALC_ID, "upper and lower have to lie between start and end.", "Check them.")
        out["time_between"] = time(lower, upper)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Quenching or cooling of a part: time and cooling rate with a changing coefficient",
        version="1.0.0",
        summary=(
            "Time to cool a part from one temperature to another in oil, water, spray or air whose coefficient "
            "changes with the surface temperature, the time between two temperatures and the highest cooling "
            "rate."
        ),
        keywords=(
            "quench cooling curve",
            "cooling time 800 to 500",
            "cooling rate in oil",
            "boiling quench",
            "spray cooling time",
            "variable heat transfer coefficient cooling",
            "淬火冷却曲线",
            "冷却时间 t8/5",
            "油淬冷却速度",
            "淬火冷却时间",
            "变换热系数冷却",
            "喷雾冷却时间",
        ),
        inputs=(
            temperature("start_temperature", "Temperature of the part at the start.", "t_0"),
            temperature("end_temperature", "Temperature at the end.", "t_1"),
            temperature("bath_temperature", "Temperature of the bath or air.", "t_b"),
            positive(
                "volume_to_surface",
                "Volume of the part over its cooled surface: half the thickness of a plate, a quarter of the diameter of a bar, a sixth of that of a ball.",
                "mm",
                "s",
            ),
            positive("density", "Density of the part.", "kg/m**3", "ρ"),
            positive("specific_heat", "Mean specific heat of the part between the two temperatures.", "J/(kg*K)", "c"),
            positive(
                "conductivity",
                "Thermal conductivity of the part, for the check of its inner differences.",
                "W/(m*K)",
                "k",
            ),
            Param(
                "curve",
                "Surface coefficient of the bath against the temperature of the part, from the coldest to the hottest; straight lines between.",
                kind="table",
                fields=(
                    temperature("temperature", "Temperature of the part.", "t_i"),
                    coefficient("coefficient", "Surface coefficient at that temperature.", "h_i"),
                ),
                min_rows=2,
                max_rows=40,
            ),
            temperature(
                "upper_temperature",
                "Upper temperature for the time between two temperatures, such as 800 °C.",
                "t_u",
                required=False,
            ),
            temperature("lower_temperature", "Lower temperature for it, such as 500 °C.", "t_l", required=False),
        ),
        outputs=(
            Output("cooling_time", "Time from start to end.", "s", "τ"),
            Output("highest_rate", "Highest cooling rate.", "K/s", "v_m"),
            Output("rate_temperature", "Temperature of the part at that rate.", "degC", "t_m"),
            Output("time_between", "Time from the upper to the lower temperature.", "s", "τ_ul"),
            Output("highest_biot", "Largest Biot number on the way.", "1", "Bi"),
            Output("highest_flux", "Largest heat flux.", "kW/m**2", "q_m"),
            Output("mean_coefficient", "Constant coefficient that would take the same time.", "W/(m**2*K)", "h_m"),
        ),
        formulas=(
            "ρ·c·s·dt/dτ = −h(t)·(t − t_b)",
            "τ = ρ·c·s·∫ dt/[h(t)·(t − t_b)] from t_1 to t_0",
            "v = h(t)·(t − t_b)/(ρ·c·s), v_m = max v, q_m = max h·(t − t_b)",
            "Bi = max h·s/k",
            "h_m = ρ·c·s·ln[(t_0 − t_b)/(t_1 − t_b)]/τ",
        ),
        assumptions=(
            "The part has one temperature at any time (Bi below about 0.1).",
            (
                "The coefficient depends on the temperature of the part alone and lies on straight lines between the "
                "given points."
            ),
        ),
        limitations=(
            (
                "With a larger Biot number the surface cools faster and the core slower than given here: see "
                "mechanical/H-2004 to H-2006."
            ),
            (
                "Heat set free by the change of the structure of steel slows the cooling; put it into the mean "
                "specific heat."
            ),
            (
                "The coefficient of a quenching bath has to come from a test; it changes with stirring, age and "
                "temperature of the bath."
            ),
        ),
        sources=(COOLING,),
        related=(
            "mechanical/H-2001",
            "mechanical/H-2004",
            "mechanical/H-2005",
            "mechanical/H-8201",
        ),
        formula=_formula,
    )
)
