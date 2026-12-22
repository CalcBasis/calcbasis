"""mechanical/M-1305 — fatigue life from the strain amplitude (Coffin and Manson)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drive import exactly_one
from ._mean_stress import KALLURI
from ._strength import MANSON, MODULUS, bisect, need, optional

CALC_ID = "mechanical/M-1305"
LEAST, MOST = 1.0, 1e12


def _constants(v) -> tuple[float, float, float, float]:
    """(σ_f', b, ε_f', c) in MPa and as pure numbers."""
    if v["material_data"] == "constants":
        names = ("strength_coefficient", "strength_exponent", "ductility_coefficient", "ductility_exponent")
        need(CALC_ID, v, "given material constants", *names)
        return tuple(v[name] for name in names)
    need(CALC_ID, v, "the method of universal slopes", "tensile_strength", "reduction_of_area")
    ductility = math.log(1.0 / (1.0 - v["reduction_of_area"] / 100.0))
    # Half the range over 2·N reversals: ½·3.5·(R_m/E)·N^−0.12 = (σ_f'/E)·(2·N)^−0.12, and likewise for the plastic part.
    return 1.75 * 2.0**0.12 * v["tensile_strength"], -0.12, 0.5 * 2.0**0.6 * ductility**0.6, -0.6


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "strain_amplitude", "cycles")
    modulus, mean = v["elastic_modulus"], v["mean_stress"]
    strength, b, ductility, c = _constants(v)
    if mean >= strength:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the mean stress reaches the fatigue strength coefficient {strength:.4g} MPa.",
            hint="Check mean_stress; it has to stay well below the strength of the material.",
        )

    def parts(cycles: float) -> tuple[float, float]:
        return (strength - mean) / modulus * (2.0 * cycles) ** b, ductility * (2.0 * cycles) ** c

    if given == "strain_amplitude":
        wanted = v["strain_amplitude"] / 100.0
        if sum(parts(LEAST)) < wanted:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the part breaks in the first cycle.",
                hint="Check the strain amplitude; it is given in percent.",
            )
        if sum(parts(MOST)) > wanted:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the life is above 10¹² cycles.",
                hint="The strain is so small that fatigue does not matter; check it against the fatigue limit.",
            )
        life = math.exp(bisect(lambda x: sum(parts(math.exp(x))) - wanted, math.log(LEAST), math.log(MOST)))
    else:
        life = v["cycles"]
    elastic, plastic = parts(life)
    hardening = b / c
    transition = 0.5 * (ductility * modulus / strength) ** (1.0 / (b - c))
    out = {
        "life": life,
        "total_strain": (elastic + plastic) * 100.0,
        "elastic_strain": elastic * 100.0,
        "plastic_strain": plastic * 100.0,
        "stress_amplitude": elastic * modulus,
        "transition_life": transition,
        "cyclic_hardening_exponent": hardening,
        "cyclic_strength_coefficient": strength / ductility**hardening,
        "strength_coefficient_used": strength,
        "ductility_coefficient_used": ductility,
    }
    if v["material_data"] == "universal_slopes":
        ctx.warn(
            "estimated_material",
            "The constants are estimated from the tensile test. Lives can differ by a factor of 10.",
        )
    if v["load_cycles"] is not None:
        out["damage"] = v["load_cycles"] / life
        if out["damage"] > 1.0 + 1e-9:
            ctx.warn("life_too_short", "The part has to stand more cycles than its calculated life.")
    return out


def _exponent(name: str, text: str, symbol: str) -> Param:
    return Param(
        name,
        text,
        symbol=symbol,
        required=False,
        hard_min=-1.5,
        hard_max=-0.01,
        range_reason="the strain falls with the life; the exponents of metals are about −0.05 to −0.8",
    )


register(
    Calculation(
        id=CALC_ID,
        name="Strain-life fatigue (Coffin-Manson)",
        version="1.0.0",
        summary="Number of cycles to a crack from the local strain amplitude, or the allowed strain for a wanted life, with measured "
        "constants or with constants estimated from the tensile test.",
        keywords=(
            "strain life",
            "coffin manson",
            "low cycle fatigue",
            "universal slopes",
            "plastic strain amplitude",
            "应变寿命",
            "低周疲劳",
            "曼森科芬",
            "通用斜率法",
        ),
        inputs=(
            optional(
                "strain_amplitude",
                "Local strain amplitude, half the range. Give either this or cycles.",
                "percent",
                "ε_a",
            ),
            optional("cycles", "Wanted life in cycles, in place of the strain.", None, "N_w"),
            Param(
                "material_data",
                "Measured constants, or an estimate from the tensile test with the method of universal slopes.",
                kind="choice",
                choices=("constants", "universal_slopes"),
                default="constants",
                default_reason="measured constants are better",
            ),
            MODULUS,
            optional("strength_coefficient", "Fatigue strength coefficient.", "MPa", "σ_f"),
            _exponent("strength_exponent", "Fatigue strength exponent, negative.", "b"),
            optional("ductility_coefficient", "Fatigue ductility coefficient.", None, "ε_f"),
            _exponent("ductility_exponent", "Fatigue ductility exponent, negative.", "c"),
            optional("tensile_strength", "Tensile strength, for universal slopes.", "MPa", "R_m"),
            Param(
                "reduction_of_area",
                "Reduction of area in the tensile test, for universal slopes.",
                unit="percent",
                symbol="Z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=95.0,
                range_reason="tensile tests of metals stay below 95 %",
            ),
            Param(
                "mean_stress",
                "Mean stress at the critical place; tension is positive.",
                unit="MPa",
                symbol="σ_m",
                default=0.0,
                default_reason="fully reversed strain",
            ),
            optional("load_cycles", "Cycles in service, for the damage.", None, "n"),
        ),
        outputs=(
            Output("life", "Cycles to a crack.", "1", "N"),
            Output("total_strain", "Strain amplitude at this life.", "percent", "ε_t"),
            Output("elastic_strain", "Elastic part of the amplitude.", "percent", "ε_e"),
            Output("plastic_strain", "Plastic part of the amplitude.", "percent", "ε_p"),
            Output("stress_amplitude", "Stress amplitude at this strain.", "MPa", "σ_a"),
            Output("damage", "Cycles in service over life.", "1", "D"),
            Output("transition_life", "Life at which both parts are equal, without mean stress.", "1", "N_t"),
            Output("cyclic_hardening_exponent", "Exponent of the cyclic stress-strain curve.", "1", "n_c"),
            Output("cyclic_strength_coefficient", "Coefficient of the cyclic stress-strain curve.", "MPa", "K_c"),
            Output("strength_coefficient_used", "Fatigue strength coefficient of the calculation.", "MPa", "σ_F"),
            Output("ductility_coefficient_used", "Fatigue ductility coefficient of the calculation.", "1", "ε_F"),
        ),
        formulas=(
            "ε_a = (σ_F − σ_m)/E·(2·N)^b + ε_F·(2·N)^c",
            "ε_e = (σ_F − σ_m)/E·(2·N)^b, ε_p = ε_F·(2·N)^c, σ_a = E·ε_e",
            "N_t = ½·(ε_F·E/σ_F)^(1/(b − c))",
            "n_c = b/c, K_c = σ_F/ε_F^n_c, D = n/N",
            "universal slopes: 2·ε_a = 3.5·(R_m/E)·N^(−0.12) + D_f^0.6·N^(−0.6)",
            "D_f = ln(1/(1 − Z)), σ_F = 1.75·2^0.12·R_m, ε_F = 2^(−0.4)·D_f^0.6",
        ),
        assumptions=(
            "Constant strain amplitude at the critical place, room temperature, no corrosion.",
            "A mean stress shifts only the elastic part (Morrow).",
        ),
        limitations=(
            "Take the local strain at the notch, not the nominal one.",
            "Estimated constants are for a first look. For parts that matter use measured constants.",
            "There is no fatigue limit in this method; small strains always give a finite life.",
        ),
        sources=(MANSON, KALLURI),
        related=("mechanical/M-1304", "mechanical/M-1306", "mechanical/M-1302"),
        formula=_formula,
    )
)
