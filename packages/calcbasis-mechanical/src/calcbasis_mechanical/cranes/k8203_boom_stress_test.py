"""mechanical/K-8203 — strain gauge test of a boom crane, SAE J1063."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import optional_zero, positive

CALC_ID = "mechanical/K-8203"

MARGIN = {"uniform": 1.5, "concentrated": 1.1, "column": 1.6}


def _formula(v, ctx):
    young, strength = v["elastic_modulus"] * 1000.0, v["yield_strength"]
    dead = [young * r["dead_strain"] * 1e-6 for r in v["gauges"]]
    live = [young * r["live_strain"] * 1e-6 for r in v["gauges"]]
    whole = [d if abs(d) > abs(d + x) else d + x for d, x in zip(dead, live, strict=True)]
    worst = max(whole, key=abs)
    if worst == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: all strains are 0.",
            hint="Enter the change of each gauge reading, in units of 1e-6.",
        )
    need = MARGIN[v["area_class"]]
    out = {"largest_stress": worst, "dead_stress": max(dead, key=abs), "live_stress": max(live, key=abs)}
    if v["area_class"] == "column":
        if v["slenderness"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a column needs its slenderness.",
                hint="Enter K·L/r for the plane in which the member is weakest.",
            )
        mean = -sum(whole) / len(whole)
        if mean <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the member is in tension.",
                hint="Compression strains are negative. Use uniform for a member in tension.",
            )
        peak = -min(whole)
        hidden = v["residual_stress"]
        if hidden >= strength:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the residual stress is above the yield strength.",
                hint="Take half of the yield strength if you do not know the residual stress.",
            )
        linear = strength - hidden
        elastic = math.pi**2 * young / v["slenderness"] ** 2
        critical = elastic if elastic <= linear else strength - linear * hidden / elastic
        margin = 1.0 / (mean / critical + (peak - mean) / strength)
        out |= {"mean_stress": mean, "peak_stress": peak, "critical_stress": critical}
    else:
        margin = strength / abs(worst)
    out |= {"margin": margin, "needed_margin": need, "utilization": 100.0 * need / margin}
    if margin < need * (1.0 - 1e-9):
        ctx.warn("margin_too_small", "The strength margin is below the smallest one of the standard.")
    out["return_limit"] = 0.03 * strength / young * 1e6
    if v["return_deviation"] > out["return_limit"]:
        ctx.warn("no_return", "The gauge does not return to its dead load reading. Find the cause and repeat the test.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strain gauge test of a boom crane (SAE J1063)",
        version="1.0.0",
        summary="Stress from strain gauge readings under dead and live load, the strength margin for uniform, concentrated and buckling areas, and the critical stress of a column, by SAE J1063.",
        keywords=(
            "SAE J1063 strain gauge crane boom test",
            "strength margin crane boom test",
            "critical buckling stress crane test column",
            "crane structure stress test evaluation",
            "起重机 臂架 应力测试 应变片",
            "结构应力试验 强度裕度",
            "SAE J1063 臂架 结构试验",
        ),
        inputs=(
            Param(
                "area_class",
                "Large area with even stress (class I), small area with a stress peak (class II), or a member that can buckle (class III).",
                kind="choice",
                choices=("uniform", "concentrated", "column"),
            ),
            Param(
                "gauges",
                "Gauges at one place. For a column take all gauges around one section.",
                kind="table",
                min_rows=1,
                max_rows=12,
                fields=(
                    Param(
                        "dead_strain",
                        "Reading with dead load less the zero reading, in units of 1e-6. Tension is positive.",
                        unit="1",
                        symbol="ε_1",
                    ),
                    Param(
                        "live_strain",
                        "Reading with live load less the dead load reading, in units of 1e-6.",
                        unit="1",
                        symbol="ε_2",
                    ),
                ),
            ),
            positive("yield_strength", "Smallest yield strength of the steel.", "MPa", "S_y"),
            positive(
                "slenderness", "K·L/r of the column. K is 1 for chords.", "1", "λ", required=False, hard_max=250.0
            ),
            positive(
                "residual_stress",
                "Largest residual stress in compression.",
                "MPa",
                "S_RC",
                default=103.0,
                default_reason="rolled or stress relieved steel, clause 8.3.2",
            ),
            optional_zero(
                "return_deviation",
                "Difference to the dead load reading after the load is gone, in units of 1e-6.",
                "1",
                "Δε",
                "full return",
            ),
            positive(
                "elastic_modulus",
                "Elastic modulus.",
                "GPa",
                "E",
                default=207.0,
                default_reason="structural steel, table 3",
            ),
        ),
        outputs=(
            Output("margin", "Strength margin.", "1", "n"),
            Output("needed_margin", "Smallest margin for rated loads.", "1", "n_0"),
            Output("utilization", "Needed margin in percent of the real one.", "percent", "η"),
            Output("largest_stress", "Resultant stress with the largest value. Compression is negative.", "MPa", "S_r"),
            Output("dead_stress", "Largest stress from dead load.", "MPa", "S_1"),
            Output("live_stress", "Largest stress from live load.", "MPa", "S_2"),
            Output("mean_stress", "Mean compression of the column.", "MPa", "S_ra"),
            Output("peak_stress", "Largest compression of the column.", "MPa", "S_rm"),
            Output("critical_stress", "Critical buckling stress.", "MPa", "S_cr"),
            Output("return_limit", "Largest difference after the load is gone, in units of 1e-6.", "1", "Δε_max"),
        ),
        formulas=(
            "S_1 = E·ε_1, S_2 = E·ε_2, S_r = S_1 or S_1 + S_2, whichever is larger",
            "class I and II: n = S_y/|S_r|, n_0 = 1.5 (class I), 1.1 (class II)",
            "class III: n = 1/[S_ra/S_cr + (S_rm − S_ra)/S_y], n_0 = 1.6",
            "S_p = S_y − S_RC, S_e = π²·E/λ²",
            "S_cr = S_e for S_e ≤ S_p, S_cr = S_y − S_p·(S_y − S_p)/S_e for S_e > S_p",
            "Δε_max = 0.03·S_y/E, η = n_0/n",
        ),
        assumptions=(
            "Each gauge lies along the main stress, so one strain gives the stress.",
            "The gauges of a column sit evenly about its centre, so their mean is the mean stress.",
        ),
        limitations=(
            "For stress in two directions use a rosette and the page for strain gauges, then compare with the yield strength.",
            "The column formula is for judging tests, not for design.",
            "For steel that is not listed in the standard, take half of the yield strength as residual stress.",
            "Thin plates that may wrinkle (class IV) and the overload test are judged by looking and by the return of the reading.",
        ),
        sources=(
            Source(
                title="SAE J1063 NOV93, Cantilevered boom crane structures: Method of test",
                publisher="SAE International",
                license_status="method_cited",
                year=1993,
                section="clauses 2.2, 7.4.4 and 8",
                url="https://law.resource.org/pub/us/cfr/ibr/005/sae.j1063.1993.pdf",
                note="Stresses from readings, strength margins, column formula and modulus.",
            ),
        ),
        related=(
            "mechanical/K-8204",
            "mechanical/K-8201",
            "mechanical/K-4001",
            "mechanical/K-2401",
        ),
        formula=_formula,
    )
)
