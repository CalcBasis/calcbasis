"""mechanical/F-3120 — strength of the sleeves of a telescopic cylinder."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-3120"


def _formula(v, ctx):
    p = v["pressure"] / 10.0
    rows = v["sleeves"]
    worst = None
    before = None
    for number, row in enumerate(rows, start=1):
        do, di = row["outer_diameter"], row["inner_diameter"]
        if di >= do or (before is not None and do > before):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: sleeve {number} does not fit. No result is returned.",
                hint="Start with the outer tube; each sleeve must have a wall and fit inside the one before.",
            )
        before = di
        square = do**2 - di**2
        hoop = p * (do**2 + di**2) / square
        pull = max(0.0, v["impact_factor"] * p * math.pi * di**2 / 4.0 - 1000.0 * v["load"])
        axial = pull / (math.pi * square / 4.0)
        mises = math.sqrt(((hoop + p) ** 2 + (hoop - axial) ** 2 + (axial + p) ** 2) / 2.0)
        if worst is None or mises > worst["equivalent_stress"]:
            worst = {
                "equivalent_stress": mises,
                "governing_sleeve": number,
                "hoop_stress": hoop,
                "axial_stress": axial,
                "stop_force": pull / 1000.0,
                "bore_growth": di * (hoop - 0.3 * (axial - p)) / v["elastic_modulus"],
            }
    worst["safety"] = v["yield_strength"] / worst["equivalent_stress"]
    if worst["safety"] < 1.0:
        ctx.warn("yields", "The weakest sleeve yields at this pressure.")
    return worst


register(
    Calculation(
        id=CALC_ID,
        name="Telescopic cylinder: strength of the sleeves at full extension",
        version="1.0.0",
        summary=(
            "Stress in every sleeve of a telescopic cylinder at full extension: the hoop stress from the pressure "
            "inside and the pull when the next stage runs against its stop ring, combined after von Mises, with "
            "the weakest sleeve and its safety."
        ),
        keywords=(
            "telescopic cylinder sleeve strength",
            "telescopic cylinder wall stress",
            "stage tube stress",
            "multi-stage cylinder strength",
            "stop ring force telescopic cylinder",
            "多级缸套筒强度",
            "伸缩缸壁厚",
            "套筒缸强度",
            "多级液压缸 限位力",
            "伸缩套筒应力",
        ),
        inputs=(
            Param(
                "sleeves",
                "Tubes that carry pressure inside, from the outer tube to the last hollow stage.",
                kind="table",
                fields=(
                    positive("outer_diameter", "Outer diameter of the tube.", "mm", "D_i"),
                    positive("inner_diameter", "Bore of the tube, on which the next stage seals.", "mm", "d_i"),
                ),
                min_rows=1,
                max_rows=10,
            ),
            positive(
                "pressure",
                "Largest pressure, at the end of the stroke that of the relief valve.",
                "bar",
                "p",
                hard_max=5000.0,
            ),
            positive("yield_strength", "Yield strength of the tubes.", "MPa", "R_e"),
            Param(
                "load",
                "Load that still pushes back when the stage runs against its stop.",
                unit="kN",
                symbol="F_L",
                required=False,
                default=0.0,
                default_reason="no load, the worst case",
                hard_min=0.0,
            ),
            Param(
                "impact_factor",
                "Factor for running against the stop with speed.",
                symbol="k_s",
                required=False,
                default=1.0,
                default_reason="slow stop",
                hard_min=1.0,
                hard_max=10.0,
            ),
            positive(
                "elastic_modulus",
                "Modulus of elasticity, for the widening of the bore.",
                "MPa",
                "E",
                required=False,
                default=206000.0,
                default_reason="steel",
            ),
        ),
        outputs=(
            Output("equivalent_stress", "Largest von Mises stress, at the bore of the weakest sleeve.", "MPa", "σ_v"),
            Output("governing_sleeve", "Number of that sleeve in the table.", "1", "i"),
            Output("hoop_stress", "Hoop stress there.", "MPa", "σ_t"),
            Output("axial_stress", "Tension along that sleeve from the stop.", "MPa", "σ_a"),
            Output("stop_force", "Force on the stop ring of that sleeve.", "kN", "F_s"),
            Output("safety", "Yield strength over the largest stress.", "1", "S"),
            Output("bore_growth", "Widening of its bore, which opens the seal gap.", "mm", "Δd"),
        ),
        formulas=(
            "σ_t = p·(D_i² + d_i²)/(D_i² − d_i²), σ_r = −p",
            "F_s = max(0, k_s·p·π·d_i²/4 − F_L)",
            "σ_a = 4·F_s/[π·(D_i² − d_i²)]",
            "σ_v = √{[(σ_t − σ_r)² + (σ_t − σ_a)² + (σ_a − σ_r)²]/2}, i: the sleeve with the largest σ_v",
            "S = R_e/σ_v",
            "Δd = d_i·[σ_t − 0.3·(σ_a + σ_r)]/E",
        ),
        assumptions=(
            ("All stages are extended, so that no oil pressure acts on the outside of the sleeves."),
            ("The stop ring takes the whole force of the next stage, less the load."),
            ("The tubes are long; the ends do not stiffen them."),
        ),
        limitations=(
            (
                "The grooves for stop rings, guides and seals weaken the wall: check that section with "
                "mechanical/F-3112 or mechanical/F-3111."
            ),
            ("Side loads and buckling of the extended cylinder are not included."),
            ("While a stage is still inside, the oil around it presses from outside; thin sleeves can also collapse."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-3011",
            "mechanical/F-3102",
            "mechanical/F-3105",
            "mechanical/F-3112",
        ),
        formula=_formula,
    )
)
