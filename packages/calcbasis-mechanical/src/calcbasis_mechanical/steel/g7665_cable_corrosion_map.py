"""mechanical/G-7665 — wires per ring and corrosion stage of a parallel wire suspension cable, after FHWA-IF-11-045, chapter 3."""

from __future__ import annotations

from math import ceil, pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7665"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_STAGES = ("stage_1", "stage_2", "stage_3", "stage_4")


def _formula(v, ctx):
    wires = v["wires"]
    rings = ceil(sqrt(wires / pi) + 0.5 - 1e-9)
    per_step = 2.0 * (wires - 1.0) / (rings * (rings + 1.0))
    totals = dict.fromkeys(_STAGES, 0.0)
    previous = 0
    for number, row in enumerate(v["observations"], 1):
        last = int(row["last_ring"])
        seen = sum(row[name] for name in _STAGES)
        if last <= previous or last > rings + 1 or seen == 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: row {number} of the observations does not fit the cable. No result is returned.",
                hint=f"last_ring counts from the surface, rises from row to row and ends at {rings}. Every row needs observed wires.",
            )
        # ring d from the surface lies rings + 1 - d steps from the center
        steps = sum(rings + 1 - d for d in range(previous + 1, last + 1))
        count = steps * per_step + (1.0 if last >= rings else 0.0)
        for name in _STAGES:
            totals[name] += count * row[name] / seen
        previous = last
        if last >= rings and number < len(v["observations"]):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: rows follow after the center of the cable. No result is returned.",
                hint=f"The cable has {rings} rings around the center wire.",
            )
    if previous < rings:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the observations end before the center of the cable. No result is returned.",
            hint=f"Let the last row reach ring {rings}.",
        )
    out = {"rings": float(rings), "outer_ring_wires": per_step * rings}
    for name in _STAGES:
        out[f"{name}_wires"] = totals[name]
    out["stage_3_share"] = totals["stage_3"] / wires
    out["stage_4_share"] = totals["stage_4"] / wires
    outer, depth = v["broken_outer"], v["broken_depth"]
    if outer is not None and depth is not None:
        out["broken_wires"] = float(ceil(outer * depth / 2.0 - 1e-9))
        if outer > out["outer_ring_wires"]:
            ctx.warn("too_many_broken", "More broken wires are entered than the outer ring holds.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Corrosion map of a suspension bridge cable: wires per corrosion stage",
        version="1.0.0",
        summary="Number of rings, wires in each corrosion stage and broken wires of a parallel wire cable from the observations in the wedge openings.",
        keywords=(
            "suspension bridge cable inspection corrosion stage wires",
            "number of rings in parallel wire cable",
            "wedge opening corrosion map",
            "broken wires in cable outer ring",
            "悬索桥 主缆 检查 腐蚀等级",
            "主缆 钢丝 圈数 腐蚀分布",
            "平行钢丝 断丝 数量 估算",
        ),
        inputs=(
            Param(
                "wires", "Number of wires in the cable.", unit="1", symbol="N", whole=True, hard_max=100000.0, **_POS
            ),
            Param(
                "observations",
                "One row for each group of rings with the same observations, from the surface to the center.",
                kind="table",
                symbol="n_o",
                fields=(
                    Param(
                        "last_ring",
                        "Last ring of the group, counted from the surface.",
                        unit="1",
                        symbol="d",
                        whole=True,
                        **_POS,
                    ),
                    Param("stage_1", "Observed half sectors in stage 1.", unit="1", symbol="o_1", hard_min=0.0),
                    Param("stage_2", "Observed half sectors in stage 2.", unit="1", symbol="o_2", hard_min=0.0),
                    Param("stage_3", "Observed half sectors in stage 3.", unit="1", symbol="o_3", hard_min=0.0),
                    Param("stage_4", "Observed half sectors in stage 4.", unit="1", symbol="o_4", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=200,
            ),
            Param(
                "broken_outer",
                "Broken wires found in the outer ring.",
                unit="1",
                symbol="n_b1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "broken_depth",
                "First ring from the surface without broken wires.",
                unit="1",
                symbol="d_0",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("stage_1_wires", "Wires in stage 1.", "1", "N_s1"),
            Output("stage_2_wires", "Wires in stage 2.", "1", "N_s2"),
            Output("stage_3_wires", "Wires in stage 3.", "1", "N_s3"),
            Output("stage_4_wires", "Wires in stage 4.", "1", "N_s4"),
            Output("broken_wires", "Broken wires in the panel, rounded up.", "1", "n_b"),
            Output("rings", "Rings around the center wire.", "1", "X"),
            Output("stage_3_share", "Share of stage 3.", "1", "p_s3"),
            Output("stage_4_share", "Share of stage 4.", "1", "p_s4"),
            Output("outer_ring_wires", "Wires in the outer ring.", "1", "n_X", intermediate=True),
        ),
        formulas=(
            "X = √(N/π) + 0.5, rounded up",
            "n_x = 2·x·(N − 1)/(X·(X + 1)); x = X + 1 − d",
            "N_sk = Σ n_x·o_k/(o_1 + o_2 + o_3 + o_4)",
            "p_sk = N_sk/N",
            "n_b = n_b1·d_0/2, rounded up",
        ),
        assumptions=(
            "The wires lie in concentric rings around one center wire.",
            "All half sectors have the same width. An observed wire stands for all wires of its half sector at that depth.",
        ),
        limitations=(
            "Stages: 1 is spotty zinc oxidation, 2 is zinc oxidation on the whole surface, 3 is rust on up to 30 % of the surface, 4 is rust on more.",
            "The count of broken wires holds for breaks near the surface. Breaks inside the cable stand for whole half sectors.",
            "The result is as good as the number of wedge openings and panels.",
            "The primer summarizes NCHRP Report 534 (2004). Use the full report and an experienced team for a real cable.",
        ),
        sources=(
            fhwa(
                "suspension_cables",
                "3.1 and 7.1 to 7.2",
                "Equations 4.3.1.1-1 to 4.3.3.2-1 as printed, with Tables 7-1 to 7-3.",
            ),
        ),
        related=(
            "mechanical/G-7666",
            "mechanical/G-7667",
            "mechanical/G-9502",
        ),
        formula=_formula,
    )
)
