"""mechanical/F-1207 — air dissolved in oil and set free again."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._air import KELVIN
from ._oil import ATMOSPHERE, positive

MARIBOR_BUNSEN = Source(
    title="Air release of used hydraulic mineral-based oils",
    publisher="M. Kambič and D. Lovrec, International Conference Fluid Power 2023, University of Maribor Press",
    license_status="method_cited",
    year=2023,
    section="Table 1 and equation 1",
    url="https://old.press.um.si/index.php/ump/catalog/view/811/1155/3430",
    note="Read for the law of Henry and Dalton with the Bunsen coefficient and for its values at 20 °C and 1013 mbar: "
    "mineral oil 0.07 to 0.09, silicone oil 0.15 to 0.25, phosphate ester and vegetable oil about 0.09, water 0.0187. The "
    "upper ends are preset here.",
)
MARTIN_SPOOL = Source(
    title="Cavitation inception in spool valves",
    publisher="C. S. Martin, H. Medlarz, D. C. Wiggert and C. Brennen, Journal of Fluids Engineering 103 (1981)",
    license_status="method_cited",
    year=1981,
    url="https://authors.library.caltech.edu/records/ew69k-wtr23/files/MAR047.pdf",
    note="Read for the cavitation index and its values at the onset of cavitation in two model spool valves (0.23 to 0.64, "
    "equation 6 and figure 22), and for the air dissolved at one atmosphere: 8 to 10 % by volume in lubricating oils, 2 % in "
    "water.",
)
FLUIDS = {
    "mineral_oil": 0.09,
    "phosphate_ester": 0.09,
    "vegetable_oil": 0.09,
    "silicone_oil": 0.25,
    "water": 0.0187,
}
NORMAL_PRESSURE = 1.01325

CALC_ID = "mechanical/F-1207"


def _formula(v, ctx):
    alpha = v["bunsen_coefficient"] if v["bunsen_coefficient"] is not None else FLUIDS[v["fluid"]]
    patm = v["atmospheric_pressure"]
    full, low = v["saturation_pressure"] + patm, v["pressure"] + patm
    if low <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure lies below a perfect vacuum. No result is returned.",
            hint="Pressures are gauge pressures; a suction line has a small negative one, such as -0.3 bar.",
        )
    warm = (v["temperature"] + KELVIN) / (20.0 + KELVIN)
    oil = v["oil_volume"]
    dissolved = alpha * oil * full / NORMAL_PRESSURE
    freed = max(0.0, alpha * oil * (full - low) / NORMAL_PRESSURE)
    local = freed * NORMAL_PRESSURE / low * warm
    out = {
        "bunsen_used": alpha,
        "dissolved_volume": dissolved,
        "released_volume_normal": freed,
        "released_volume": local,
        "gas_share": local / (local + oil),
        "stays_dissolved": dissolved - freed,
    }
    share = v["allowed_share"]
    if share is not None:
        part = share / (1.0 - share)
        out["least_pressure"] = alpha * full * warm / (alpha * warm + part) - patm
    if low < full and out["gas_share"] > 0.05:
        ctx.warn(
            "much_free_gas", "More than 5 % of the volume can turn into gas; a pump would lose flow and become noisy."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air dissolved in hydraulic oil and set free when the pressure falls",
        version="1.0.0",
        summary=(
            "Volume of air a hydraulic fluid holds in solution at a pressure (Henry's law with the Bunsen "
            "coefficient), how much of it comes out when the pressure falls, for example in a suction line, and "
            "the lowest pressure for a given share of gas."
        ),
        keywords=(
            "dissolved air in hydraulic oil",
            "Bunsen coefficient oil",
            "Henry law air solubility oil",
            "air release suction line",
            "gas bubbles low pressure oil",
            "油中溶解空气",
            "空气溶解度 液压油",
            "本生系数",
            "析气 吸油管",
            "亨利定律 油",
        ),
        inputs=(
            Param(
                "fluid",
                "Fluid; sets the Bunsen coefficient.",
                kind="choice",
                choices=tuple(FLUIDS),
                required=False,
                default="mineral_oil",
                default_reason="most common fluid",
            ),
            positive(
                "bunsen_coefficient",
                "Bunsen coefficient, if you have a better value.",
                "1",
                "α",
                required=False,
                soft_max=0.3,
                range_reason="silicone oil, the highest value of the source, reaches 0.25",
            ),
            positive("oil_volume", "Volume of the fluid.", "L", "V"),
            Param(
                "saturation_pressure",
                "Gauge pressure at which the fluid took up its air; 0 in an open tank.",
                unit="bar",
                symbol="p_1",
                required=False,
                default=0.0,
                default_reason="open tank",
                hard_min=0.0,
            ),
            Param("pressure", "Lower gauge pressure, negative in a suction line.", unit="bar", symbol="p_2"),
            Param(
                "temperature",
                "Temperature of the gas that comes out.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="temperature of the coefficients",
                hard_min=-60.0,
                hard_max=200.0,
            ),
            Param(
                "allowed_share",
                "Share of gas in the volume you accept, for the least pressure.",
                symbol="x_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("bunsen_used", "Bunsen coefficient used.", "1", "α_1"),
            Output("dissolved_volume", "Air in solution, as volume at 20 °C and 1.013 bar.", "L", "V_1"),
            Output("released_volume_normal", "Air that can come out, as volume at 20 °C and 1.013 bar.", "L", "V_n"),
            Output("released_volume", "The same at the low pressure and its temperature.", "L", "V_2"),
            Output("gas_share", "Share of this gas in the volume of oil and gas.", "1", "x"),
            Output("stays_dissolved", "Air that stays in solution, at 20 °C and 1.013 bar.", "L", "V_s"),
            Output("least_pressure", "Gauge pressure at which the accepted share is reached.", "bar", "p_min"),
        ),
        formulas=(
            "V_1 = α·V·p_1/p_n",
            "V_n = α·V·(p_1 − p_2)/p_n, V_s = V_1 − V_n",
            "V_2 = V_n·p_n/p_2·T/T_n",
            "x = V_2/(V_2 + V)",
            "p_min = α·p_1·τ/[α·τ + x_a/(1 − x_a)], τ = T/T_n",
        ),
        assumptions=(
            (
                "The oil is saturated at the first pressure, and all air above the new balance comes out. "
                "Pressures in the formulas are absolute; p_n = 1.01325 bar, T_n = 293.15 K."
            ),
        ),
        limitations=(
            (
                "In a real pump there is only a fraction of a second: less air comes out than given here. The "
                "result is the upper limit."
            ),
            ("The coefficient hardly changes with the temperature for mineral oil; that change is left out."),
        ),
        sources=(
            MARIBOR_BUNSEN,
            MARTIN_SPOOL,
        ),
        related=(
            "mechanical/F-1204",
            "mechanical/F-1414",
            "mechanical/F-1213",
        ),
        formula=_formula,
    )
)
