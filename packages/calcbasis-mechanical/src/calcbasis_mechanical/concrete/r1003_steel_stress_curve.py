"""mechanical/R-1003 — Stress-strain curve of bars, first and repeated loading (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    SCOPE,
    gb50010,
)
from ._prestress import signed

CALC_ID = "mechanical/R-1003"


def _curve(strain, v, first, harden):
    """Stress and slope on the curve of the first loading, strain as a plain number."""
    strength, last = v["yield_strength"], v["peak_strain"] / 100.0
    if strain <= strength / v["modulus"]:
        return v["modulus"] * strain, v["modulus"]
    if strain > last * (1.0 + 1e-12):
        return 0.0, 0.0
    if strain <= first:
        return strength, 0.0
    return strength + harden * (strain - first), harden


def _formula(v, ctx):
    strength, top, modulus = v["yield_strength"], v["ultimate_strength"], v["modulus"]
    if top < strength:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: ultimate_strength is below yield_strength.",
            hint="Give both as design, characteristic or mean values.",
        )
    elastic, last, strain = strength / modulus, v["peak_strain"] / 100.0, v["strain"] / 100.0
    first = elastic
    if v["kind"] == "yield_plateau":
        if v["hardening_strain"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a bar with a yield plateau needs hardening_strain.",
                hint="Strain at the end of the plateau, from a test.",
            )
        first = v["hardening_strain"] / 100.0
    elif v["hardening_strain"] is not None:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: a bar without a plateau has no hardening_strain.", hint="Leave it out."
        )
    if not elastic * (1.0 - 1e-12) <= first < last:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the strains must rise from yield over hardening to the peak.",
            hint="All strains are in percent.",
        )
    harden = (top - strength) / (last - first)
    result = {"yield_strain": 100.0 * elastic, "hardening_slope": harden}
    if v["start_strain"] is None:
        if v["reached_strain"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: reached_strain is only used with start_strain.",
                hint="Leave it out for the first loading.",
            )
        if strain < 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the strain of the first loading must not be negative.",
                hint="The curve is the same for pull and push.",
            )
        stress, slope = _curve(strain, v, first, harden)
    else:
        start = v["start_strain"] / 100.0
        goal = elastic if v["reached_strain"] is None else max(v["reached_strain"] / 100.0, elastic)
        if goal > last:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the bar broke before, at peak_strain.",
                hint="reached_strain must be below peak_strain.",
            )
        aim = _curve(goal, v, first, harden)[0]
        if start >= goal - aim / modulus * (1.0 - 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: start_strain lies too close to the point where the curve ends.",
                hint="Count strains positive in the new direction. After pull, a push starts at a negative strain.",
            )
        if strain < start:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: strain must not be below start_strain.",
                hint="Count strains positive in the new direction.",
            )
        way = goal - start
        gap = modulus * way - aim
        power = (modulus - harden) * way / gap
        result |= {"exponent": power, "end_strain": 100.0 * goal, "end_stress": aim}
        if strain <= goal:
            part = (strain - start) / way
            stress = modulus * (strain - start) - part**power * gap
            slope = modulus - power * part ** (power - 1.0) * gap / way
        else:
            stress, slope = _curve(strain, v, first, harden)
    if strain > last * (1.0 + 1e-12):
        ctx.warn("bar_breaks", "The strain is above peak_strain. The bar counts as broken.")
    return {"stress": stress, "slope": slope} | result


register(
    Calculation(
        id=CALC_ID,
        name="Stress-strain curve of bars, first and repeated loading (GB/T 50010)",
        version="1.0.0",
        summary="Stress of a reinforcing bar at a given strain when it is loaded for the first time, or when it is pushed back the other way, to GB/T 50010, C.1.",
        keywords=(
            "steel stress strain curve",
            "constitutive law",
            "reinforcement",
            "cyclic loading",
            "hardening",
            "Bauschinger effect",
            "nonlinear analysis",
            "钢筋本构关系",
            "应力应变曲线",
            "反复加载",
            "强化段",
            "包辛格效应",
            "弹塑性分析",
        ),
        inputs=(
            Param(
                "kind",
                "yield_plateau: hot-rolled bars with a clear yield point. no_plateau: bars and tendons without one.",
                kind="choice",
                choices=("yield_plateau", "no_plateau"),
            ),
            positive(
                "yield_strength",
                "Yield strength: design, characteristic or mean value, as the analysis needs.",
                "MPa",
                "f_y,r",
            ),
            positive("ultimate_strength", "Tensile strength of the same kind.", "MPa", "f_st,r"),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E_s",
                default=200000.0,
                default_reason="HRB400 and HRB500 bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("hardening_strain", "Strain at the end of the yield plateau.", "percent", "ε_uy", False),
            positive(
                "peak_strain",
                "Strain at the tensile strength. Without tests the total elongation at the largest force of 4.2.4 may be used.",
                "percent",
                "ε_u",
            ),
            signed(
                "strain",
                "Strain at which you need the stress. For a repeated loading count it positive in the new direction.",
                "percent",
                "ε_s",
            ),
            Param(
                "start_strain",
                "Repeated loading: strain left when the stress is zero, positive in the new direction. After pull, a push starts at a negative value.",
                unit="percent",
                symbol="ε_a",
                required=False,
            ),
            positive(
                "reached_strain",
                "Repeated loading: largest strain that the bar reached before in the new direction. Leave it out if it did not yield in this direction.",
                "percent",
                "ε_m",
                False,
            ),
        ),
        outputs=(
            Output("stress", "Stress of the bar.", "MPa", "σ_s"),
            Output("slope", "Slope of the curve at this point.", "MPa", "E_t"),
            Output("yield_strain", "Strain at first yield.", "percent", "ε_y"),
            Output("hardening_slope", "Slope of the hardening part.", "MPa", "k"),
            Output("exponent", "Exponent of the curve of the repeated loading.", "1", "p"),
            Output("end_strain", "Strain at the end of this curve.", "percent", "ε_b"),
            Output("end_stress", "Stress at the end of this curve.", "MPa", "σ_b"),
        ),
        formulas=(
            "ε_s ≤ ε_y: σ_s = E_s·ε_s, ε_y = f_y,r/E_s",
            "plateau, ε_y < ε_s ≤ ε_uy: σ_s = f_y,r",
            "hardening, up to ε_u: σ_s = f_y,r + k·(ε_s − ε_uy)",
            "k = (f_st,r − f_y,r)/(ε_u − ε_uy), without a plateau ε_uy = ε_y",
            "repeated: σ_s = E_s·(ε_s − ε_a) − [(ε_s − ε_a)/(ε_b − ε_a)]^p·[E_s·(ε_b − ε_a) − σ_b]",
            "p = (E_s − k)·(ε_b − ε_a)/[E_s·(ε_b − ε_a) − σ_b]",
            "ε_b = max(ε_y, ε_m), σ_b is the stress of the first curve at ε_b",
        ),
        assumptions=(
            "The curve is the same for pull and push.",
            "The bar unloads in a straight line with the slope E_s.",
        ),
        limitations=(
            SCOPE,
            "Bars that buckle between the ties carry less in compression than this curve gives.",
            "For an analysis of the structure. The design of sections uses the simpler curve of 6.2.1.",
        ),
        sources=(
            gb50010("C.1.2", "First loading."),
            gb50010("C.1.3", "Repeated loading."),
        ),
        related=(
            "mechanical/R-1001",
            "mechanical/R-1002",
            "mechanical/R-1004",
        ),
        formula=_formula,
    )
)
