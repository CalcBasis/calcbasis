"""mechanical/T-6001 — design accelerations of API 650, Appendix E."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import OTHER_EDITIONS, api650, positive
from ._seismic import IMPORTANCE, damping

CALC_ID = "mechanical/T-6001"


def _formula(v, ctx):
    peak, mapped = v["peak_acceleration"], (v["short_acceleration"], v["one_second_acceleration"])
    if (peak is None) == (None in mapped) or (peak is not None and any(x is not None for x in mapped)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give either short_acceleration and one_second_acceleration, or peak_acceleration alone.",
            hint="Use the two map values for ASCE 7 sites, and the peak ground acceleration elsewhere.",
        )
    if peak is None:
        short, second = mapped
        scale = 2.0 / 3.0 if v["scaling_factor"] is None else v["scaling_factor"]
        if v["transition_period"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: transition_period is needed with map values.",
                hint="Read T_L from the long-period map of ASCE 7. API 650 uses 4 s for sites outside the USA.",
            )
        transition = v["transition_period"]
    else:
        short, second = 2.5 * peak, 1.25 * peak
        scale = 1.0 if v["scaling_factor"] is None else v["scaling_factor"]
        transition = 4.0 if v["transition_period"] is None else v["transition_period"]
    design_short = scale * v["short_site_factor"] * short
    design_second = scale * v["long_site_factor"] * second
    reduction = v["importance_factor"] / (3.5 if v["anchorage"] == "self" else 4.0)
    impulsive = max(design_short * reduction, 0.007)
    if v["site_class"] == "E_F":
        impulsive = max(impulsive, 0.5 * second * reduction)
    period = v["convective_period"]
    spectrum = v["damping_factor"] * design_second / period * min(1.0, transition / period)
    return {
        "impulsive_acceleration": impulsive,
        "convective_acceleration": min(spectrum * v["importance_factor"] / 2.0, impulsive),
        "design_short_acceleration": design_short,
        "design_second_acceleration": design_second,
        "vertical_acceleration": 0.14 * design_short,
        "corner_period": design_second / design_short,
        "impulsive_factor": 3.5 if v["anchorage"] == "self" else 4.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 seismic design accelerations of a tank",
        version="1.0.0",
        summary=(
            "Impulsive, convective and vertical design accelerations of a storage tank from map values or from the peak ground "
            "acceleration, by Appendix E of API 650."
        ),
        keywords=(
            "tank seismic acceleration",
            "API 650 Appendix E",
            "impulsive spectral acceleration",
            "convective spectral acceleration",
            "储罐地震加速度",
            "储罐抗震 谱加速度",
            "附录 E",
            "脉冲加速度",
        ),
        inputs=(
            positive(
                "short_acceleration", "Mapped acceleration at 0.2 s in g, 5 % damping.", None, "S_S", required=False
            ),
            positive(
                "one_second_acceleration", "Mapped acceleration at 1 s in g, 5 % damping.", None, "S_1", required=False
            ),
            positive(
                "peak_acceleration",
                "Peak ground acceleration in g, for sites without map values.",
                None,
                "S_P",
                required=False,
            ),
            positive("short_site_factor", "Site factor F_a, from Table E-1 or ASCE 7.", None, "F_a"),
            positive("long_site_factor", "Site factor F_v, from Table E-2 or ASCE 7.", None, "F_v"),
            Param(
                "site_class",
                "A_D for firm soils, E_F for soft soils, which have a lower limit of their own.",
                kind="choice",
                choices=("A_D", "E_F"),
                default="A_D",
                default_reason="soil of site class A to D",
            ),
            positive("convective_period", "Sloshing period, from mechanical/T-6002.", "s", "T_C"),
            positive(
                "transition_period",
                "Long-period transition period. Needed with map values; otherwise 4 s.",
                "s",
                "T_L",
                required=False,
            ),
            IMPORTANCE,
            Param(
                "anchorage",
                "self for a tank without anchors, mechanical for one with anchor bolts or straps.",
                kind="choice",
                choices=("self", "mechanical"),
                default="self",
                default_reason="gives the higher acceleration",
            ),
            positive(
                "scaling_factor",
                "Factor from the mapped to the design earthquake. Left out, it is 2/3 with map values and 1 with the peak.",
                None,
                "Q",
                required=False,
            ),
            damping(),
        ),
        outputs=(
            Output("impulsive_acceleration", "Impulsive design acceleration in g.", "1", "A_i"),
            Output("convective_acceleration", "Convective design acceleration in g.", "1", "A_c"),
            Output("vertical_acceleration", "Smallest vertical acceleration in g, where one is specified.", "1", "A_v"),
            Output("design_short_acceleration", "Design spectral value at short periods in g.", "1", "S_DS"),
            Output("design_second_acceleration", "Design spectral value at 1 s in g.", "1", "S_D1"),
            Output("corner_period", "End of the flat part of the spectrum.", "s", "T_S"),
            Output("impulsive_factor", "Response modification factor of the impulsive part.", "1", "R_wi"),
        ),
        formulas=(
            "S_DS = Q·F_a·S_S, S_D1 = Q·F_v·S_1, T_S = S_D1/S_DS",
            "S_S = 2.5·S_P and S_1 = 1.25·S_P where only the peak ground acceleration is known",
            "A_i = S_DS·I/R_wi, at least 0.007, and at least 0.5·S_1·I/R_wi for site class E or F",
            "A_c = K·S_D1/T_C·min(1, T_L/T_C)·I/2, not above A_i",
            "R_wi = 3.5 without and 4 with anchors, A_v = 0.14·S_DS",
        ),
        assumptions=(
            "The impulsive period lies on the flat part of the spectrum.",
            "The results are for allowable stress design.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Site class F needs a study of the site. Take F_a and F_v for your site class from the tables of the standard or of ASCE 7.",
            "Not for site-specific spectra; there, read the two accelerations from the spectrum itself.",
        ),
        sources=(
            api650("Appendix E, E.4.3 to E.5.1", "Spectral parameters, limits, response modification and importance."),
        ),
        related=("mechanical/T-6002", "mechanical/T-6004", "mechanical/T-6009"),
        formula=_formula,
    )
)
