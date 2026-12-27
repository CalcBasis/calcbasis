"""mechanical/F-6108 — pulsation damper of a piston pump."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import exactly_one, pressure
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-6108"

HYDAC_DAMPER = Source(
    title="Hydraulic dampers, brochure 3.701 (pulsation dampers, sizing)",
    publisher="HYDAC Technology GmbH",
    license_status="method_cited",
    url="https://hydac.com/shop/media/catalog/crossbase/PRD_DOC_BPR/PRD_DOC_BPR_3701-00001__SEN__AIN__V18.pdf",
    note="Read for the fluctuating volume m·q, the amplitude factors m of single- and double-acting piston pumps, the "
    "precharge of 0.6 to 0.9 × the working pressure and the size of 0.54 L in the example of a suction line at 4 bar.",
)
FACTORS = {
    "single_acting": {1: 0.548, 2: 0.206, 3: 0.035, 4: 0.042, 5: 0.010, 6: 0.018},
    "double_acting": {1: 0.206, 2: 0.042, 3: 0.018, 4: 0.010, 5: 0.007, 6: 0.005},
}


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("residual_pulsation", "gas_volume"), "The pulsation gives the size, the size the pulsation."
    )
    factor = v["amplitude_factor"]
    if factor is None:
        row = FACTORS[v["pump_action"]]
        count = int(round(v["piston_count"]))
        if count not in row:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: no amplitude factor is stored for {count} pistons. No result is returned.",
                hint="Give amplitude_factor from the maker of the damper.",
            )
        factor = row[count]
    mean = v["mean_pressure"] + v["atmospheric_pressure"]
    n, ratio = v["polytropic_exponent"], v["precharge_ratio"]
    swing = factor * v["stroke_volume"] / 1000.0

    def share(x: float) -> float:
        return (ratio / (1.0 - x)) ** (1.0 / n) - (ratio / (1.0 + x)) ** (1.0 / n)

    if given == "residual_pulsation":
        x = v["residual_pulsation"]
        if ratio > 1.0 - x:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the lowest pressure falls below the precharge, and the damper would run empty.",
                hint="Lower the precharge ratio or the residual pulsation.",
            )
        volume = swing / share(x)
    else:
        volume = v["gas_volume"]
        low, high = 0.0, 1.0 - ratio
        if share(high) * volume < swing:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: this damper is too small: it would run empty on every stroke. No result is returned.",
                hint="Take a larger damper or a lower precharge.",
            )
        for _ in range(200):
            middle = (low + high) / 2.0
            low, high = (middle, high) if share(middle) * volume < swing else (low, middle)
        x = high
    return {
        "damper_volume": volume,
        "pulsation": x,
        "fluctuating_volume": 1000.0 * swing,
        "lowest_pressure": mean * (1.0 - x) - v["atmospheric_pressure"],
        "highest_pressure": mean * (1.0 + x) - v["atmospheric_pressure"],
        "precharge_pressure": ratio * mean - v["atmospheric_pressure"],
        "factor_used": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pulsation damper size for a reciprocating piston pump",
        version="1.0.1",
        summary=(
            "Gas volume of the damper that keeps the pressure pulsation of a crank-driven piston pump within a "
            "limit, or the pulsation left with a given damper, for one to six cylinders, single- or "
            "double-acting."
        ),
        keywords=(
            "pulsation damper",
            "pulsation dampener size",
            "residual pulsation",
            "reciprocating pump accumulator",
            "plunger pump damper",
            "amplitude factor",
            "脉动阻尼器",
            "脉动缓冲器",
            "往复泵脉动",
            "剩余脉动",
            "稳压器容积",
            "柱塞泵脉动蓄能器",
        ),
        inputs=(
            positive("stroke_volume", "Volume one piston displaces on one stroke: area × stroke.", "cm**3", "q"),
            Param(
                "piston_count",
                "Cylinders of the pump. Factors are stored for 1 to 6; give amplitude_factor for more.",
                symbol="z",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "pump_action",
                "single_acting: each piston delivers on one of its two strokes. double_acting: on both.",
                kind="choice",
                choices=("single_acting", "double_acting"),
            ),
            pressure("mean_pressure", "Mean gauge pressure in the line.", "p_m"),
            Param(
                "residual_pulsation",
                "Pulsation allowed, up and down, as a share of the mean absolute pressure: 0.025 for ±2.5 %.",
                symbol="x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.4,
            ),
            positive("gas_volume", "Gas volume of a given damper, to get its pulsation.", "L", "V_g", required=False),
            Param(
                "precharge_ratio",
                "Precharge over the mean pressure, both absolute.",
                symbol="Φ",
                required=False,
                default=0.7,
                default_reason="within the 0.6 to 0.9 of the maker",
                hard_min=0.1,
                hard_max=0.95,
            ),
            Param(
                "polytropic_exponent",
                "Exponent of the gas.",
                symbol="n",
                required=False,
                default=1.4,
                default_reason="pulsations are fast; nitrogen as an ideal gas",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param(
                "amplitude_factor",
                "Fluctuating volume over the stroke volume, if you know it better than the table.",
                symbol="m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("damper_volume", "Gas volume of the damper.", "L", "V_0"),
            Output("pulsation", "Pulsation left, up and down.", "1", "x_r"),
            Output("precharge_pressure", "Gauge pressure to charge at the working temperature.", "bar", "p_0"),
            Output("lowest_pressure", "Lowest gauge pressure.", "bar", "p_1"),
            Output("highest_pressure", "Highest gauge pressure.", "bar", "p_2"),
            Output("fluctuating_volume", "Oil that swings in and out of the damper.", "cm**3", "ΔV"),
            Output("factor_used", "Amplitude factor used.", "1", "m_u", intermediate=True),
        ),
        formulas=(
            "ΔV = m_u·q",
            "V_0 = ΔV/{[Φ/(1 − x)]^(1/n) − [Φ/(1 + x)]^(1/n)}",
            "p_0 = Φ·(p_m + p_atm) − p_atm",
            "p_1 = (1 − x)·(p_m + p_atm) − p_atm, p_2 = (1 + x)·(p_m + p_atm) − p_atm",
        ),
        assumptions=(
            ("Crank drive, all cylinders equal and evenly spaced."),
            ("The damper sits right at the pump and takes up the whole swing of the flow."),
        ),
        limitations=(
            (
                "At high pressure nitrogen is stiffer than an ideal gas and the damper must be larger. For three "
                "cylinders at 200 bar and ±0.5 % the brochure gives 3.2 L, the defaults here 2.4 L: take the exponent "
                "from the maker."
            ),
            ("Resonance of the line is not covered: check it with mechanical/F-1413."),
            ("For axial piston pumps with 7 or 9 pistons the geometric ripple is much smaller, see mechanical/F-2011."),
        ),
        sources=(HYDAC_DAMPER,),
        related=(
            "mechanical/F-2011",
            "mechanical/F-6004",
            "mechanical/F-1413",
            "mechanical/F-6102",
        ),
        formula=_formula,
    )
)
