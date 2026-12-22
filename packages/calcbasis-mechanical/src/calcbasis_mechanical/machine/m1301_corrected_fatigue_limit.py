"""mechanical/M-1301 — fatigue limit of a steel shaft section from the specimen value and its reduction factors."""

from __future__ import annotations

from statistics import NormalDist

from calcbasis import Calculation, Output, Param, register

from ._shaft import nasa_rp1123

CALC_ID = "mechanical/M-1301"

SPECIMEN_RATIO = 0.5
SPECIMEN_LIMIT_MAX = 700.0  # MPa, reached at a tensile strength of 1400 MPa
SMALL_DIAMETER = 7.6  # mm


def size_factor(d: float) -> float:
    """Size factor k_b for a diameter in mm, NASA RP-1123 equations (21) and (22)."""
    if d <= SMALL_DIAMETER:
        return 1.0
    if d <= 50.0:
        return (d / SMALL_DIAMETER) ** -0.068
    return 1.85 * d**-0.19


def _formula(v, ctx):
    tensile = v["tensile_strength"]
    specimen = v["specimen_fatigue_limit"]
    if specimen is None:
        specimen = min(SPECIMEN_RATIO * tensile, SPECIMEN_LIMIT_MAX)
        ctx.warn(
            "estimated_specimen_limit",
            f"The fatigue limit of the polished specimen is estimated from the tensile strength as {specimen:.4g} "
            "MPa. This is a rule of thumb for steel; a test value is better.",
        )
    elif specimen >= tensile:
        ctx.warn("limit_above_strength", "The specimen fatigue limit is not below the tensile strength; check both.")
    kb = size_factor(v["diameter"])
    z = NormalDist().inv_cdf(v["reliability"] / 100.0)
    kc = 1.0 - z * v["scatter"] / 100.0
    q = v["notch_sensitivity"]
    keb = 1.0 / (1.0 + q * (v["stress_concentration_bending"] - 1.0))
    ket = 1.0 / (1.0 + q * (v["stress_concentration_torsion"] - 1.0))
    common = v["surface_factor"] * kb * kc * v["temperature_factor"] * v["other_factors"] * specimen
    return {
        "fatigue_limit_bending": common * keb,
        "fatigue_limit_torsion": common * ket,
        "total_factor_bending": common * keb / specimen,
        "size_factor": kb,
        "reliability_factor": kc,
        "notch_factor_bending": keb,
        "notch_factor_torsion": ket,
        "specimen_fatigue_limit_used": specimen,
    }


def _factor(name: str, text: str, symbol: str, default: float | None, reason: str | None, high: float) -> Param:
    return Param(
        name,
        text,
        symbol=symbol,
        required=default is None,
        default=default,
        default_reason=reason,
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=high,
    )


