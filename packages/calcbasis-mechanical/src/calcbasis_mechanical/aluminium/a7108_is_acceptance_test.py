"""mechanical/A-7108 — static and fatigue acceptance tests (IS 8147:1976)."""

from __future__ import annotations

from math import exp, log

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, choice, load, need, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-7108"
LIFE = ((1.0, 5.0), (2.0, 4.2), (3.0, 3.9), (4.0, 3.75), (10.0, 3.5))


def _life_factor(count):
    for (n1, k1), (n2, k2) in zip(LIFE, LIFE[1:], strict=False):
        if count <= n2:
            return k1 + (k2 - k1) * log(count / n1) / log(n2 / n1)
    return LIFE[-1][1]


def _formula(v, ctx):
    out = {}
    if v["test"] == "static":
        missing = v["missing_dead_load"] * (0.9 if v["missing_effect"] == "relieving" else 1.1)
        live, wind = 1.5 * v["live_load"] * v["impact_factor"], 1.25 * v["wind_load"]
        total = live + wind
        if total + missing <= 0.0:
            raise bad("There is no load to apply.", "Enter live_load, wind_load or missing_dead_load.")
        out |= {"added_dead_load": missing, "test_live_load": live, "test_wind_load": wind, "test_load": total}
        out["load_step"] = total / v["steps"]
        if v["steps"] < 5:
            ctx.warn("few_steps", "The code asks for at least five about equal load steps.")
        if v["deflection"] is not None:
            left = need(v, "residual_deflection", "The recovery")
            if left > v["deflection"]:
                raise bad("The deflection left is larger than the one under load.", "Check the two deflections.")
            out["recovery"] = 100.0 * (1.0 - left / v["deflection"])
            if out["recovery"] < 95.0 * (1.0 - EPS):
                ctx.warn("recovery", "Less than 95 % of the deflection went back. Repeat the test.")
    else:
        factor = _life_factor(need(v, "specimens", "A fatigue test"))
        life = need(v, "service_life", "A fatigue test")
        share = 0.5 if v["test"] == "fail_safe" else 1.0
        out |= {"life_factor": factor, "required_life": factor * life}
        if share < 1.0:
            out["crack_life"] = share * factor * life
        if v["lives"] is not None:
            mean = exp(sum(log(row["test_life"]) for row in v["lives"]) / len(v["lives"]))
            out |= {"mean_life": mean, "utilization": factor * life / mean}
            if out["utilization"] > 1.0 + EPS:
                ctx.warn("limit_exceeded", "The mean life in the tests is too short.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Acceptance tests of aluminium structures, load and life (IS 8147)",
        version="1.0.0",
        summary=(
            "Test loads, load steps and recovery for a static test of an aluminium structure, and the life "
            "that fatigue tests must reach, by IS 8147."
        ),
        keywords=(
            "IS 8147 acceptance test load",
            "aluminium structure static test 1.5 live load recovery",
            "fatigue test life factor number of specimens",
            "铝合金 印标 验收试验 荷载",
            "铝合金 IS 8147 疲劳试验 寿命系数",
        ),
        inputs=(
            choice(
                "test",
                (
                    "static, safe_life (fatigue test until failure), or fail_safe (fatigue cracks are found by "
                    "inspection in time)."
                ),
                "static",
                "safe_life",
                "fail_safe",
            ),
            load(
                "live_load",
                "Live load of the combination without wind.",
                "kN",
                "Q",
                default=0.0,
                default_reason="No such load.",
            ),
            Param(
                "impact_factor",
                "Factor for the impact of moving loads.",
                unit="1",
                symbol="φ",
                hard_min=1.0,
                hard_max=3.0,
                default=1.0,
                default_reason="Loads that do not move.",
            ),
            load("wind_load", "Wind load of the combination.", "kN", "W", default=0.0, default_reason="No wind."),
            load(
                "missing_dead_load",
                "Weight of parts that are missing in the test.",
                "kN",
                "G",
                default=0.0,
                default_reason="The structure is complete.",
            ),
            choice(
                "missing_effect",
                "adding if this weight acts with the live load, relieving if it acts against it.",
                "adding",
                "relieving",
                default="adding",
                default_reason="Dead load mostly adds to the live load.",
            ),
            Param(
                "steps",
                "Number of load steps.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1,
                hard_max=100,
                default=5,
                default_reason="Smallest number in the code.",
            ),
            load("deflection", "Deflection under the test load.", "mm", "δ", required=False),
            load(
                "residual_deflection",
                "Deflection left 15 minutes after removing the load.",
                "mm",
                "δ_r",
                required=False,
            ),
            positive("service_life", "Planned number of load repetitions in service.", "1", "N", required=False),
            Param(
                "specimens",
                ("Effective number of specimens agreed with the engineer; symmetric details can count more than once."),
                unit="1",
                symbol="n_s",
                hard_min=1.0,
                hard_max=10.0,
                required=False,
            ),
            Param(
                "lives",
                "Lives reached in the tests.",
                kind="table",
                symbol="i",
                required=False,
                max_rows=50,
                fields=(positive("test_life", "Repetitions to failure.", "1", "N_i"),),
            ),
        ),
        outputs=(
            Output("test_load", "Live and wind load to apply.", "kN", "P_t"),
            Output("test_live_load", "Live load in the test.", "kN", "Q_t"),
            Output("test_wind_load", "Wind load in the test.", "kN", "W_t"),
            Output("added_dead_load", "Dead load to add for missing parts.", "kN", "G_t"),
            Output("load_step", "Load per step.", "kN", "ΔP"),
            Output("recovery", "Share of the deflection that went back.", "percent", "ρ"),
            Output("life_factor", "Factor on the service life.", "1", "k"),
            Output("required_life", "Life that the mean of the tests must reach.", "1", "N_req"),
            Output("crack_life", "Life before significant cracks, fail_safe.", "1", "N_c"),
            Output("mean_life", "Geometric mean of the test lives.", "1", "N_m"),
            Output("utilization", "Required over mean life; at most 1.", "1", "U"),
        ),
        formulas=(
            "Q_t = 1.5·φ·Q, W_t = 1.25·W, P_t = Q_t + W_t",
            "G_t = 1.1·G, or 0.9·G if it relieves",
            "ΔP = P_t/n, n ≥ 5",
            "ρ = 1 − δ_r/δ ≥ 95 %",
            "k = 5.0, 4.2, 3.9, 3.75, 3.5 for 1, 2, 3, 4, 10 specimens",
            "between them: straight line over log n_s",
            "N_req = k·N, N_c = N_req/2",
            "N_m = (N_1·N_2·…)^(1/m), U = N_req/N_m",
        ),
        assumptions=(("Live and wind load act in the same direction here; apply each combination that can govern."),),
        limitations=(
            IS_NOTE,
            ("The code gives the life factor only for the listed numbers; the line between them is an addition."),
            (
                "A fail-safe structure must also keep its static strength while a crack grows for three "
                "inspection periods."
            ),
            "Repeat a static test with less than 95 % recovery; the second test must reach 95 %.",
        ),
        sources=(is8147("11.2 and 11.3", "Acceptance tests."),),
        related=(
            "mechanical/A-7107",
            "mechanical/A-7106",
        ),
        formula=_formula,
    )
)
