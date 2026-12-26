"""mechanical/Y-6302 — compaction curve of a powder (Heckel)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HECKEL, POWDER_REVIEW, scope_error

CALC_ID = "mechanical/Y-6302"


def _formula(v, ctx):
    solid = v["solid_density"]
    for name in (r["density"] for r in v["samples"]):
        if name >= solid:
            raise scope_error(CALC_ID, "a sample is as dense as the solid metal.", "Check density and solid_density.")
    xs = [r["pressure"] for r in v["samples"]]
    ys = [-math.log1p(-r["density"] / solid) for r in v["samples"]]
    mean_x, mean_y = math.fsum(xs) / len(xs), math.fsum(ys) / len(ys)
    sxx = math.fsum((x - mean_x) ** 2 for x in xs)
    if sxx <= 1e-18 * mean_x**2:
        raise scope_error(CALC_ID, "all samples have the same pressure.", "Give samples at different pressures.")
    sxy = math.fsum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True))
    syy = math.fsum((y - mean_y) ** 2 for y in ys)
    slope = sxy / sxx
    if slope <= 0.0:
        raise scope_error(CALC_ID, "the density does not grow with the pressure.", "Check the samples.")
    start = mean_y - slope * mean_x
    out = {
        "slope": 1000.0 * slope,
        "intercept": start,
        "yield_pressure": 1.0 / slope,
        "correlation": sxy**2 / (sxx * syy),
    }
    looked = []
    if v["pressure"] is not None:
        open_share = math.exp(-slope * v["pressure"] - start)
        if open_share > 1.0:
            raise scope_error(CALC_ID, "the line gives no density at this pressure.", "Stay near the samples.")
        out |= {"density_at_pressure": solid * (1.0 - open_share), "porosity_at_pressure": 100.0 * open_share}
        looked.append(v["pressure"])
    if v["wanted_density"] is not None:
        if v["wanted_density"] >= solid:
            raise scope_error(CALC_ID, "no pressure closes all pores.", "Ask for a density below the solid metal.")
        press = (-math.log1p(-v["wanted_density"] / solid) - start) / slope
        if press <= 0.0:
            raise scope_error(CALC_ID, "the powder is denser than this without pressure.", "Stay near the samples.")
        out["pressure_for_density"] = press
        looked.append(press)
    if any(p < min(xs) * (1.0 - 1e-9) or p > max(xs) * (1.0 + 1e-9) for p in looked):
        ctx.warn("outside_samples", "The value lies outside the pressures of the samples: press one more sample there.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compaction curve of a powder (Heckel)",
        version="1.0.0",
        summary="Heckel constants of a powder from two or more pressed samples, and the density at a pressure or the pressure for a density.",
        keywords=(
            "Heckel equation",
            "powder compaction",
            "green density",
            "compaction pressure",
            "压制压力",
            "压坯密度",
            "压缩性",
            "粉末压制",
        ),
        inputs=(
            Param(
                "samples",
                "Pressed samples.",
                kind="table",
                fields=(
                    Param(
                        "pressure",
                        "Pressing pressure.",
                        unit="MPa",
                        symbol="p_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "density",
                        "Density of the compact.",
                        unit="g/cm**3",
                        symbol="ρ_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=2,
                max_rows=50,
            ),
            Param(
                "solid_density",
                "Density of the metal without pores.",
                unit="g/cm**3",
                symbol="ρ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure",
                "Pressure to look up.",
                unit="MPa",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_density",
                "Density to look up.",
                unit="g/cm**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("slope", "Slope of the line.", "1/GPa", "k_H"),
            Output("intercept", "Intercept of the line.", "1", "A_H"),
            Output("yield_pressure", "Mean yield pressure, one over the slope.", "MPa", "p_y"),
            Output("correlation", "Square of the correlation of the line.", "1", "R_2"),
            Output("density_at_pressure", "Density at the pressure.", "g/cm**3", "ρ_p"),
            Output("porosity_at_pressure", "Porosity at the pressure.", "percent", "φ_p"),
            Output("pressure_for_density", "Pressure for the density.", "MPa", "p_ρ"),
        ),
        formulas=(
            "ln(1/(1 − ρ/ρ_s)) = k_H·p + A_H",
            "p_y = 1/k_H",
            "ρ_p = ρ_s·(1 − exp(−k_H·p − A_H))",
        ),
        assumptions=("The rate at which pores close with pressure is in proportion to the pores that are left.",),
        limitations=(
            "At low pressure the grains only slide together, and near full density the curve bends off: use samples from the pressures of production.",
            "The line holds for one powder, one lubricant and one shape.",
        ),
        sources=(
            HECKEL,
            POWDER_REVIEW,
        ),
        related=(
            "mechanical/Y-6301",
            "mechanical/Y-6304",
            "mechanical/Y-6303",
        ),
        formula=_formula,
    )
)