def _concentration(name: str, load: str, symbol: str) -> Param:
    return Param(
        name,
        f"Theoretical stress concentration factor in {load} at the section, 1 without a notch.",
        symbol=symbol,
        default=1.0,
        default_reason="no notch",
        hard_min=1.0,
        hard_max=10.0,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Corrected fatigue limit of a steel shaft section",
        version="1.0.0",
        summary=(
            "Fatigue limit of a steel shaft section in bending and torsion: the limit of a polished specimen "
            "reduced for surface finish, size, reliability, temperature and stress concentration."
        ),
        keywords=(
            "endurance limit",
            "fatigue limit",
            "Marin factors",
            "surface factor",
            "size factor",
            "reliability factor",
            "notch sensitivity",
            "fatigue stress concentration factor",
            "疲劳极限",
            "疲劳极限修正",
            "表面系数",
            "尺寸系数",
            "可靠度系数",
            "缺口敏感系数",
        ),
        inputs=(
            Param(
                "tensile_strength",
                "Ultimate tensile strength of the steel.",
                unit="MPa",
                symbol="σ_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter",
                "Shaft diameter at the section.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=250.0,
                range_reason="the size factor is given for shafts up to 250 mm",
            ),
            _factor(
                "surface_factor",
                "Surface factor for the finish and the tensile strength, read from a chart (1 = mirror polished; "
                "lower for rougher surfaces and stronger steels).",
                "k_a",
                None,
                None,
                1.0,
            ),
            Param(
                "specimen_fatigue_limit",
                "Fatigue limit of a polished, unnotched specimen in reversed bending (optional; estimated from the "
                "tensile strength when left out).",
                unit="MPa",
                symbol="σ_f*",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reliability",
                "Share of the shafts that must reach the limit.",
                unit="percent",
                symbol="S",
                default=50.0,
                default_reason="mean value of the test data",
                hard_min=50.0,
                hard_max=99.99,
                range_reason="the table of the source runs from 50 to 99.99 %",
            ),
            Param(
                "scatter",
                "Standard deviation of the fatigue limit in percent of its mean.",
                unit="percent",
                symbol="s",
                default=8.0,
                default_reason="NASA RP-1123: 8 % when no test data are available",
                hard_min=0.0,
                hard_max=20.0,
            ),
            _concentration("stress_concentration_bending", "bending", "K_tb"),
            _concentration("stress_concentration_torsion", "torsion", "K_tt"),
            Param(
                "notch_sensitivity",
                "Notch sensitivity: 0 = the notch has no effect, 1 = full theoretical effect.",
                symbol="q",
                default=1.0,
                default_reason="full effect, on the safe side",
                hard_min=0.0,
                hard_max=1.0,
            ),
            _factor(
                "temperature_factor",
                "Temperature factor.",
                "k_d",
                1.0,
                "NASA RP-1123: 1 for carbon and alloy steel from −73 to 316 °C",
                2.0,
            ),
            _factor(
                "other_factors",
                "Product of any further factors: press-fitted collar, residual stress, corrosion.",
                "k_x",
                1.0,
                "none of these effects",
                2.0,
            ),
        ),
        outputs=(
            Output("fatigue_limit_bending", "Corrected fatigue limit in bending.", "MPa", "σ_f"),
            Output(
                "fatigue_limit_torsion",
                "Corrected limit with the notch factor of torsion, still as a normal stress (divide by √3 for shear).",
                "MPa",
                "σ_f,t",
            ),
            Output("total_factor_bending", "Corrected limit in bending over the specimen limit.", "1", "k"),
            Output("size_factor", "Size factor.", "1", "k_b"),
            Output("reliability_factor", "Reliability factor.", "1", "k_c"),
            Output("notch_factor_bending", "Fatigue stress concentration factor in bending (≤ 1).", "1", "k_eb"),
            Output("notch_factor_torsion", "Fatigue stress concentration factor in torsion (≤ 1).", "1", "k_et"),
            Output("specimen_fatigue_limit_used", "Specimen fatigue limit used.", "MPa", "σ_f*", intermediate=True),
        ),
        formulas=(
            "σ_f = k_a·k_b·k_c·k_d·k_eb·k_x·σ_f*",
            "σ_f,t = k_a·k_b·k_c·k_d·k_et·k_x·σ_f*",
            "σ_f* = 0.5·σ_u, at most 700 MPa (if not given)",
            "k_b = (d/7.6)^(−0.068) up to 50 mm",
            "k_b = 1.85·d^(−0.19) from 50 to 250 mm (d in mm)",
            "k_c = 1 − z(S)·s",
            "k_e = 1/[1 + q·(K_t − 1)]",
        ),
        assumptions=(
            "The fatigue strength of the specimens is normally distributed; z is the standard normal quantile.",
            "Below 7.6 mm the size factor is taken as 1; the formula would give a small bonus.",
            "The specimen limit belongs to about 10⁶ cycles or more.",
        ),
        limitations=(
            "Steel only. Aluminium and other metals, and steel in a corrosive medium, have no distinct limit.",
            "Few tests exist above 50 mm; the size factor there is an estimate.",
            "At 99 % reliability and above the factor depends strongly on the assumed distribution.",
            "A press-fitted collar lowers the limit to 0.3 to 0.5 of its value; enter it in other_factors.",
        ),
        sources=(
            nasa_rp1123(
                "Eqs. (19) to (26), tables III and IV, Fig. 4",
                "Product of factors on the specimen limit; 0.5·σ_u up to 1400 MPa and 700 MPa above; size factor "
                "in two ranges; reliability factors for 5 and 8 % standard deviation; k_e = 1/[1 + q(K_t − 1)]. "
                "Two misprints were found: the metric form of eq. (21) needs d in cm with 0.76 (as in Fig. 4), and "
                "k_c for 99.9 % at 5 % should be 0.845, not 0.864, by the statistics the table is based on.",
            ),
        ),
        related=("mechanical/M-2007", "mechanical/M-1306"),
        formula=_formula,
    )
)
