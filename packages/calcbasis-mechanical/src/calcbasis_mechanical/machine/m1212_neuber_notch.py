"""mechanical/M-1212 — stress and strain at the root of a notch after yielding (Neuber)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import MODULUS, bisect, optional

CALC_ID = "mechanical/M-1212"
CREWS = Source(
    title="Crews, J. H.: Effects of loading sequence for notched specimens under high-low two-step fatigue loading (NASA TN D-6558)",
    publisher="NASA, 1971",
    license_status="public_domain",
    section="Appendix, equations A1 and A2",
    url="https://ntrs.nasa.gov/api/citations/19720004153/downloads/19720004153.pdf",
    note="Read for Neuber's equation K_t² = K_σ·K_ε and its use for each change of the load: Δσ·Δε = (K_t·ΔS)²/E.",
)
DOMAS = Source(
    title="Domas, P. A., Sharpe, W. N., Ward, M., Yau, J. F.: Benchmark notch test for life prediction (NASA CR-165571)",
    publisher="NASA, 1982",
    license_status="public_domain",
    section="6.1, equation 5",
    url="https://ntrs.nasa.gov/api/citations/19830004181/downloads/19830004181.pdf",
    note="Read for the same rule and for its limits: it was derived for shear, and measured strains can differ.",
)
CURVE = Source(
    title="Stress-strain curve with a power law and its doubled branch",
    license_status="own_derivation",
    note="ε = σ/E + (σ/K)^(1/n). After a reversal the material follows the same curve with both axes doubled (Masing): "
    "Δε = Δσ/E + 2·[Δσ/(2·K)]^(1/n). Each branch is solved together with Neuber's equation by bisection.",
)


def _solve(product: float, modulus: float, strength: float, exponent: float, scale: float) -> tuple[float, float]:
    """Stress and strain where stress·strain = product on the curve magnified by scale."""

    def strain(stress: float) -> float:
        return stress / modulus + scale * (stress / (scale * strength)) ** (1.0 / exponent)

    elastic = (product * modulus) ** 0.5
    stress = bisect(lambda s: s * strain(s) - product, 0.0, elastic)
    return stress, strain(stress)


def _formula(v, ctx):
    kt, top, modulus = v["stress_concentration"], v["nominal_stress"], v["elastic_modulus"]
    strength, exponent = v["strength_coefficient"], v["hardening_exponent"]
    peak = kt * top
    stress, strain = _solve(peak**2 / modulus, modulus, strength, exponent, 1.0)
    out = {
        "local_stress": stress,
        "local_strain": 100.0 * strain,
        "plastic_strain": 100.0 * (strain - stress / modulus),
        "elastic_peak": peak,
        "stress_factor": stress / top,
        "strain_factor": strain * modulus / top,
    }
    plastic_nominal = (top / strength) ** (1.0 / exponent)
    if plastic_nominal > 0.1 * top / modulus:
        ctx.warn(
            "section_yields",
            "The whole section begins to yield at this nominal stress. The rule then gives too little strain.",
        )
    swing = v["nominal_range"]
    if swing is not None:
        if swing > 2.0 * top * (1.0 + 1e-12):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the range of {swing:g} MPa reaches further into compression than the peak into tension.",
                hint="Take the larger absolute value of the nominal stress as nominal_stress; the range is at most twice of it.",
            )
        width, wide = _solve((kt * swing) ** 2 / modulus, modulus, strength, exponent, 2.0)
        out["stress_range"] = width
        out["strain_amplitude"] = 50.0 * wide
        out["lowest_stress"] = stress - width
        out["mean_stress"] = stress - width / 2.0
        out["damage_parameter"] = (stress * wide / 2.0 * modulus) ** 0.5
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Notch stress and strain after yielding (Neuber's rule)",
        version="1.0.0",
        summary="True stress and strain at the root of a notch where the material yields, from the stress concentration factor and the "
        "stress-strain curve, with the hysteresis loop of a repeated load and the stress that stays after unloading.",
        keywords=(
            "Neuber rule",
            "notch root strain",
            "local strain approach",
            "Ramberg-Osgood",
            "elastic-plastic notch",
            "residual stress after overload",
            "hysteresis loop",
            "诺伯法则",
            "缺口局部应变",
            "弹塑性缺口",
            "局部应力应变",
            "应力集中屈服",
            "迟滞回线",
        ),
        inputs=(
            Param(
                "stress_concentration", "Elastic stress concentration factor of the notch.", symbol="K_t", hard_min=1.0
            ),
            positive("nominal_stress", "Largest nominal stress, for the section on which K_t is based.", "MPa", "S"),
            optional(
                "nominal_range",
                "Range of the nominal stress in a repeated load; equal to S for loading from zero.",
                "MPa",
                "Δ S",
            ),
            positive(
                "strength_coefficient",
                "Coefficient of the stress-strain curve: stress at a plastic strain of 1.",
                "MPa",
                "K",
            ),
            Param(
                "hardening_exponent",
                "Exponent of the stress-strain curve.",
                symbol="n",
                hard_min=0.02,
                hard_max=0.6,
                range_reason="metals lie between about 0.05 and 0.5",
            ),
            MODULUS,
        ),
        outputs=(
            Output("local_stress", "Largest stress at the notch root.", "MPa", "σ_max"),
            Output("local_strain", "Largest strain at the notch root.", "percent", "ε_max"),
            Output("plastic_strain", "Plastic part of this strain.", "percent", "ε_p"),
            Output(
                "lowest_stress",
                "Stress at the lower end of the range; for loading from zero what stays after unloading.",
                "MPa",
                "σ_min",
            ),
            Output("mean_stress", "Mean stress of the loop.", "MPa", "σ_m"),
            Output("stress_range", "Stress range of the loop.", "MPa", "Δ σ"),
            Output("strain_amplitude", "Half of the strain range of the loop.", "percent", "ε_a"),
            Output("damage_parameter", "Root of largest stress times strain amplitude times E.", "MPa", "P"),
            Output("elastic_peak", "Stress at the notch without yielding.", "MPa", "σ_e"),
            Output("stress_factor", "Stress concentration after yielding.", "1", "K_σ"),
            Output("strain_factor", "Strain concentration after yielding.", "1", "K_ε"),
        ),
        formulas=(
            "σ_e = K_t·S, σ_max·ε_max = σ_e²/E",
            "ε_max = σ_max/E + ε_p, ε_p = (σ_max/K)^(1/n)",
            "K_σ = σ_max/S, K_ε = ε_max·E/S, K_σ·K_ε = K_t²",
            "Δσ·2·ε_a = (K_t·ΔS)²/E, 2·ε_a = Δσ/E + 2·[Δσ/(2·K)]^(1/n)",
            "σ_min = σ_max − Δσ, σ_m = σ_max − Δσ/2",
            "P = √(σ_max·ε_a·E)",
        ),
        assumptions=(
            "The section away from the notch stays elastic.",
            "The notch root is under stress in one direction, as at the edge of a thin plate.",
            "The curve is the stable cyclic one for a repeated load, or the tensile curve for a single load.",
        ),
        limitations=(
            "Neuber's rule gives rather high strains for thick parts, where the notch root cannot contract.",
            "Creep and the slow fading of the mean stress are not included.",
        ),
        sources=(CREWS, DOMAS, CURVE),
        related=("mechanical/M-1305", "mechanical/M-1304", "mechanical/M-1302"),
        formula=_formula,
    )
)
