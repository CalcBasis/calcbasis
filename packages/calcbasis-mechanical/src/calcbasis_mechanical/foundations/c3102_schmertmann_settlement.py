"""mechanical/C-3102 — Settlement of a footing on sand (Schmertmann)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import fhwa_soils, positive, zero

CALC_ID = "mechanical/C-3102"


def _influence(z, start, peak, peak_depth, end):
    """Strain influence factor at a depth: up to the peak, then down to zero."""
    if z <= peak_depth:
        return start + (peak - start) * z / peak_depth
    return max(peak * (end - z) / (end - peak_depth), 0.0)


def _formula(v, ctx):
    b, length = min(v["width"], v["length"]), max(v["width"], v["length"])
    overburden, net = v["overburden"], v["pressure"] - v["overburden"]
    if net <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the footing presses less than the soil that was dug out. There is no net load.",
            hint="pressure is the full pressure at the base; overburden is the soil weight at the same level.",
        )
    along = (min(length / b, 10.0) - 1.0) / 9.0
    start = 0.1 + 0.1 * along
    peak_depth, end = b * (0.5 + 0.5 * along), b * (2.0 + 2.0 * along)
    peak = 0.5 + 0.1 * math.sqrt(net / (overburden + v["soil_unit_weight"] * peak_depth))
    x = 1.25 + 0.5 * along if v["modulus_source"] == "spt_or_cpt" else 1.0
    depth = sum(row["thickness"] for row in v["layers"])
    if depth < end * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the layers end {depth:.4g} m below the base; the diagram reaches {end:.4g} m.",
            hint="Add layers below the base down to this depth.",
        )
    total = z = 0.0
    for row in v["layers"]:
        bottom = min(z + row["thickness"], end)
        if bottom <= z:
            break
        middle = min(max(peak_depth, z), bottom)
        for top, low in ((z, middle), (middle, bottom)):
            if low > top:
                total += (
                    (low - top) * _influence((top + low) / 2.0, start, peak, peak_depth, end) / (x * row["modulus"])
                )
        z = bottom
    c1 = max(1.0 - 0.5 * overburden / net, 0.5)
    c2 = 1.0 + 0.2 * math.log10(v["time"] / 0.1)
    return {
        "settlement": c1 * c2 * net * total,
        "settlement_at_start": c1 * net * total,
        "net_pressure": net,
        "peak_factor": peak,
        "peak_depth": peak_depth,
        "influence_depth": end,
        "embedment_factor": c1,
        "time_factor": c2,
        "modulus_factor": x,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a footing on sand (Schmertmann)",
        version="1.0.0",
        summary="Settlement of a footing on sand from the strain influence diagram of Schmertmann (1978) as in the FHWA manual, with the factors for embedment and time.",
        keywords=(
            "Schmertmann",
            "strain influence factor",
            "sand settlement",
            "creep factor",
            "砂土沉降",
            "应变影响系数",
            "标准贯入",
            "FHWA",
        ),
        inputs=(
            positive("pressure", "Full pressure of the footing on its (effective) area.", "kPa", "p"),
            zero(
                "overburden",
                "Effective weight of the soil at the level of the base.",
                "kPa",
                "p_o",
                "base at the ground surface",
            ),
            positive("width", "Side of the base; for an eccentric load the effective one.", "m", "B_f"),
            positive("length", "Other side of the base.", "m", "L_f"),
            positive(
                "soil_unit_weight",
                "Effective weight of the soil below the base, down to the peak of the diagram.",
                "kN/m**3",
                "γ'",
                hard_max=30.0,
            ),
            Param(
                "layers",
                "Soil layers below the base, from the top down to the end of the diagram.",
                kind="table",
                max_rows=50,
                fields=(
                    positive("thickness", "Thickness of the layer.", "m", "h_i"),
                    positive("modulus", "Elastic modulus of the layer.", "MPa", "E_i"),
                ),
            ),
            Param(
                "modulus_source",
                "Where the moduli come from: blow counts or cone tests, or anything else. It sets the factor X.",
                kind="choice",
                choices=("spt_or_cpt", "other"),
            ),
            positive(
                "time",
                "Time after construction.",
                "year",
                "t",
                False,
                default=0.1,
                default_reason="end of construction, FHWA NHI-06-089, 8.5.1.2",
                hard_max=200.0,
                soft_min=0.1,
                range_reason="the time factor starts at 0.1 years",
            ),
        ),
        outputs=(
            Output("settlement", "Settlement at the given time.", "mm", "S_i"),
            Output("settlement_at_start", "Settlement at the end of construction.", "mm", "S_0"),
            Output("net_pressure", "Pressure above the weight of the soil.", "kPa", "Δp"),
            Output("peak_factor", "Largest strain influence factor.", "1", "I_zp"),
            Output("peak_depth", "Depth of this peak below the base.", "m", "D_IP"),
            Output("influence_depth", "Depth at which the diagram ends.", "m", "D_I"),
            Output("embedment_factor", "Factor for the depth of the base.", "1", "C_1"),
            Output("time_factor", "Factor for the time.", "1", "C_2"),
            Output("modulus_factor", "Factor on the moduli.", "1", "X"),
        ),
        formulas=(
            "Δp = p − p_o, λ = (L_f/B_f − 1)/9 between 0 and 1",
            "I_zB = 0.1 + 0.1·λ, D_IP = B_f·(0.5 + 0.5·λ), D_I = B_f·(2 + 2·λ)",
            "I_zp = 0.5 + 0.1·√(Δp/p_op), p_op = p_o + γ'·D_IP",
            "X = 1.25 + 0.5·λ from blow counts or cone tests, otherwise 1",
            "C_1 = 1 − 0.5·p_o/Δp ≥ 0.5, C_2 = 1 + 0.2·lg(t/0.1)",
            "S_i = C_1·C_2·Δp·Σ h_i·I_z/(X·E_i), S_0 the same with C_2 = 1",
        ),
        assumptions=(
            "The diagram is linear from I_zB at the base to I_zp at D_IP and on to zero at D_I.",
            "A layer that contains the peak is split there.",
        ),
        limitations=(
            SCOPE,
            "For normally loaded sand. Sand that was loaded before settles about half as much.",
            "Not for clay. When a clay layer below also settles, keep the time at 0.1 years here.",
        ),
        sources=(
            fhwa_soils(
                "8.5.1, equations 8-16 to 8-18, Figure 8-21, Table 8-11", "Modified method of Schmertmann (1978)."
            ),
        ),
        related=(
            "mechanical/C-3101",
            "mechanical/C-3001",
            "mechanical/C-2007",
        ),
        formula=_formula,
    )
)
