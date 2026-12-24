"""mechanical/C-1107 — Oedometer test: preconsolidation stress, compression and recompression index."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE_FREE, gec5, is2720_15, positive

CALC_ID = "mechanical/C-1107"
SCOPE = SCOPE_FREE


def _line(points):
    """Slope and height at zero of the straight line that fits the points best."""
    n = len(points)
    mx, my = sum(p[0] for p in points) / n, sum(p[1] for p in points) / n
    slope = sum((x - mx) * (y - my) for x, y in points) / sum((x - mx) ** 2 for x, _ in points)
    return slope, my - slope * mx


def _formula(v, ctx):
    start = v["initial_void_ratio"]
    rows = [(row["pressure"], row["void_ratio"]) for row in v["loading"]]
    for (p1, e1), (p2, e2) in zip([(0.0, start), *rows], rows, strict=False):
        if p2 <= p1 or e2 > e1 + 1e-12:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: in loading, the pressures must rise and the void ratios must not.",
                hint="Give the first loading only. An unloading and reloading loop goes into cycle.",
            )
    first, last = int(v["first_points"]), int(v["last_points"])
    if first + last > len(rows):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the two lines need {first + last} steps and the test has {len(rows)}.",
            hint="Lower first_points or last_points, or give more load steps.",
        )
    work, energy = 0.0, [(0.0, 0.0)]
    for (p1, e1), (p2, e2) in zip([(0.0, start), *rows], rows, strict=False):
        work += 0.5 * (p1 + p2) * (e1 - e2) / (1.0 + start)
        energy.append((p2, work))
    flat, base_1 = _line(energy[1 : first + 1])
    steep, base_2 = _line(energy[-last:])
    if steep <= flat * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the energy line does not get steeper, so the test shows no preconsolidation stress.",
            hint="Load the sample further, to about 8 times the expected preconsolidation stress.",
        )
    bend = (base_1 - base_2) / (steep - flat)
    if not rows[0][0] <= bend <= rows[-1][0]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the two energy lines cross outside the test.",
            hint="Choose first_points and last_points so that they cover the straight parts before and after the bend.",
        )
    index = -_line([(math.log10(p), e) for p, e in rows[-last:]])[0]
    result = {
        "preconsolidation_stress": bend,
        "compression_index": index,
        "compression_ratio": index / (1.0 + start),
        "total_energy": work,
    }
    if v["cycle"]:
        loop = [(math.log10(row["pressure"]), row["void_ratio"]) for row in v["cycle"]]
        if min(x for x, _ in loop) == max(x for x, _ in loop):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the points of cycle have the same pressure.",
                hint="Give at least two different pressures.",
            )
        again = -_line(loop)[0]
        if again <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: in cycle, the void ratio must fall as the pressure rises.",
                hint="Check the order of pressure and void ratio.",
            )
        result["recompression_index"] = again
        result["recompression_ratio"] = again / (1.0 + start)
        if not 0.05 <= again / index <= 0.25:
            ctx.warn(
                "unusual_ratio",
                f"The recompression index is {100.0 * again / index:.3g} % of the compression index. 10 to 20 % is typical.",
            )
    if v["effective_stress"] is not None:
        result["overconsolidation_ratio"] = bend / v["effective_stress"]
        if bend < v["effective_stress"] * (1.0 - 1e-9):
            ctx.warn(
                "disturbed_or_young",
                "The preconsolidation stress is below the stress in the ground: the sample is disturbed, or the soil still settles under its own weight.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Oedometer test: preconsolidation stress, compression and recompression index",
        version="1.0.0",
        summary="Preconsolidation stress by the strain energy method and the compression, recompression and swelling behaviour from the pressures and void ratios of a consolidation test.",
        keywords=(
            "preconsolidation pressure",
            "find preconsolidation pressure of clay",
            "oedometer test",
            "consolidation test",
            "preconsolidation stress",
            "strain energy method",
            "compression index",
            "recompression index",
            "overconsolidation ratio",
            "固结试验",
            "先期固结压力",
            "压缩指数",
            "回弹指数",
            "再压缩指数",
            "超固结比",
            "e-lgp曲线",
            "IS 2720",
        ),
        inputs=(
            positive("initial_void_ratio", "Void ratio at the start of the test.", "1", "e_0"),
            Param(
                "loading",
                "First loading, one row for each step, after consolidation.",
                kind="table",
                min_rows=4,
                max_rows=60,
                fields=(
                    Param("pressure", "Vertical effective pressure of the step.", unit="kPa", symbol="p", hard_min=0.0),
                    Param("void_ratio", "Void ratio at the end of the step.", unit="1", symbol="e", hard_min=0.0),
                ),
            ),
            Param(
                "cycle",
                "Points of the unloading and reloading loop, for the recompression index.",
                kind="table",
                min_rows=2,
                max_rows=60,
                required=False,
                fields=(
                    Param("pressure", "Vertical effective pressure.", unit="kPa", symbol="p_r", hard_min=0.0),
                    Param("void_ratio", "Void ratio.", unit="1", symbol="e_r", hard_min=0.0),
                ),
            ),
            positive(
                "effective_stress",
                "Vertical effective stress in the ground at the depth of the sample, for the overconsolidation ratio.",
                "kPa",
                "σ_v0",
                False,
            ),
            Param(
                "first_points",
                "Number of first steps that lie on the flat line, before the bend.",
                unit="1",
                symbol="n_1",
                whole=True,
                hard_min=2.0,
            ),
            Param(
                "last_points",
                "Number of last steps that lie on the steep line, after the bend. They also give the compression index.",
                unit="1",
                symbol="n_2",
                whole=True,
                hard_min=2.0,
            ),
        ),
        outputs=(
            Output(
                "preconsolidation_stress", "Preconsolidation stress, where the two energy lines cross.", "kPa", "σ_p"
            ),
            Output("overconsolidation_ratio", "Overconsolidation ratio.", "1", "OCR"),
            Output("compression_index", "Compression index of first loading.", "1", "C_c"),
            Output("compression_ratio", "Modified compression index, for strains.", "1", "C_cε"),
            Output("recompression_index", "Recompression index from the loop.", "1", "C_r"),
            Output("recompression_ratio", "Modified recompression index, for strains.", "1", "C_rε"),
            Output("total_energy", "Work per volume over the whole first loading.", "kPa", "W"),
        ),
        formulas=(
            "W = Σ (p_i + p_f)/2·(ε_f − ε_i), ε = (e_0 − e)/(1 + e_0)",
            "σ_p: W_1(σ_p) = W_2(σ_p), lines through the first n_1 and last n_2 steps",
            "C_c = −Δe/Δlog p over the last n_2 steps, C_cε = C_c/(1 + e_0)",
            "C_r = −Δe/Δlog p over the loop, C_rε = C_r/(1 + e_0)",
            "OCR = σ_p/σ_v0",
        ),
        assumptions=(
            "Each line is the best fit through its steps. Plot the energy first to see where the bend lies.",
            "The unloading loop is left out of the energy.",
            "Pressures are effective pressures at the end of consolidation.",
        ),
        limitations=(
            SCOPE,
            "A disturbed sample gives a stress that is too low and a compression index about 15 to 25 % too low.",
            "Other methods, such as the one of Casagrande, read the bend by eye and give somewhat different values.",
            "The last pressure should be at least 4 times, better 8 times, the preconsolidation stress.",
        ),
        sources=(
            gec5("5.4.2.4 and 5.4.2.5, Table 25", "Strain energy method, compression and recompression index."),
            is2720_15("6.2", "Void ratios and compression index."),
        ),
        related=(
            "mechanical/C-1106",
            "mechanical/C-3105",
            "mechanical/C-1206",
        ),
        formula=_formula,
    )
)
