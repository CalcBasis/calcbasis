"""mechanical/H-7304 — condensation and drying in a wall month by month."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, gb50176, layer_table, own, positive, saturation_pressure, temperature

CALC_ID = "mechanical/H-7304"


GLASER = own(
    "Diffusion with condensation planes, followed in time",
    "Balance of the vapour at each joint: water gathers only where the pressure is at saturation, and a wet joint stays at saturation until it has dried. The pressures that meet both conditions form the lower convex hull of the saturation pressures. The result was compared with a time step solution of the same balance.",
)
FILMS = gb50176("Tables B.4.1-1 and B.4.1-2", "Read for the resistances of the inner and outer surface.")


def _hull(points: list[tuple[float, float]]) -> list[int]:
    """Numbers of the points on the lower convex hull; the abscissae rise."""
    kept: list[int] = []
    for i, (x, y) in enumerate(points):
        while len(kept) > 1:
            (xa, ya), (xb, yb) = points[kept[-2]], points[kept[-1]]
            if (yb - ya) * (x - xa) < (y - ya) * (xb - xa):
                break
            kept.pop()
        kept.append(i)
    return kept


def _rates(points: list[tuple[float, float]], wet: list[bool]) -> list[float]:
    """Water gained per hour at each joint between the two surfaces, in g/(m²·h)."""
    fixed = [0, *(i + 1 for i, w in enumerate(wet) if w), len(points) - 1]
    line: list[int] = [0]
    for a, b in zip(fixed, fixed[1:], strict=False):
        line += [a + i for i in _hull(points[a : b + 1])][1:]
    rates = [0.0] * len(wet)
    for a, b, c in zip(line, line[1:], line[2:], strict=False):
        arriving = (points[a][1] - points[b][1]) / (points[b][0] - points[a][0])
        leaving = (points[b][1] - points[c][1]) / (points[c][0] - points[b][0])
        rates[b - 1] = arriving - leaving
    return rates


def _span(points, water: list[float], hours: float) -> tuple[float, float]:
    """Carry the water of all joints through one span; the water that condensed and that dried."""
    gained = lost = 0.0
    for _ in range(20 * len(water) + 1):
        rates = _rates(points, [m > 0.0 for m in water])
        ends = [(-m / r, i) for i, (m, r) in enumerate(zip(water, rates, strict=True)) if m > 0.0 and r < 0.0]
        step, first = min(ends, default=(hours, None))
        if step >= hours:
            step, first = hours, None
        for i, r in enumerate(rates):
            water[i] = max(water[i] + r * step, 0.0)
            gained += max(r, 0.0) * step
            lost -= min(r, 0.0) * step
        if first is None:
            break
        water[first] = 0.0
        hours -= step
    return gained, lost


def _formula(v, ctx):
    rows = v["layers"]
    if len(rows) < 2:
        raise CalcError("invalid_value", f"{CALC_ID}: one layer has no joint.", hint="Split the layer in two.")
    heat = [r["thickness"] / 1000.0 / r["conductivity"] for r in rows]
    steam = [r["thickness"] / 1000.0 / r["permeability"] for r in rows]
    whole = v["inner_film"] + sum(heat) + v["outer_film"]
    spans = []
    for month in v["months"]:
        t_in, t_out = month["indoor_temperature"], month["outdoor_temperature"]
        points, passed, crossed = (
            [(0.0, month["indoor_humidity"] * saturation_pressure(CALC_ID, t_in))],
            v["inner_film"],
            0.0,
        )
        for r, h in zip(heat, steam, strict=True):
            passed, crossed = passed + r, crossed + h
            points.append((crossed, saturation_pressure(CALC_ID, t_in - (t_in - t_out) * passed / whole)))
        points[-1] = (crossed, month["outdoor_humidity"] * saturation_pressure(CALC_ID, t_out))
        spans.append((points, 24.0 * month["days"]))
    water, record, sums = [0.0] * (len(rows) - 1), [], []
    for _ in range(2):
        gained = lost = 0.0
        for points, hours in spans:
            more, less = _span(points, water, hours)
            gained, lost = gained + more, lost + less
            record.append(list(water))
        sums.append((gained, lost, sum(water)))
    totals = [sum(m) for m in record]
    peak = max(totals)
    when = totals.index(peak)
    gain = sums[1][2] - sums[0][2]
    out = {
        "peak_water": peak,
        "peak_month": when % len(spans) + 1,
        "peak_plane": record[when].index(max(record[when])) + 1 if peak > 0.0 else 0,
        "condensed": sums[0][0],
        "dried": sums[0][1],
        "left_over": sums[0][2],
        "yearly_gain": gain if gain > 1e-6 * (peak + 1.0) else 0.0,
        "wet_months": sum(1 for m in totals[: len(spans)] if m > 0.0),
    }
    if out["yearly_gain"] > 0.0:
        ctx.warn("gathers", "The construction does not dry out: water gathers from year to year. Add a vapour barrier.")
    if v["allowed_water"] is not None:
        out["utilization"] = peak / v["allowed_water"]
        if peak > v["allowed_water"]:
            ctx.warn("too_wet", "More water than allowed gathers in the cold months.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Condensation and drying in a wall or roof over the year",
        version="1.0.0",
        summary=(
            "Water that condenses between the layers of a wall or roof in the cold months and dries out in the "
            "warm ones, followed month by month with several condensation planes at once, and whether the "
            "construction dries out within the year."
        ),
        keywords=(
            "interstitial condensation monthly",
            "condensation and drying yearly balance",
            "Glaser method monthly",
            "moisture accumulation wall",
            "roof condensation drying out",
            "逐月冷凝",
            "内部冷凝 干燥 全年",
            "墙体 湿积累",
            "屋面 冷凝 蒸发",
            "Glaser 法",
            "冷凝水 年平衡",
        ),
        inputs=(
            layer_table(
                "Layers from the inside to the outside. A membrane enters with a permeability of thickness over its resistance. Split a thick layer to allow condensation inside it.",
                positive("permeability", "Water vapour permeability μ of the layer.", "g/(m*hour*Pa)", "μ_i"),
            ),
            Param(
                "months",
                "The months or other spans in order, beginning where the construction is dry, usually in autumn.",
                kind="table",
                fields=(
                    positive("days", "Length of the span.", "day", "Z_j"),
                    temperature("outdoor_temperature", "Mean temperature outdoors.", "t_e,j"),
                    fraction("outdoor_humidity", "Mean relative humidity outdoors.", "φ_e,j"),
                    temperature("indoor_temperature", "Mean temperature indoors.", "t_i,j"),
                    fraction("indoor_humidity", "Mean relative humidity indoors.", "φ_i,j"),
                ),
                min_rows=1,
                max_rows=24,
            ),
            Param(
                "inner_film",
                "Thermal resistance of the inner surface.",
                unit="m**2*K/W",
                symbol="R_i",
                required=False,
                default=0.11,
                default_reason="GB 50176-2016 table B.4.1-1: walls, floors and flat ceilings",
                hard_min=0.0,
            ),
            Param(
                "outer_film",
                "Thermal resistance of the outer surface.",
                unit="m**2*K/W",
                symbol="R_e",
                required=False,
                default=0.04,
                default_reason="GB 50176-2016 table B.4.1-2: outer walls and roofs in winter",
                hard_min=0.0,
            ),
            Param(
                "allowed_water",
                "Most water allowed in the construction at any time.",
                unit="g/m**2",
                symbol="m_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("peak_water", "Most water in the construction at the end of a span.", "g/m**2", "m_max"),
            Output("peak_month", "Number of that span in the table.", "1", "j_m"),
            Output("peak_plane", "Joint that holds most water then, counted from the inside; 0 when none.", "1", "n_c"),
            Output("condensed", "Water that condenses in the first year.", "g/m**2", "m_c"),
            Output("dried", "Water that dries out in the first year.", "g/m**2", "m_d"),
            Output("left_over", "Water left at the end of the first year.", "g/m**2", "m_1"),
            Output(
                "yearly_gain",
                "Water gained in the second year; 0 when the construction dries out or stays even.",
                "g/m**2",
                "Δm",
            ),
            Output("wet_months", "Spans with water in the construction at their end, first year.", "1", "n_w"),
            Output("utilization", "Most water over the allowed amount.", "1", "u"),
        ),
        formulas=(
            ("θ_k = t_i − (t_i − t_e)·(R_i + Σ_{l≤k} d_l/k_l)/R_0 at the joint k, p_s(θ_k) its saturation pressure"),
            "h_k = Σ_{l≤k} d_l/μ_l; p_i = φ_i·p_s(t_i), p_e = φ_e·p_s(t_e)",
            (
                "Vapour pressure p over h: at a wet joint p = p_s; elsewhere the lowest convex line below all p_s "
                "that runs from p_i to p_e"
            ),
            (
                "dm_k/dτ = (p_{k−1} − p_k)/(h_k − h_{k−1}) − (p_k − p_{k+1})/(h_{k+1} − h_k), m_k ≥ 0; a new line "
                "begins when a joint has dried"
            ),
            "m_max = max Σ_k m_k, u = m_max/m_a",
        ),
        assumptions=(
            "Steady flow of heat and vapour within each span, with its mean values.",
            "Water stays at the joint where it condenses; layers do not store or soak it up.",
            "The conductivities do not change with moisture, and the heat of condensation is left out.",
        ),
        limitations=(
            "This is a comparison method: rain, sun, moisture built in, and capillary flow are not followed.",
            "Air that leaks through joints brings far more vapour than diffusion.",
            "The films of vapour at both surfaces are left out.",
            ("It works like the monthly method of ISO 13788, which was not read; it is not a proof to that standard."),
        ),
        sources=(
            GLASER,
            FILMS,
        ),
        related=(
            "mechanical/H-7302",
            "mechanical/H-7303",
            "mechanical/H-7301",
            "mechanical/H-7001",
        ),
        formula=_formula,
    )
)
