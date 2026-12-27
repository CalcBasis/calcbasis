"""mechanical/N-8303 — seasonal efficiency of a single stage heat pump."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import AHRI_210_240

CALC_ID = "mechanical/N-8303"


_REGIONS = {
    "I": (37.0, 1.10, 58.0),
    "II": (27.0, 1.06, 57.0),
    "III": (17.0, 1.30, 56.0),
    "IV": (5.0, 1.15, 55.0),
    "V": (-10.0, 1.16, 55.0),
    "VI": (30.0, 1.11, 57.0),
}
_BINS = (
    (62.0, (0.0, 0.0, 0.0, 0.0, 0.0, 0.0)),
    (57.0, (0.239, 0.0, 0.0, 0.0, 0.0, 0.0)),
    (52.0, (0.194, 0.163, 0.138, 0.103, 0.086, 0.215)),
    (47.0, (0.129, 0.143, 0.137, 0.093, 0.076, 0.204)),
    (42.0, (0.081, 0.112, 0.135, 0.100, 0.078, 0.141)),
    (37.0, (0.041, 0.088, 0.118, 0.109, 0.087, 0.076)),
    (32.0, (0.019, 0.056, 0.092, 0.126, 0.102, 0.034)),
    (27.0, (0.005, 0.024, 0.047, 0.087, 0.094, 0.008)),
    (22.0, (0.001, 0.008, 0.021, 0.055, 0.074, 0.003)),
    (17.0, (0.0, 0.002, 0.009, 0.036, 0.055, 0.0)),
    (12.0, (0.0, 0.0, 0.005, 0.026, 0.047, 0.0)),
    (7.0, (0.0, 0.0, 0.002, 0.013, 0.038, 0.0)),
    (2.0, (0.0, 0.0, 0.001, 0.006, 0.029, 0.0)),
    (-3.0, (0.0, 0.0, 0.0, 0.002, 0.018, 0.0)),
    (-8.0, (0.0, 0.0, 0.0, 0.001, 0.010, 0.0)),
    (-13.0, (0.0, 0.0, 0.0, 0.0, 0.005, 0.0)),
    (-18.0, (0.0, 0.0, 0.0, 0.0, 0.002, 0.0)),
    (-23.0, (0.0, 0.0, 0.0, 0.0, 0.001, 0.0)),
)
_ORDER = ("I", "II", "III", "IV", "V", "VI")
_HOURS = {"I": 493.0, "II": 857.0, "III": 1247.0, "IV": 1701.0, "V": 2202.0, "VI": 1842.0}


def _between(low_t, low_v, high_t, high_v, t):
    return low_v + (high_v - low_v) * (t - low_t) / (high_t - low_t)


def _formula(v, ctx):
    region = v["region"]
    design, slope, zero_load = _REGIONS[region]
    column = _ORDER.index(region)
    hours = _HOURS[region]
    capacity_47, power_47 = v["capacity_47"], v["power_47"]
    capacity_35, power_35 = v["capacity_35"], v["power_35"]
    capacity_17, power_17 = v["capacity_17"], v["power_17"]
    degradation = v["heating_degradation"]
    off, on = v["cut_out"], v["cut_in"]
    off, on = off * 9.0 / 5.0 + 32.0, on * 9.0 / 5.0 + 32.0
    if off > on:
        raise CalcError(
            "out_of_scope",
            "The compressor cannot start again below the temperature it was stopped at.",
            hint="Give a cut in temperature at or above the cut out temperature.",
        )
    demand = 0.0
    compressor = 0.0
    resistance = 0.0

    def heat(temperature: float) -> tuple[float, float]:
        """Load of the building and capacity of the heat pump at an outdoor temperature."""
        need = (zero_load - temperature) / (zero_load - design) * slope * v["cooling_capacity"]
        if temperature >= 45.0 or temperature <= 17.0:
            return need, _between(17.0, capacity_17, 47.0, capacity_47, temperature)
        return need, _between(17.0, capacity_17, 35.0, capacity_35, temperature)

    for temperature, fractions in _BINS:
        fraction = fractions[column]
        if fraction == 0.0:
            continue
        load, capacity = heat(temperature)
        if load <= 0.0:
            continue
        if temperature >= 45.0 or temperature <= 17.0:
            power = _between(17.0, power_17, 47.0, power_47, temperature)
        else:
            power = _between(17.0, power_17, 35.0, power_35, temperature)
        capacity = max(capacity, 0.0)
        power = max(power, 1e-9)
        running = min(load / capacity, 1.0) if capacity > 0.0 else 1.0
        if temperature <= off or capacity / power < 1.0:
            share = 0.0
        elif temperature <= on:
            share = 0.5
        else:
            share = 1.0
        part_load = 1.0 - degradation * (1.0 - running)
        demand += fraction * load
        compressor += fraction * running * share * power / part_load
        resistance += fraction * (load - capacity * running * share)
    if demand <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The region asks for no heat at all, so the seasonal performance cannot be worked out.",
            hint="Check the cooling capacity, which the heating load line is worked out from.",
        )
    balance = None
    warmer = zero_load
    while warmer > _BINS[-1][0]:
        colder = warmer - 1.0
        need, capacity = heat(colder)
        if capacity <= need:
            for _ in range(60):
                middle = 0.5 * (warmer + colder)
                need, capacity = heat(middle)
                if capacity <= need:
                    colder = middle
                else:
                    warmer = middle
            balance = colder
            break
        warmer = colder
    factor = 1.0
    if v["defrost"] == "demand":
        test = max(v["defrost_interval"], 90.0)
        most = min(v["defrost_maximum"], 720.0)
        factor = 1.0 + 0.03 * (1.0 - (test - 90.0) / (most - 90.0)) if most > 90.0 else 1.03
    hspf = demand / (compressor + resistance) * factor
    out = {
        "hspf2": hspf * 3.412141633,
        "hspf2_si": hspf,
        "seasonal_cop": hspf,
        "heating_demand": demand * hours,
        "compressor_energy": compressor * hours,
        "resistance_energy": resistance * hours,
        "resistance_share": resistance / demand,
        "balance_point": balance,
        "defrost_factor": factor,
        "design_load": slope * v["cooling_capacity"],
    }
    ratio = v["cooling_eer"]
    if ratio is not None:
        out["cooling_plf"] = 1.0 - 0.5 * v["cooling_degradation"]
        out["seer2"] = out["cooling_plf"] * ratio
    if out["resistance_share"] > 0.3:
        ctx.warn(
            "much_resistance_heat",
            "More than 30 % of the heat over the season comes from resistance heat, so the heat pump is small "
            "for this region.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="SEER2 and HSPF2 of a single stage air conditioner or heat pump (AHRI 210/240)",
        version="1.0.1",
        summary=(
            "Seasonal efficiency of a single stage air conditioner or heat pump after AHRI 210/240: SEER2 from "
            "the efficiency ratio of the part load test with the part load factor of clause 11.2.1.1, and HSPF2 "
            "over the eighteen temperature bins of a climate region, with the load line of the region, the "
            "capacity and the power taken between the test points, the part load factor where the unit is larger "
            "than the load, the resistance heat where it is smaller, the hours the compressor is locked out, and "
            "the defrost factor of a unit with demand defrost."
        ),
        keywords=(
            "SEER2",
            "HSPF2",
            "seasonal energy efficiency ratio",
            "heating seasonal performance factor",
            "bin method of AHRI 210/240",
            "季节能效比",
            "SEER2 与 HSPF2",
            "制冷季节能效",
            "供暖季节性能系数",
            "温度箱法",
        ),
        inputs=(
            Param(
                "cooling_eer",
                "Efficiency ratio of test B at full stage, which is the capacity at 82 °F divided by the power there, in Btu/h for every W. Leave it out not to work SEER2 out.",
                unit="1",
                symbol="EER_B",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=40.0,
                required=False,
            ),
            Param(
                "cooling_degradation",
                "Cooling degradation coefficient. Clause 6.1.3.1 sets 0.20 for a single stage system where the cyclic tests were not run.",
                unit="1",
                symbol="C_Dc",
                hard_min=0.0,
                hard_max=0.5,
                default=0.2,
                default_reason="the default of clause 6.1.3.1.1",
            ),
            Param(
                "cooling_capacity",
                "Cooling capacity of test A at 95 °F, which the heating load line is worked out from.",
                unit="W",
                symbol="q_A",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "capacity_47",
                "Heating capacity of test H1 at 47 °F.",
                unit="W",
                symbol="q_H1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "power_47",
                "Power of test H1 at 47 °F.",
                unit="W",
                symbol="P_H1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "capacity_35",
                "Heating capacity of test H2 at 35 °F, where frost has formed.",
                unit="W",
                symbol="q_H2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "power_35",
                "Power of test H2 at 35 °F.",
                unit="W",
                symbol="P_H2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "capacity_17",
                "Heating capacity of test H3 at 17 °F.",
                unit="W",
                symbol="q_H3",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "power_17",
                "Power of test H3 at 17 °F.",
                unit="W",
                symbol="P_H3",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
            ),
            Param(
                "region",
                "Climate region of table 14. Region IV is the one that is reported on the label.",
                kind="choice",
                choices=["I", "II", "III", "IV", "V", "VI"],
                default="IV",
                default_reason="the region of the label",
            ),
            Param(
                "heating_degradation",
                "Heating degradation coefficient. Clause 6.1.3.2 sets 0.25 for a single stage system where the cyclic test was not run.",
                unit="1",
                symbol="C_Dh",
                hard_min=0.0,
                hard_max=0.5,
                default=0.25,
                default_reason="the default of clause 6.1.3.2.1",
            ),
            Param(
                "cut_out",
                "Temperature below which the compressor is stopped. Between it and the temperature it starts again at, the unit runs half the hours.",
                unit="degC",
                symbol="t_off",
                hard_min=-40.0,
                hard_max=10.0,
                default=-40.0,
                default_reason="a compressor that is never locked out",
            ),
            Param(
                "cut_in",
                "Temperature at which the compressor starts again.",
                unit="degC",
                symbol="t_on",
                hard_min=-40.0,
                hard_max=10.0,
                default=-40.0,
                default_reason="a compressor that is never locked out",
            ),
            Param(
                "defrost",
                "How the defrost is started. A demand defrost control earns the factor of clause 11.2.2.1.",
                kind="choice",
                choices=["timed", "demand"],
                default="timed",
                default_reason="a timed defrost",
            ),
            Param(
                "defrost_interval",
                "Time between the ends of two defrosts, or 90 minutes, whichever is longer. Only a demand defrost uses it.",
                unit="min",
                symbol="T_test",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1440.0,
                default=90.0,
                default_reason="the floor the clause sets",
            ),
            Param(
                "defrost_maximum",
                "Longest time the control allows between defrosts, or 720 minutes, whichever is shorter.",
                unit="min",
                symbol="T_max",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1440.0,
                default=720.0,
                default_reason="the ceiling the clause sets",
            ),
        ),
        outputs=(
            Output("seer2", "SEER2 of the unit, in Btu/h for every W.", "1", "SEER2"),
            Output("hspf2", "HSPF2 of the unit, in Btu/h for every W.", "1", "HSPF2"),
            Output("cooling_plf", "Part load factor at half load, which SEER2 uses.", "1", "PLF"),
            Output(
                "heating_demand", "Heat the building asks for over the season, in the units of the test.", "W*h", "Q_h"
            ),
            Output("compressor_energy", "Energy the heat pump itself uses over the season.", "W*h", "E_c"),
            Output("resistance_energy", "Energy the resistance heat uses over the season.", "W*h", "E_r"),
            Output("resistance_share", "Share of the heat over the season that the resistance heat gives.", "1", "x_r"),
            Output(
                "balance_point",
                "Outdoor temperature at which the capacity of the heat pump just meets the load; left out if it does so at every temperature.",
                "degF",
                "t_b",
            ),
            Output("defrost_factor", "Factor for a demand defrost control.", "1", "F_def"),
            Output("design_load", "Load of the building at the design temperature of the region.", "W", "BL_d"),
            Output("seasonal_cop", "Mean coefficient of performance over the heating season.", "1", "COP_s"),
            Output(
                "hspf2_si",
                "HSPF2 as a plain ratio of W to W, which is the seasonal coefficient of performance.",
                "1",
                "HSPF_s",
            ),
        ),
        formulas=(
            "SEER2 = PLF(0.5)·EER2_B, PLF(0.5) = 1 − 0.5·C_Dc",
            "BL(t_j) = (t_zl − t_j)/(t_zl − t_OD)·C·q_A",
            "between the test points: q(t_j) and P(t_j) run straight through H3 and H1",
            "above 45 °F and below 17 °F, and through H3 and H2 between them",
            "E(t_j) = HLF·δ·P/PLF·n_j, RH(t_j) = (BL − q·HLF·δ)·n_j",
            "HSPF2 = Σn_j·BL(t_j)/[ΣE(t_j) + ΣRH(t_j)]·F_def",
        ),
        assumptions=(
            (
                "The unit has one stage, with a fixed speed or constant air volume indoor blower, which is the case "
                "of clause 11.2.2.1.1."
            ),
            (
                "The optional tests H4 and the cyclic tests were not run, so the capacity below 17 °F follows the "
                "line through H3 and H1 and the degradation coefficients are the defaults."
            ),
            (
                "The building load falls to zero at the zero load temperature of the region and reaches the design "
                "load at its design temperature, with the slope factor of table 14."
            ),
            ("Whatever the heat pump cannot give is given by resistance heat at a coefficient of performance of one."),
        ),
        limitations=(
            (
                "SEER2 of a single stage unit is just the part load test with a fixed factor; it says nothing about "
                "how the unit behaves over a cooling season. The bin method of the standard is used for two stage and "
                "variable speed units, which this does not cover."
            ),
            (
                "HSPF2 is worked out in Btu/h for every W, so the heat and the energy here are in the same units as "
                "the capacities that were put in and only their ratio has a meaning."
            ),
            (
                "The standard allows the H4 test and the cyclic tests, which change the capacity below 17 °F and both "
                "degradation coefficients. Where they were run, the result here will differ."
            ),
            (
                "The hours of table 14 are the ones of the standard, which stand for the whole of a climate region of "
                "the United States. They are not the hours of a particular place."
            ),
        ),
        sources=(AHRI_210_240,),
        related=(
            "mechanical/N-8301",
            "mechanical/N-8302",
            "mechanical/N-8304",
            "mechanical/N-8309",
        ),
        formula=_formula,
    )
)
