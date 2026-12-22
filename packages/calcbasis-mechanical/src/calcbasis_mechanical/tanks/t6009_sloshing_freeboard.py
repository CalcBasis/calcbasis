"""mechanical/T-6009 — height of the sloshing wave and freeboard."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, OTHER_EDITIONS, api650, positive
from ._seismic import IMPORTANCE, damping

CALC_ID = "mechanical/T-6009"


def _formula(v, ctx):
    group, period = v["use_group"], v["convective_period"]
    if group == "III":
        importance, transition = 1.0, v["transition_period"]
        if transition is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: transition_period is needed for seismic use group III.",
                hint="Read T_L from the map of ASCE 7; API 650 uses 4 s for sites outside the USA.",
            )
    else:
        importance, transition = v["importance_factor"], 4.0
    acceleration = (
        v["damping_factor"] * v["design_second_acceleration"] * importance / period * min(1.0, transition / period)
    )
    wave = 0.5 * v["diameter"] * acceleration
    required = (
        wave if group == "III" else 0.7 * wave if group == "II" and v["design_short_acceleration"] >= 0.33 else 0.0
    )
    result = {
        "wave_height": wave,
        "required_freeboard": required,
        "recommended_freeboard": max(required, 0.7 * wave),
        "wave_acceleration": acceleration,
    }
    if v["freeboard"] is not None:
        result["utilization"] = 100.0 * wave / v["freeboard"]
        if v["freeboard"] < required * (1.0 - 1e-9):
            ctx.warn("freeboard_too_small", f"The freeboard has to be at least {required:.4g} m.")
        elif v["freeboard"] < wave:
            ctx.warn("wave_reaches_roof", "The wave is higher than the freeboard and can reach the roof.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Sloshing wave height and freeboard of a tank",
        version="1.0.0",
        summary=(
            "Height of the sloshing wave in a storage tank in an earthquake and the freeboard that API 650 requires or recommends."
        ),
        keywords=(
            "sloshing wave height",
            "seismic freeboard",
            "tank freeboard earthquake",
            "slosh height",
            "晃动波高",
            "储罐干舷",
            "地震晃动高度",
            "液面晃动",
        ),
        inputs=(
            DIAMETER,
            positive("convective_period", "Sloshing period, from mechanical/T-6002.", "s", "T_C"),
            positive(
                "design_second_acceleration", "Design spectral value at 1 s in g, from mechanical/T-6001.", None, "S_D1"
            ),
            positive(
                "design_short_acceleration",
                "Design spectral value at short periods in g, from mechanical/T-6001.",
                None,
                "S_DS",
            ),
            Param(
                "use_group",
                "Seismic use group of the tank.",
                kind="choice",
                choices=("I", "II", "III"),
                default="I",
                default_reason="tank without special importance",
            ),
            IMPORTANCE,
            positive(
                "transition_period",
                "Long-period transition period. Only used for group III; the other groups use 4 s.",
                "s",
                "T_L",
                required=False,
            ),
            damping(),
            positive(
                "freeboard", "Height from the design liquid level to the top of the shell.", "m", "h_f", required=False
            ),
        ),
        outputs=(
            Output("wave_height", "Height of the sloshing wave above the design level.", "m", "δ_s"),
            Output("required_freeboard", "Freeboard that the standard requires.", "m", "h_req"),
            Output("recommended_freeboard", "Freeboard that it requires or recommends.", "m", "h_rec"),
            Output("wave_acceleration", "Acceleration for the wave height in g.", "1", "A_f"),
            Output("utilization", "Wave height over given freeboard.", "percent", "η"),
        ),
        formulas=(
            "A_f = K·S_D1·I/T_C·min(1, 4 s/T_C) for groups I and II",
            "A_f = K·S_D1/T_C·min(1, T_L/T_C) for group III",
            "δ_s = 0.5·D·A_f, η = δ_s/h_f",
            "h_req = δ_s for group III, 0.7·δ_s for group II with S_DS ≥ 0.33, else 0",
            "h_rec = max(h_req, 0.7·δ_s)",
        ),
        assumptions=("Only the first sloshing wave counts, and the liquid surface is free.",),
        limitations=(
            OTHER_EDITIONS,
            "Less freeboard is allowed where a second containment holds the spill, or where roof and shell are designed for the wave.",
        ),
        sources=(api650("Appendix E, E.7.2 with Table E-7", "Wave height and freeboard."),),
        related=("mechanical/T-6002", "mechanical/T-6001", "mechanical/T-1001"),
        formula=_formula,
    )
)
