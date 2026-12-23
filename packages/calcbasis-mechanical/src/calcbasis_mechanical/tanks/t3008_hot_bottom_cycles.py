"""mechanical/T-3008 — cycles that the bottom corner of a hot tank can take (API 650, M.4)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, GRAVITY_INPUT, OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-3008"
CONCENTRATION = {"fillet_or_lap": 4.0, "butt_annular_tested": 2.0}
FOUNDATION = {"earth": 2.0, "ringwall": 4.0}
ENOUGH = 1300.0


def _formula(v, ctx):
    d, h, g, c = v["diameter"], v["level_change"], v["specific_gravity"], v["restraint_factor"]
    t, tb, hot, fy = v["shell_thickness"], v["annular_thickness"], v["temperature_difference"], v["yield_strength"]
    k, b = CONCENTRATION[v["bottom_weld"]], FOUNDATION[v["foundation"]]
    if t < tb:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the formula needs a shell at least as thick as the annular plate.",
            hint="Use a thinner annular plate or a thicker bottom course.",
        )
    dt = d * t
    head = 58.0 * h * g / math.sqrt(dt)
    heat = 26.2 * c * hot * math.sqrt(t) / d**1.5
    relief = 4.8 * b * fy * tb**2 / dt**1.5
    bracket = head + heat - relief - g
    if bracket <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: level and temperature change too little for the assumptions of the formula.",
            hint="API 650, M.4.2 gives no cycle life in this case. The corner does not yield as the formula assumes.",
        )
    stress = 0.028 * d**2 * tb**0.25 / t * bracket
    life = (9.7e3 / (k * stress)) ** 2.44
    mild = hot <= 220.0 and k <= 2.0 and c <= 0.5
    # Condition b: heated head in feet >= 0.3·√(D·t) with D in feet and t in inches.
    needed_head = 0.3 * math.sqrt(d / 0.3048 * t / 25.4) * 0.3048
    result = {
        "allowed_cycles": life,
        "stress_amplitude": stress,
        "concentration_factor": k,
        "foundation_factor": b,
        "head_term": head,
        "heat_term": heat,
        "relief_term": relief,
        "not_controlling": 1.0 if life >= ENOUGH else 0.0,
        "check_not_needed": 1.0 if mild else 0.0,
        "steady_head": needed_head,
    }
    if v["planned_cycles"] is not None:
        result["utilization"] = 100.0 * v["planned_cycles"] / life
        if v["planned_cycles"] > life * (1.0 + 1e-9) and not mild:
            ctx.warn("too_many_cycles", f"The corner is good for {life:.0f} cycles by this method.")
    if d > 30.0 and v["bottom_weld"] == "fillet_or_lap":
        ctx.warn("annular_plates", "Hot tanks above 30 m in diameter need butt-welded annular plates (M.4.1).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 Appendix M cycle life of a hot tank bottom",
        version="1.0.0",
        summary="Number of filling and heating cycles that the joint between shell and bottom of a hot storage tank can take, by the simplified method of API 650, M.4.2.",
        keywords=(
            "API 650 M.4.2",
            "hot tank bottom cycle life",
            "elevated temperature tank shell to bottom junction",
            "asphalt tank heating cycles fatigue",
            "Karcher annular plate stress",
            "高温储罐底角疲劳",
            "储罐升温循环次数",
            "罐壁与罐底连接循环寿命",
        ),
        inputs=(
            DIAMETER,
            positive("shell_thickness", "Nominal thickness of the bottom shell course.", "mm", "t"),
            positive("annular_thickness", "Nominal thickness of the annular plate.", "mm", "t_b"),
            positive("level_change", "Difference between the full and the low level.", "m", "H"),
            GRAVITY_INPUT,
            positive(
                "temperature_difference",
                "Highest design temperature minus lowest air temperature.",
                "delta_degC",
                "T",
                hard_max=300.0,
            ),
            positive("yield_strength", "Yield strength of the annular plate at the design temperature.", "MPa", "S_y"),
            Param(
                "bottom_weld",
                "Corner weld: fillet welds and lap-welded plates, or butt-welded annular plates with full magnetic particle tests.",
                kind="choice",
                choices=tuple(CONCENTRATION),
            ),
            Param(
                "foundation",
                "Tank on an earth foundation, without or with a concrete ringwall.",
                kind="choice",
                choices=tuple(FOUNDATION),
            ),
            Param(
                "restraint_factor",
                "Share of the free heat expansion that is held back.",
                symbol="C",
                default=0.85,
                default_reason="API 650, M.4.2 where the purchaser gives no value",
                hard_min=0.25,
                hard_max=1.0,
            ),
            positive(
                "planned_cycles", "Cycles that are planned for the life of the tank.", None, "N_p", required=False
            ),
        ),
        outputs=(
            Output("allowed_cycles", "Cycles that the corner can take.", "1", "N"),
            Output("utilization", "Planned over allowed cycles.", "percent", "η"),
            Output("stress_amplitude", "Half of the stress range in the annular plate.", "MPa", "S"),
            Output("concentration_factor", "Stress concentration factor of the weld.", "1", "K"),
            Output("foundation_factor", "Foundation factor.", "1", "B"),
            Output("head_term", "Part from the liquid.", "1", "a_H"),
            Output("heat_term", "Part from the heating.", "1", "a_T"),
            Output("relief_term", "Part from the strength of the plate.", "1", "a_b"),
            Output("not_controlling", "1 if N is at least 1300, so that cycles do not matter.", "1", "i_1"),
            Output("check_not_needed", "1 if T ≤ 220 K, K ≤ 2 and C ≤ 0.5, so that no check is asked for.", "1", "i_2"),
            Output("steady_head", "Hot level that also frees from the check if it stays in the tank.", "m", "H_s"),
        ),
        formulas=(
            "a_H = 58·H·G/√(D·t), a_T = 26.2·C·T·√t/D^1.5, a_b = 4.8·B·S_y·t_b²/(D·t)^1.5",
            "S = 0.028·D²·t_b^0.25/t·(a_H + a_T − a_b − G), which must be above 0",
            "N = (9700/(K·S))^2.44, η = N_p/N; D and H in m, t and t_b in mm, S in MPa",
            "K = 4 for fillet welds and lap-welded plates, 2 for butt-welded annular plates with tested corner welds; B = 2 on earth, 4 with a ringwall",
            "H_s = 0.3·√(D·t) with H_s and D in ft and t in in",
        ),
        assumptions=(
            "Level and temperature change together in each cycle.",
            "The whole corner works at one temperature. Uneven heating is not covered.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "API 650 offers this as a recommended practice, not as a rule. It contains its own safety margin.",
            "The hot level H_s frees from the check only if T ≤ 260 K, K ≤ 4 and the tank cools down about once a year.",
            "Corrosion of the annular plate is not included. Use the corroded thickness to see its effect.",
        ),
        sources=(
            api650(
                "Appendix M, M.4.1 and M.4.2",
                "Formulas in SI units; the version in US units serves as a cross-check in the cases.",
            ),
        ),
        related=("mechanical/T-2007", "mechanical/T-3001", "mechanical/T-7010"),
        formula=_formula,
    )
)
